"""Offline regression checks for Smart Money path consumers."""
import asyncio
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pandas as pd
import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import batch3_run as batch
import check_pending_pipeline_runs as check
import load_pending_confirmed as pending
import refresh_smart_money_portfolio as refresh
import run_image_pipeline as image
import run_trade_image_pipeline as trade
import run_unified_image_pipeline as unified
import run_message_pipeline as message
import run_unified_message_pipeline as messages
import smart_money_watcher as watcher
from extractors.message_portfolio_extractor import MessagePortfolioExtractor
from extractors.minimax_image_extractor import MiniMaxImageExtractor

OLD = Path("skills/data/source/smart-money")
NEW = Path("data/source/smart-money")
DAY = "2000-02-03"
OTHER = "2000-02-04"


@pytest.fixture
def repo(tmp_path, monkeypatch):
    import smart_money_paths as paths

    monkeypatch.chdir(tmp_path.parent)
    monkeypatch.setattr(paths, "WORKSPACE", tmp_path)
    monkeypatch.setattr(watcher, "WORKSPACE", tmp_path)
    monkeypatch.setattr(watcher, "SOURCE_ROOT", tmp_path / NEW)
    yield tmp_path
    assert not (tmp_path / "skills/data/source").exists()


def put(path, data=b"sample"):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def test_defaults_and_batch(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    root = SCRIPTS.parents[3] / NEW
    assert batch.SOURCE_ROOT == watcher.SOURCE_ROOT == watcher.SMART_MONEY_ROOT == root
    assert check.SM_ROOT == root and check.DEFAULT_REPO == root.parents[2]
    monkeypatch.setattr(batch, "INBOUND_DIR", tmp_path)
    monkeypatch.setattr(batch, "add_image_result", Mock())
    call = AsyncMock(return_value={})
    monkeypatch.setattr(batch, "run_pipeline", call)
    path = put(tmp_path / "sample.jpg")
    asyncio.run(batch.process_one("sample"))
    call.assert_awaited_once_with(image_path=str(path), source_root=root,
                                  folder_date=batch.FOLDER_DATE, dry_run=False)


def test_exact_paths(repo):
    import smart_money_paths as paths

    for root in (OLD, NEW, repo / OLD, repo / NEW):
        assert paths.local_path(root / DAY) == repo / NEW / DAY
    for path in (repo / "other" / OLD, repo / (str(OLD) + "-copy")):
        assert paths.local_path(path) == path
    for path in (OLD / "../escape", repo / NEW / "../escape"):
        with pytest.raises(ValueError):
            paths.local_path(path)
    link = repo / "alias"
    link.symlink_to(repo / OLD)
    with pytest.raises(ValueError):
        MiniMaxImageExtractor(output_dir=str(link))
    (repo / NEW).mkdir(parents=True)
    (repo / NEW / DAY).symlink_to(repo)
    with pytest.raises(ValueError):
        message.save_raw_txt("text", DAY, OLD)
    with pytest.raises(ValueError):
        messages.save_raw_txt("text", "../outside", OLD, "trade", "1")


@pytest.mark.parametrize("module", [image, trade, unified])
def test_image_inputs(repo, monkeypatch, module):
    suffix = Path(DAY) / "image/input.jpg"
    original = put(repo / NEW / suffix)
    call = AsyncMock(side_effect=InterruptedError)
    monkeypatch.setattr(module, "run_pipeline", call)
    monkeypatch.setattr(sys, "argv", ["test", "--image", str(OLD / suffix)])
    with pytest.raises(InterruptedError):
        module.main()
    assert call.await_args.args[:2] == (str(original), repo / NEW)
    args = ("portfolio", "123") if module is unified else ()
    copy = module.archive_image(OLD / suffix, OTHER, OLD, *args)
    assert copy.parent == repo / NEW / OTHER / "image" and copy.read_bytes() == b"sample"
    extractor = MiniMaxImageExtractor()
    assert extractor.debug_dir == repo / NEW
    assert asyncio.run(extractor.validate_source(str(OLD / suffix)))


@pytest.mark.parametrize("module,flag", [(message, "--file"), (messages, "--input")])
def test_messages(repo, monkeypatch, module, flag):
    suffix = Path(DAY) / "message/input.txt"
    put(repo / NEW / suffix, str(OLD).encode())
    call = AsyncMock(side_effect=InterruptedError)
    monkeypatch.setattr(module, "run_pipeline", call)
    monkeypatch.setattr(sys, "argv", ["test", flag, str(OLD / suffix), "--date", OTHER])
    with pytest.raises(InterruptedError):
        module.main()
    assert call.await_args.args == (str(OLD), OTHER, repo / NEW)
    args = ("portfolio", "123") if module is messages else ()
    text = module.save_raw_txt(str(OLD), DAY, repo / OLD, *args)
    assert text.parent == repo / NEW / DAY / "message" and text.read_text() == str(OLD)


def test_pending_views(repo):
    suffix = Path(DAY) / "review_pending/example_pending.csv"
    csv = put(repo / NEW / suffix, b"a,b\n1,2\n")
    numbered = put(csv.with_stem(csv.stem + "_01"), csv.read_bytes())
    source = put(repo / NEW / OTHER / "image/source.jpg")
    sheet = repo / NEW / DAY / "portfolio_20000203.xlsx"
    pd.DataFrame([{"name": "sample"}]).to_excel(sheet, index=False)
    extractor = MessagePortfolioExtractor()
    legacy = str(OLD / DAY / sheet.name)
    for arg in (DAY, legacy):
        assert asyncio.run(extractor.validate_source(arg))
        assert asyncio.run(extractor.extract(arg))[0]["source_path"] == str(sheet)
    for item in (csv, numbered):
        old = OLD / item.relative_to(repo / NEW)
        payload = {"csv": str(old), "excel": legacy, "source": str(repo / OLD / OTHER / "image/source.jpg")}
        raw = json.dumps(payload).encode()
        companion = put(item.with_suffix(".json"), raw)
        assert pending._process_single_csv(str(old), dry_run=True)["dry_run"]
        assert companion.read_bytes() == raw
    assert pending.load_all_pending_for_date(DAY, dry_run=True)["total_files"] == 1
    companion.write_text(json.dumps(dict(payload, csv=str(csv))))
    with pytest.raises(ValueError):
        pending._process_single_csv(str(old), dry_run=True)
    source.unlink()
    with pytest.raises(FileNotFoundError):
        pending.load_all_pending_for_date(DAY, dry_run=True)


def test_refresh_and_cross_day(repo, monkeypatch, capsys):
    root = repo / NEW
    for day in (DAY, OTHER):
        put(root / day / "image/portfolio_2000-02-03_120000.jpg")
    monkeypatch.setattr(check, "DEFAULT_IMAGE_CACHE", repo / "cache")
    monkeypatch.setattr(sys, "argv", ["test", "--repo", str(repo), "--date", DAY, "--json"])
    assert check.main() == 0
    assert json.loads(capsys.readouterr().out)["cross_date_count"] == 1
    sheets = [put(root / DAY / "image" / name) for name in ("portfolio_a.xlsx", "trade_b.xlsx")]
    put(root / DAY / "other.xlsx")
    assert refresh.excel_files(OLD) == sheets
    stop = Mock(side_effect=InterruptedError)
    monkeypatch.setattr(refresh, "excel_files", stop)
    with pytest.raises(InterruptedError):
        refresh.aggregate_source(OLD, DAY)
    stop.assert_called_once_with(root)
    observe = Mock(side_effect=InterruptedError)
    monkeypatch.setattr(refresh, "aggregate_source", observe)
    for args, expected in [([], refresh._WORKSPACE / NEW), (["--source-root", str(OLD)], root),
                           (["--source-root", str(repo)], repo)]:
        monkeypatch.setattr(sys, "argv", ["test", *args])
        with pytest.raises(InterruptedError):
            refresh.main()
        assert observe.call_args.args[0] == expected


def test_mixed_watcher(repo, monkeypatch):
    root = repo / NEW
    old = put(root / DAY / "image/a.jpg")
    key = put(repo / ".smart_money_processed.txt", str(repo / OLD / DAY / "image/a.jpg").encode())
    before = key.read_bytes()
    new = put(root / DAY / "message/image.txt")
    later = put(root / OTHER / "image/a.jpg")
    extra = put(root / DAY / "image/b.jpg")
    ignore = [put(root / DAY / part) for part in ("image/a.xlsx", "image/debug.json",
                                                 "review_pending/a.csv", "nested/image/a.jpg")]
    calls = []

    async def process(self, path, day):
        calls.append((path, day))
        copy = put(path.with_stem(path.stem + "_copy"))
        return {"status": "partial_success" if path == new else "pending_review", "source": str(copy)}

    for name in ("process_image", "process_message"):
        monkeypatch.setattr(watcher.PortfolioPipeline, name, process)
    monkeypatch.setattr(watcher.time, "sleep", lambda _: None)
    observer = Mock()
    monkeypatch.setattr(watcher, "Observer", lambda: observer)

    def dispatch():
        handler = observer.schedule.call_args.args[0]
        for path in [old, *ignore, new, new, new.with_stem("image_copy")]:
            handler.on_created(SimpleNamespace(src_path=str(path), is_directory=False))
        raise KeyboardInterrupt

    observer.start.side_effect = dispatch
    monkeypatch.setattr(sys, "argv", ["test"])
    try:
        watcher.main()
    except KeyboardInterrupt:
        pass
    observer.schedule.assert_called_once_with(observer.schedule.call_args.args[0], str(root), recursive=True)
    assert calls == [(new, DAY)] and key.read_bytes().startswith(before + b"\n")
    for args in (["--once", DAY], ["--scan-all"], ["--scan-all"]):
        monkeypatch.setattr(sys, "argv", ["test", *args])
        watcher.main()
    assert calls == [(new, DAY), (extra, DAY), (later, OTHER)]


def test_generated_pending_and_prompt(repo, monkeypatch):
    import image_batch_state as state
    import shlex
    from transformers import a_share_name_corrector

    monkeypatch.setattr(state, "RESULTS_FILE", repo / "results.json")
    monkeypatch.setattr(a_share_name_corrector, "load_a_share_name_map", lambda: {})
    raw = ("截止日期,产品代码,产品名称,最新净值,最新份额,最新规模,Wind代码,资产名称,持仓比例,数量,市值(本币)\n"
           "1999-12-20,TEST,Example,1,100,100,0700.HK,Example,0.1,100,100")
    result = asyncio.run(messages.run_pipeline(raw, "1999-12-20", OLD, folder_date=OTHER))
    info = result["pending"]
    csv = Path(info["csv"])
    assert csv.parent == repo / NEW / OTHER / "review_pending"
    assert shlex.split(info["apply_command"])[-2:] == ["--csv", str(csv)]
    payload = json.loads(csv.with_suffix(".json").read_bytes())
    for field in ("source", "excel", "csv"):
        target = Path(payload[field])
        assert target.is_file() and target.is_relative_to(repo / NEW / OTHER)
    assert Path(payload["source"]).read_text() == raw
    assert payload["csv"] == str(csv)
    state.add_image_result(result)
    assert str(csv) in state.close_batch_now()["message_text"]


def test_audit_and_precise_cli(repo, monkeypatch, capsys):
    import audit_pending_unmigrated as audit
    import runpy

    root = repo / NEW
    monkeypatch.setattr(audit, "SOURCE_ROOT", root)
    monkeypatch.setattr(audit, "PortfolioMongoLoader", Mock())
    csv = put(root / DAY / "review_pending/a_pending.csv", b"sample\n1\n")
    numbered = put(csv.with_stem("a_pending_01"), csv.read_bytes())
    result = audit.audit_pending_csvs(DAY)
    assert result["stats"]["files"] == 1
    assert result["buckets"]["skipped"][0]["csv"] == csv.name
    for args, expected in [(["--date", DAY], csv),
                           (["--csv", str(OLD / numbered.relative_to(root))], numbered)]:
        monkeypatch.setattr(sys, "argv", ["test", *args, "--dry-run"])
        runpy.run_path(pending.__file__, run_name="__main__")
        assert str(expected) in capsys.readouterr().out


def test_direct_image_output(repo, monkeypatch):
    original = put(repo / NEW / DAY / "image/source.jpg")
    debug = repo / "independent" / OLD
    extractor = MiniMaxImageExtractor(output_dir=str(debug))
    router = SimpleNamespace(describe=AsyncMock(side_effect=InterruptedError))
    monkeypatch.setattr(extractor, "_build_router", lambda: router)
    with pytest.raises(InterruptedError):
        asyncio.run(extractor.extract(str(OLD / DAY / "image/source.jpg")))
    router.describe.assert_awaited_once_with(original)
    assert extractor.debug_dir == debug and debug.is_dir()
    observed = Mock(side_effect=InterruptedError)
    monkeypatch.setattr(unified, "MiniMaxImageExtractor", observed)
    with pytest.raises(InterruptedError):
        asyncio.run(unified.run_pipeline(str(original), OLD, OTHER, output_dir=debug))
    observed.assert_called_once_with(output_dir=str(debug))


def test_stop_on_uncertainty(repo, monkeypatch):
    path = put(repo / NEW / DAY / "image/a.jpg")
    key = repo / ".smart_money_processed.txt"
    call = AsyncMock(return_value={"status": "failed"})
    monkeypatch.setattr(watcher.PortfolioPipeline, "process_image", call)
    monkeypatch.setattr(sys, "argv", ["test", "--scan-all"])
    with pytest.raises(FileNotFoundError):
        watcher.main()
    call.assert_not_called()
    put(key, str(repo / NEW / DAY / "image/other.jpg").encode())
    watcher.main()
    assert str(path) not in key.read_text()
    assert call.await_count == 1
    call.return_value = {}
    with pytest.raises(RuntimeError):
        watcher.main()
    call.return_value = {"status": "success", "source": str(path)}
    monkeypatch.setattr(watcher, "save_processed", Mock(side_effect=OSError))
    with pytest.raises(OSError):
        watcher.main()
    assert str(path) not in key.read_text()
