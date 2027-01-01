"""
Auto-detecting Image Pipeline — determines image type by column names, then routes to appropriate transformer.

Usage:
    python3 run_unified_image_pipeline.py --image path/to/image.jpg
    python3 run_unified_image_pipeline.py --image path/to/image.jpg --dry-run

Note: Business date (position_date / nav_date) is auto-detected by OCR from
the image's "截止日期" column. There is no --date argument; passing the wrong
date silently is more dangerous than letting OCR detect it from the image.
"""
import argparse
import asyncio
import logging
import shutil
import sys
from datetime import datetime
from pathlib import Path

# Load profile .env BEFORE importing submodules that spawn provider subprocesses
# (e.g. zai_provider reads Z_AI_API_KEY from os.environ when starting the
# MCP stdio server). Idempotent and override=False: if the parent process
# already has the vars set (e.g. via Hermes gateway), they are preserved.
_PROFILE_ENV = Path.home() / ".hermes" / "profiles" / "yquant" / ".env"
if _PROFILE_ENV.exists():
    try:
        from dotenv import load_dotenv as _load_profile_env
        _load_profile_env(_PROFILE_ENV, override=False)
    except ImportError:
        pass

# Add scripts/ to path for imports
_scripts = Path(__file__).parent.resolve()
sys.path.insert(0, str(_scripts))
import smart_money_paths as paths

import pandas as pd

from extractors.minimax_image_extractor import MiniMaxImageExtractor
from transformers.portfolio_excel_transformer import PortfolioExcelTransformer
from transformers.trade_excel_transformer import TradeExcelTransformer
from transformers.a_share_name_corrector import AUDIT_ATTR
from transformers.asset_identity_review import (
    OCR_JOINT_AUDIT_ATTR,
    apply_asset_identity_review,
    build_review_summary,
    correct_stock_names,
    filter_pending_normalized_records,
    get_ocr_joint_audit,
    high_risk_asset_name_issues,
    save_pending_review,
    split_review_rows,
    standardize_asset_name,
    standardize_df_asset_names,
)
from transformers.image_portfolio_normalizer import normalize_all as normalize_portfolio
from transformers.trade_normalizer import normalize_all as normalize_trade
from validators.trade_validator import validate_trade, ValidationResult
from validators.portfolio_validator import validate_position, validate_nav, validate_basic_info
from loaders.mongodb_loader import PortfolioMongoLoader

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

# Column sets for detection
# Trade-unique columns (not present in portfolio format)
TRADE_UNIQUE = {"变化比例", "变化金额"}
# Portfolio-unique columns (not present in trade format)
PORTFOLIO_UNIQUE = {"持仓比例", "最新净值", "最新份额", "最新规模"}


def detect_format(df: pd.DataFrame) -> str:
    """
    Detect image format based on column names.
    Returns 'trade' if 变化比例/变化金额/方向 present, else 'portfolio'.
    """
    cols = set(df.columns)
    trade_markers = {"变化比例", "变化金额", "方向"}
    if trade_markers & cols:
        return "trade"
    return "portfolio"


def correct_year_if_ocr_error(records: list) -> list:
    """
    Fix common OCR year errors based on OCR data itself.
    Correction triggers when:
    - OCR year > current_year (e.g., 2027+ when current is 2026) → auto-correct
    - OCR year <= current_year - 2 (e.g., 2024 when current is 2026) → auto-correct
    
    Records format: list[dict] with keys 'df' (DataFrame) and 'source_path'.
    Date fields are columns in the DataFrame, not dict keys.
    
    No dependence on --date parameter; correction is purely based on
    whether the OCR year itself is clearly erroneous relative to current year.
    """
    import re
    current_year = datetime.now().year  # e.g. 2026

    DATE_FIELDS = ['截止日期', 'date', 'nav_date', 'position_date', 'trade_date']

    def fix_df(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        """Fix year errors in DataFrame date columns. Returns (fixed_df, change_count)."""
        changes = 0
        df = df.copy()  # Don't modify original
        
        for field in DATE_FIELDS:
            if field not in df.columns:
                continue
            
            for idx in range(len(df)):
                val = df.at[idx, field]
                if pd.isna(val) or val is None:
                    continue
                
                val_str = str(val)
                m = re.match(r'^(\d{4})-(\d{2})-(\d{2})$', val_str)
                if not m:
                    m = re.match(r'^(\d{4})/(\d{2})/(\d{2})$', val_str)
                if not m:
                    continue
                
                year = int(m.group(1))
                if year > current_year:
                    # Case 1: future year — auto-correct
                    fixed = f"{current_year}-{m.group(2)}-{m.group(3)}"
                    df.at[idx, field] = fixed
                    changes += 1
                    logger.warning(
                        f"[Step1b] OCR year corrected: row={idx} field={field} {year}→{current_year} "
                        f"(original value: {val_str}, future year > current_year)"
                    )
                elif year <= current_year - 2:
                    # Case 2: past year <= current_year - 2 — auto-correct
                    fixed = f"{current_year}-{m.group(2)}-{m.group(3)}"
                    df.at[idx, field] = fixed
                    changes += 1
                    logger.warning(
                        f"[Step1b] OCR year corrected: row={idx} field={field} {year}→{current_year} "
                        f"(original value: {val_str}, past year <= current_year-2)"
                    )
        
        return df, changes

    # Process each record: records = [{'df': DataFrame, 'source_path': str}, ...]
    total_changes = 0
    for record in records:
        if 'df' not in record:
            continue
        df = record['df']
        df_fixed, changes = fix_df(df)
        record['df'] = df_fixed  # Write back corrected DataFrame
        total_changes += changes

    if total_changes:
        logger.warning(f"[Step1b] OCR year auto-corrected {total_changes} cells")
    
    return records


def save_excel(df: pd.DataFrame, date_str: str, source_root: Path, base_name: str, subdir: str = "image") -> Path:
    """Save DataFrame to Excel at {date}/{subdir}/ directory."""
    save_dir = paths.dated(source_root, date_str, subdir)
    save_dir.mkdir(parents=True, exist_ok=True)
    excel_path = paths.output_file(save_dir, f"{base_name}.xlsx")
    counter = 1
    while excel_path.exists():
        excel_path = paths.output_file(save_dir, f"{base_name}_{counter:02d}.xlsx")
        counter += 1
    df.to_excel(excel_path, index=False, sheet_name="Sheet1")
    return excel_path


def archive_image(image_path: Path, date_str: str, source_root: Path, prefix: str, timestamp: str) -> Path:
    """Archive original image to {date}/image/ directory."""
    save_dir = paths.dated(source_root, date_str, "image")
    save_dir.mkdir(parents=True, exist_ok=True)
    base_name = f"{prefix}_{timestamp}"
    new_path = paths.output_file(save_dir, f"{base_name}{image_path.suffix}")
    counter = 1
    while new_path.exists():
        new_path = paths.output_file(save_dir, f"{base_name}_{counter:02d}{image_path.suffix}")
        counter += 1
    shutil.copy2(str(paths.local_path(image_path)), str(new_path))
    return new_path

async def run_pipeline(
    image_path: str,
    source_root: Path,
    folder_date: str = None,
    output_dir: Path = None,
    dry_run: bool = False,
) -> dict:
    """
    Full pipeline: Image → MiniMax OCR → Auto-detect → Transform → Validate → MongoDB.

    Args:
        folder_date: System date when image was received (used for folder path). Defaults to today.
        output_dir: Directory for raw JSON debug files. Defaults to source_root/folder_date/image.

    Note:
        Business date (MongoDB position_date / nav_date / trade_date) is read from the
        OCR-extracted "截止日期" column. There is no `--date` argument; passing the wrong
        business date silently is more dangerous than letting OCR detect it from the image.
    """
    # Folder date = system date (when image arrived)
    if folder_date is None:
        folder_date = datetime.now().strftime("%Y-%m-%d")

    source_root = paths.local_path(source_root)
    image_path = paths.local_path(image_path)
    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    # output_dir for raw JSON = folder_date (system date)
    paths.pending_directory(source_root, folder_date)
    archive_dir = paths.dated(source_root, folder_date, "image")
    output_dir = archive_dir if output_dir is None else paths.local_path(output_dir)

    # Step 1: MiniMax OCR
    logger.info(f"[Step1] OCR: {image_path}")
    extractor = MiniMaxImageExtractor(output_dir=str(output_dir))
    records = await extractor.extract(str(image_path))
    if not records:
        raise ValueError("OCR extracted no data")
    df = records[0]["df"]
    provider_status = (records[0] or {}).get("provider_status")
    logger.info(f"[Step1] Parsed: {len(df)} rows, columns: {list(df.columns)}")
    if provider_status:
        logger.info(
            f"[Step1] OCR provider={provider_status.get('name')} "
            f"fallback_used={provider_status.get('fallback_used')}"
        )

    # Step 1b: Fix OCR year errors (e.g., 2099 or 2024 misread for 2026)
    records = correct_year_if_ocr_error(records)
    df = records[0]["df"]

    # Step 1c: Conservative asset identity review before DB load
    df = apply_asset_identity_review(df)
    records[0]["df"] = df
    asset_name_issues = high_risk_asset_name_issues(df)
    if asset_name_issues:
        logger.warning("[Step1c] Pending asset identity review: %s", asset_name_issues)

    # Step 1f: Detect format
    fmt = detect_format(df)
    logger.info(f"[Step1] Detected format: {fmt}")
    prefix = "trade" if fmt == "trade" else "portfolio"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_name = f"{prefix}_{timestamp}"
    # Archive original image to folder_date (system date), not data date
    new_path = archive_image(image_path, folder_date, source_root, prefix, timestamp)
    excel_path = save_excel(df, folder_date, source_root, base_name, "image")
    logger.info(f"[Step1] Saved: {new_path}, {excel_path}")
    accepted_df, pending_df = split_review_rows(df)
    # V1.2 (SPEC-03-004 §4.1.4): joint correction audit goes to BOTH
    # review.audit_items[] (always present) and pending.json.audit_items
    # (only when there are pending rows AND joint audit is non-empty).
    joint_audit = get_ocr_joint_audit(df)
    pending = save_pending_review(
        pending_df=pending_df,
        audit=asset_name_issues,
        source_root=source_root,
        folder_date=folder_date,
        prefix=prefix,
        timestamp=timestamp,
        fmt=fmt,
        source_path=str(new_path),
        excel_path=str(excel_path),
        provider_status=provider_status,
        joint_audit=joint_audit,
    )
    review = build_review_summary(
        total_rows=len(df),
        accepted_rows=len(accepted_df),
        pending_rows=len(pending_df),
        audit=df.attrs.get(AUDIT_ATTR, []),
        pending=pending,
    )
    # V1.2 (SPEC-03-004 §4.1.4): review.audit_items[] ALWAYS carries the
    # joint correction audit, even when the batch has zero pending rows.
    # Empty list is acceptable here; the field must always exist.
    review["audit_items"] = joint_audit

    if dry_run:
        return {
            "status": "dry_run",
            "image": str(new_path),
            "excel_path": str(excel_path),
            "rows": len(df),
            "format": fmt,
            "dry_run": True,
            "review": review,
            "pending": pending,
            "asset_name_audit": df.attrs.get(AUDIT_ATTR, []),
            "blocked": bool(pending),
            "provider_status": provider_status,
        }

    # Step 2: Transform based on format
    if fmt == "trade":
        transformer = TradeExcelTransformer()
        nested = transformer.transform(records)
        if not nested or not nested[0].get("daily_data"):
            raise ValueError("No daily_data after transform")
        daily_data = nested[0]["daily_data"][0]
        normalized = normalize_trade(daily_data)
        normalized = filter_pending_normalized_records(normalized, pending_df, "trade")
        records_to_validate = normalized.get("trade", [])
        logger.info(f"[Step2] Trade records: {len(records_to_validate)}")
        if not records_to_validate:
            return {
                "status": "pending_review" if pending else "failed",
                "image": str(new_path),
                "excel_path": str(excel_path),
                "rows": 0,
                "format": fmt,
                "trade": 0,
                "review": review,
                "pending": pending,
                "validation": {"valid": True},
                "mongodb": {"trade": 0},
                "provider_status": provider_status,
            }

        vr = validate_trade(records_to_validate)
        if vr.has_errors:
            logger.error(f"[Step3] Validation errors: {vr.errors}")
            raise ValueError(f"Validation failed")
        if vr.has_warnings:
            for w in vr.warnings:
                logger.warning(f"[Step3] Validation warning: {w}")

        loader = PortfolioMongoLoader()
        result = loader.load_trade({"trade": records_to_validate})
        logger.info(f"[Step4] MongoDB trade: {result.get('trade', 0)}")
        return {
            "status": "partial_success" if pending else "success",
            "image": str(new_path),
            "excel_path": str(excel_path),
            "rows": len(records_to_validate),
            "format": fmt,
            "trade": result.get("trade", 0),
            "review": review,
            "pending": pending,
            "validation": {"valid": True},
            "mongodb": result,
            "provider_status": provider_status,
        }
    else:
        transformer = PortfolioExcelTransformer()
        nested = transformer.transform(records)
        normalized = normalize_portfolio(nested[0])
        normalized = filter_pending_normalized_records(normalized, pending_df, "portfolio")
        position_records = normalized.get("position", [])
        logger.info(f"[Step2] Position records: {len(position_records)}")
        if not position_records and pending:
            return {
                "status": "pending_review",
                "image": str(new_path),
                "excel_path": str(excel_path),
                "rows": 0,
                "format": fmt,
                "basic_info": 0,
                "nav": 0,
                "position": 0,
                "review": review,
                "pending": pending,
                "validation": {"valid": True},
                "mongodb": {"basic_info": 0, "nav": 0, "position": 0},
                "provider_status": provider_status,
            }

        vr_pos = validate_position(position_records)
        vr_basic = validate_basic_info(normalized.get("basic_info", []))
        vr_nav = validate_nav(normalized.get("nav", []))
        merged = ValidationResult()
        merged.merge(vr_pos)
        merged.merge(vr_basic)
        merged.merge(vr_nav)

        if merged.has_errors:
            logger.error(f"[Step3] Validation errors: {merged.errors}")
            raise ValueError(f"Validation failed")
        if merged.has_warnings:
            for w in merged.warnings:
                logger.warning(f"[Step3] Validation warning: {w}")

        loader = PortfolioMongoLoader()
        result = loader.load_all(normalized)
        logger.info(f"[Step4] MongoDB: basic={result.get('basic_info', 0)}, nav={result.get('nav', 0)}, position={result.get('position', 0)}")
        return {
            "status": "partial_success" if pending else "success",
            "image": str(new_path),
            "excel_path": str(excel_path),
            "rows": len(position_records),
            "format": fmt,
            "basic_info": result.get("basic_info", 0),
            "nav": result.get("nav", 0),
            "position": result.get("position", 0),
            "review": review,
            "pending": pending,
            "validation": {"valid": True},
            "mongodb": result,
            "provider_status": provider_status,
        }


def main():
    parser = argparse.ArgumentParser(
        description="Unified Image Pipeline (Auto-detect portfolio vs trade). "
                    "Business date is detected from the image's '截止日期' column via OCR."
    )
    parser.add_argument("--image", help="Path to image file")
    parser.add_argument("--dry-run", action="store_true", help="Skip MongoDB write")
    parser.add_argument("--version", action="version", version="0.1.0")
    args = parser.parse_args()

    if not args.image:
        parser.error("the following arguments are required: --image")

    # Folder date is always system date (when the image was received/uploaded)
    folder_date = datetime.now().strftime("%Y-%m-%d")
    source_root = paths.source_root()
    result = asyncio.run(run_pipeline(str(paths.local_path(args.image)), source_root, folder_date=folder_date, dry_run=args.dry_run))
    logger.info(f"[Done] {result}")


if __name__ == "__main__":
    main()
