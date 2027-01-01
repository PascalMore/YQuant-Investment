"""
Smart Money File Watcher
=========================
监控 data/source/smart-money/{date}/image 和 message 目录，
新文件出现时自动触发对应 Pipeline（OCR 或 Text）。

Usage:
    python smart_money_watcher.py                    # 前台运行
    python smart_money_watcher.py --daemon           # 后台运行
    python smart_money_watcher.py --once 2026-05-03  # 单次扫描指定日期
"""
import argparse
import asyncio
import logging
import os
import sys
import time
from datetime import date, datetime
from pathlib import Path
from typing import Optional

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smart_money_paths as paths
from batch_report import format_batch_closeout, format_batch_summary, summarize_batch_results
from run_unified_image_pipeline import run_pipeline as run_image_pipeline_async
from run_unified_message_pipeline import run_pipeline as run_message_pipeline_async


# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

WORKSPACE = paths.WORKSPACE
SMART_MONEY_ROOT = SOURCE_ROOT = paths.source_root()


class PortfolioPipeline:
    """封装 Image 和 Message 两种 Pipeline 的统一入口"""

    @staticmethod
    def get_date_dir(date_str: Optional[str] = None) -> Path:
        """获取或创建指定日期的目录"""
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")
        date_dir = paths.dated(SOURCE_ROOT, date_str)
        date_dir.mkdir(parents=True, exist_ok=True)
        return date_dir

    @staticmethod
    def ensure_subdirs(date_str: str) -> tuple[Path, Path]:
        """确保日期目录下有 image 和 message 子目录"""
        date_dir = PortfolioPipeline.get_date_dir(date_str)
        image_dir = paths.checked(date_dir / "image")
        message_dir = paths.checked(date_dir / "message")
        image_dir.mkdir(parents=True, exist_ok=True)
        message_dir.mkdir(parents=True, exist_ok=True)
        return image_dir, message_dir

    @staticmethod
    async def process_image(image_path: Path, date_str: Optional[str] = None) -> dict:
        """
        处理图片持仓数据：调用 run_unified_image_pipeline.run_pipeline()
        """
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")

        # 确保目录存在（收到数据时才创建）
        PortfolioPipeline.ensure_subdirs(date_str)

        logger.info(f"[Image Pipeline] 开始处理: {image_path}")

        try:
            # run_unified_image_pipeline.run_pipeline 已删除 date_str 参数
            # (2026-06-26 阶段1清理); business date 由 OCR 自己从图内"截止日期"读取.
            result = await run_image_pipeline_async(
                image_path=str(paths.local_path(image_path)),
                source_root=SOURCE_ROOT,
                folder_date=date_str,
                dry_run=False,
            )
            logger.info(f"[Image Pipeline] ✅ 完成: {result}")
            return {
                "type": "image",
                "status": result.get("status"),
                "source": result.get("image"),
                "excel": result.get("excel_path"),
                "rows": result.get("rows"),
                "format": result.get("format"),
                "review": result.get("review"),
                "pending": result.get("pending"),
                "mongodb": result.get("mongodb"),
            }
        except Exception as e:
            logger.error(f"[Image Pipeline] ❌ 失败: {e}")
            raise

    @staticmethod
    async def process_message(message_path: Path, date_str: Optional[str] = None) -> dict:
        """
        处理文本持仓数据：调用 run_message_pipeline.py 的 run_pipeline()
        """
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")

        # 确保目录存在（收到数据时才创建）
        PortfolioPipeline.ensure_subdirs(date_str)

        logger.info(f"[Message Pipeline] 开始处理: {message_path}")

        try:
            result = await run_message_pipeline_async(
                raw_text=paths.local_path(message_path).read_text(encoding="utf-8"),
                date_str=date_str,
                source_root=SOURCE_ROOT,
                folder_date=date_str,
                dry_run=False,
            )
            logger.info(f"[Message Pipeline] ✅ 完成: {result}")
            return {
                "type": "message",
                "status": result.get("status"),
                "source": result.get("txt"),
                "excel": result.get("excel"),
                "rows": result.get("rows"),
                "format": result.get("format"),
                "review": result.get("review"),
                "pending": result.get("pending"),
                "mongodb": result.get("mongodb"),
            }
        except Exception as e:
            logger.error(f"[Message Pipeline] ❌ 失败: {e}")
            raise

    @staticmethod
    def detect_date_from_path(path: Path) -> str:
        """Read only the archive date immediately under the watched root."""
        day, _, _ = path.relative_to(SOURCE_ROOT).parts
        if date.fromisoformat(day).isoformat() != day:
            raise ValueError("Invalid archive date")
        return day


def _kind(path: Path) -> str | None:
    try:
        PortfolioPipeline.detect_date_from_path(path)
    except ValueError:
        return None
    suffix = path.suffix.lower()
    if path.parent.name == "image" and suffix in (".png", ".jpg", ".jpeg", ".gif", ".bmp"):
        return "image"
    if path.parent.name == "message" and suffix in (".txt", ".csv", ".tsv", ".md"):
        return "message"
    return None


def save_processed(file: Path, keys: list[str]) -> None:
    """Append complete records without rewriting the original key bytes."""
    with paths.checked(file).open("r+b") as stream:
        stream.seek(-1, os.SEEK_END)
        separator = b"" if stream.read(1) == b"\n" else b"\n"
        stream.seek(0, os.SEEK_END)
        stream.write(separator + ("\n".join(keys) + "\n").encode())
        stream.flush()
        os.fsync(stream.fileno())


class SmartMoneyHandler(FileSystemEventHandler):
    """One serial dispatcher for events and scans."""

    def __init__(self, pipeline: PortfolioPipeline, processed_files: set, file: Path | None = None):
        super().__init__()
        self.pipeline = pipeline
        self.processed_files = processed_files
        self.processed_files.update({str(paths.local_path(p)) for p in processed_files})
        self.file = file
        self._processing = set()
        self.stopped = False

    async def process(self, path: Path) -> dict | None:
        """Persist input and confirmed archive together before another dispatch."""
        if self.stopped:
            raise RuntimeError("Uncertain watcher state")
        kind = _kind(path)
        if not kind:
            return None
        key = str(paths.checked(path))
        if key in self.processed_files or key in self._processing:
            return None
        self._processing.add(key)
        try:
            run = self.pipeline.process_image if kind == "image" else self.pipeline.process_message
            result = await run(path, self.pipeline.detect_date_from_path(path))
            if result.get("status") == "failed":
                logger.error("Pipeline failed: %s", path)
                if result.get("source") and paths.local_path(result["source"]) != path:
                    raise RuntimeError("Failed pipeline left an unregistered archive")
                return result
            if result.get("status") not in ("success", "partial_success", "pending_review"):
                raise RuntimeError("Unknown pipeline result")
            source = paths.local_path(result.get("source"))
            if source.parent != path.parent or _kind(source) != kind or not source.is_file():
                raise RuntimeError("Unconfirmed pipeline archive")
            keys = [key]
            if source != path and str(source) not in self.processed_files:
                keys.append(str(source))
            if self.file is not None:
                save_processed(self.file, keys)
            self.processed_files.update(keys)
            return result
        except Exception:
            self.stopped = True
            raise
        finally:
            self._processing.discard(key)

    def on_created(self, event: FileCreatedEvent) -> None:
        """Finish the dispatch synchronously on the observer thread."""
        if event.is_directory or self.stopped:
            return
        path = Path(event.src_path)
        if _kind(path):
            time.sleep(1)
            asyncio.run(self.process(path))


def scan_existing_files(date_str: Optional[str] = None) -> list[Path]:
    """Scan only direct inputs under canonical date folders."""
    root = paths.checked(SOURCE_ROOT)
    dates = [paths.dated(root, date_str)] if date_str is not None else sorted(root.iterdir())
    files = []
    for folder in dates:
        if not paths.checked(folder).is_dir():
            continue
        try:
            if date.fromisoformat(folder.name).isoformat() != folder.name:
                continue
        except ValueError:
            continue
        for name in ("image", "message"):
            directory = paths.checked(folder / name)
            if directory.is_dir():
                files.extend(p for p in sorted(directory.iterdir()) if _kind(p) and paths.checked(p).is_file())
    return files


async def process_existing_files(processed_files: set, date_str: Optional[str] = None,
                                 file: Path | None = None) -> list[dict]:
    """Use the same dispatch and durability rules as live events."""
    handler = SmartMoneyHandler(PortfolioPipeline(), processed_files, file)
    results = []
    for path in scan_existing_files(date_str):
        result = await handler.process(path)
        if result is not None:
            results.append(result)
    summary = summarize_batch_results(results)
    logger.info("\n%s", format_batch_summary(summary))
    logger.info("\n%s", format_batch_closeout(summary, f"Smart Money {date_str or '全量扫描'}"))
    return results


def run_watcher(processed_files: set, daemon: bool = False):
    """Subscribe once; a dead dispatcher must not leave a healthy-looking daemon."""
    handler = SmartMoneyHandler(PortfolioPipeline(), processed_files, WORKSPACE / ".smart_money_processed.txt")
    observer = Observer()
    observer.schedule(handler, str(paths.checked(SOURCE_ROOT)), recursive=True)
    observer.start()
    try:
        while observer.is_alive() and not handler.stopped:
            observer.join(timeout=1)
        raise RuntimeError("Watcher stopped; check processing and persistence")
    except KeyboardInterrupt:
        logger.info("停止监控...")
    finally:
        observer.stop()
        observer.join()


def main():
    parser = argparse.ArgumentParser(description="Smart Money File Watcher")
    parser.add_argument("--daemon", action="store_true", help="后台运行")
    parser.add_argument("--once", metavar="DATE", help="单次扫描指定日期，如 2026-05-03")
    parser.add_argument("--scan-all", action="store_true", help="扫描所有已存在的文件")
    args = parser.parse_args()

    processed_file = paths.checked(WORKSPACE / ".smart_money_processed.txt")
    lines = processed_file.read_text(encoding="utf-8").splitlines()
    if not lines or any(not Path(line).is_absolute() for line in lines):
        raise ValueError("Unknown processed history")
    processed_files = {str(paths.local_path(line)) for line in lines}
    if any(not Path(key).is_relative_to(SOURCE_ROOT) for key in processed_files):
        raise ValueError("Foreign processed key")
    if args.once or args.scan_all:
        results = asyncio.run(process_existing_files(processed_files, args.once, processed_file))
        summary = summarize_batch_results(results)
        for result in results:
            print(result)
        if not args.once:
            print(f"\n已处理 {len(results)} 个文件")
        print("\n" + format_batch_closeout(summary, f"Smart Money {args.once or '全量扫描'}"))
        return
    run_watcher(processed_files, daemon=args.daemon)


if __name__ == "__main__":
    main()
