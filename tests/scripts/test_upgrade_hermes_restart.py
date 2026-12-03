"""Offline restart hardening contracts; all service/process boundaries are fakes."""
import copy
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/upgrade/hermes_restart.py"
SHA = "a" * 40
OLD = {"pid": 41, "start_time": 123, "cgroup": "/user.slice/hermes-gateway.service"}
NEW = {"pid": 42, "start_time": 456, "cgroup": OLD["cgroup"]}


@pytest.fixture
def hr():
    spec = importlib.util.spec_from_file_location("hermes_restart_test", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def world(hr, tmp_path, monkeypatch):
    raw_process_identity = hr.process_identity
    home = tmp_path / "home"
    home.mkdir()
    properties = {"Id": "hermes-gateway.service", "LoadState": "loaded",
                  "ActiveState": "active", "SubState": "running", "MainPID": "41",
                  "ControlGroup": OLD["cgroup"], "TimeoutStopUSec": "3min 30s",
                  "TimeoutStartUSec": "1min 30s", "Job": "0", "Result": "success"}
    state = {"kind": "hermes-gateway", **OLD, "gateway_state": "running", "code_sha": SHA,
             "argv": ["python", "-I", "-c", "PM launcher", "gateway", "run"],
             "platforms": {"yquant:feishu": {"state": "connected", "writer_pid": 41,
                                            "writer_start_time": 123}}}
    identities = {41: copy.deepcopy(OLD), os.getpid(): {
        "pid": os.getpid(), "start_time": 999, "cgroup": "/user.slice/restart.service"}}
    calls = []
    def show(scope, unit):
        if scope != "user":
            raise hr.RestartError("wrong scope")
        if unit == "hermes-gateway.service":
            return copy.deepcopy(properties)
        return {"Id": unit, "LoadState": "loaded", "MainPID": str(os.getpid()),
                "ControlGroup": identities[os.getpid()]["cgroup"]}
    def persist():
        (home / "gateway_state.json").write_text(json.dumps(state))
    def successor():
        identities.pop(41, None)
        identities[42] = copy.deepcopy(NEW)
        properties.update(MainPID="42", Job="0")
        state.update(NEW)
        state["platforms"]["yquant:feishu"].update(writer_pid=42, writer_start_time=456)
        persist()
    monkeypatch.setattr(hr, "process_identity", lambda pid: copy.deepcopy(identities.get(pid)))
    monkeypatch.setattr(hr, "unit_show", show)
    monkeypatch.setattr(hr, "command", lambda argv, **kw: calls.append((argv, kw)) or
                        SimpleNamespace(returncode=0))
    persist()
    owner = hr.discover(home)
    request = {**owner, "operation": "test-op", "expected_sha": SHA,
               "helper_unit": "restart.service", "channels": ["yquant:feishu"],
               "budgets": hr.budgets(properties, client_wait=180),
               "receipt": str(tmp_path / "receipt.json")}
    return SimpleNamespace(home=home, properties=properties, state=state, identities=identities,
                           calls=calls, persist=persist, successor=successor,
                           request=request, owner=owner, raw_process_identity=raw_process_identity)


class Clock:
    def __init__(self):
        self.now = 0
    def __call__(self):
        return self.now
    def sleep(self, seconds):
        self.now += seconds


@pytest.mark.parametrize("fault", ["permission", "malformed", "missing-cgroup"])
@pytest.mark.parametrize("reused", [False, True])
def test_old_exit_depends_on_stat_not_cgroup(hr, world, tmp_path, monkeypatch, fault, reused):
    world.successor()
    proc = tmp_path / "proc"
    old_dir = proc / str(OLD["pid"])
    old_dir.mkdir(parents=True)
    start = OLD["start_time"] + 1 if reused else OLD["start_time"]
    (old_dir / "stat").write_text("41 (old gateway) " + " ".join(["S"] + ["0"] * 18 + [str(start)]))
    if fault != "missing-cgroup":
        (old_dir / "cgroup").write_text("unsupported\n")
    real_read = Path.read_text

    def read(path, *args, **kwargs):
        if path == old_dir / "cgroup" and fault == "permission":
            raise PermissionError("fixture cgroup denied")
        return real_read(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", read)
    real_identity = hr.process_identity
    monkeypatch.setattr(hr, "process_identity", lambda pid:
                        world.raw_process_identity(pid, proc) if pid == OLD["pid"] else real_identity(pid))
    if reused:
        assert hr.healthy_snapshot(world.home, world.owner, old=OLD)["identity"] == NEW
    else:
        with pytest.raises(hr.RestartError, match="old.*exit"):
            hr.healthy_snapshot(world.home, world.owner, old=OLD)


@pytest.mark.parametrize("fault", ["permission", "malformed", "short", "bad-start", "bad-state"])
def test_unknown_old_stat_keeps_public_execute_pending(hr, world, tmp_path, monkeypatch, fault):
    proc = tmp_path / "proc"
    old_dir = proc / str(OLD["pid"])
    old_dir.mkdir(parents=True)
    stat = old_dir / "stat"
    state = "?" if fault == "bad-state" else "S"
    start = "bad" if fault == "bad-start" else str(OLD["start_time"])
    stat.write_text("41 (old gateway) " + " ".join([state] + ["0"] * 18 + [start]))
    if fault in {"malformed", "short"}:
        stat.write_text("invalid" if fault == "malformed" else "41 (old gateway) S")
    real_read = Path.read_bytes

    def read(path, *args, **kwargs):
        if path == stat and fault == "permission":
            raise PermissionError("fixture stat denied")
        return real_read(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_bytes", read)
    fake_identity = hr.process_identity
    dispatched = []

    def restart(argv, **kwargs):
        dispatched.append(argv)
        world.successor()
        monkeypatch.setattr(hr, "process_identity", lambda pid:
                            world.raw_process_identity(pid, proc) if pid == OLD["pid"] else fake_identity(pid))
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(hr, "command", restart)
    clock = Clock()
    receipt = hr.execute(world.request, clock=clock, sleep=clock.sleep)
    assert receipt["status"] == "pending"
    assert len(dispatched) == 1


@pytest.mark.parametrize("state", [None, "Z", "X", "x"])
def test_confirmed_process_exit_needs_no_cgroup(hr, tmp_path, state):
    if state is not None:
        process_dir = tmp_path / "41"
        process_dir.mkdir()
        (process_dir / "stat").write_text("41 (old) " + " ".join([state] + ["0"] * 18 + ["123"]))
    assert hr.process_identity(41, tmp_path) is None


@pytest.mark.parametrize("platforms", [1, True, None, [], {}, "connected"])
def test_unknown_platform_shape_is_controlled(hr, world, platforms):
    world.state["platforms"] = platforms
    world.persist()
    assert hr.probe(world.home) == ("unknown", None)


def test_budget_reads_210_stop_90_start_not_180(hr, world):
    assert hr.budgets(world.properties) == {
        "stop": 210, "start": 90, "connect": 90, "client_wait": 310, "total": 400}


@pytest.mark.parametrize("value", ["infinity", "0", "0s", "garbage", "1s trailing", "999999d"])
def test_unbounded_or_unknown_unit_timeout_refuses(hr, value):
    with pytest.raises(hr.RestartError):
        hr.duration(value)


def test_pm_inline_launcher_bound_by_owner_not_argv(hr, world):
    assert hr.healthy_snapshot(world.home, world.owner)["identity"] == OLD
    assert hr.discover(world.home)["old"] == OLD


@pytest.mark.parametrize("mutation", ["old", "old-alive", "old-code", "stale-platform", "no-platform",
                                      "stopped", "healthy-false", "bad-start", "wrong-mainpid"])
def test_successor_negative_cases(hr, world, mutation):
    if mutation != "old":
        world.successor()
    if mutation == "old-alive":
        world.identities[41] = OLD
    elif mutation == "old-code":
        world.state["code_sha"] = "b" * 40
    elif mutation == "stale-platform":
        world.state["platforms"]["yquant:feishu"].update(writer_pid=41, writer_start_time=123)
    elif mutation == "no-platform":
        world.state["platforms"] = {}
    elif mutation == "stopped":
        world.state["gateway_state"] = "stopped"
    elif mutation == "healthy-false":
        world.state["healthy"] = False
    elif mutation == "bad-start":
        world.state["start_time"] = 1
    elif mutation == "wrong-mainpid":
        world.properties["MainPID"] = "999"
    world.persist()
    with pytest.raises(hr.RestartError):
        hr.healthy_snapshot(world.home, world.owner, expected_sha=SHA, old=OLD,
                            channels=["yquant:feishu"])


def test_client_180_timeout_observes_same_job_only_once(hr, world, monkeypatch):
    clock = Clock()
    def restart(argv, **kwargs):
        world.calls.append((argv, kwargs))
        assert kwargs["timeout"] == 180
        clock.now = 180
        world.properties.update(Job="77 /org/freedesktop/systemd1/job/77", ActiveState="deactivating")
        raise subprocess.TimeoutExpired(argv, 180)
    def sleep(seconds):
        clock.sleep(seconds)
        if clock.now >= 302:
            world.properties["ActiveState"] = "active"
            world.successor()
    monkeypatch.setattr(hr, "command", restart)
    receipt = hr.execute(world.request, clock=clock, sleep=sleep)
    assert receipt["status"] == "ok"
    assert receipt["client_timeout"] is True
    assert any(item["Job"].startswith("77 ") for item in receipt["observations"])
    assert len(world.calls) == 1
    assert world.calls[0][0] == ["systemctl", "--user", "restart", "hermes-gateway.service"]
    assert hr.receipt_result(world.request)["successor"]["identity"] == NEW
    with pytest.raises(FileExistsError):
        hr.execute(world.request, clock=clock, sleep=sleep)
    assert len(world.calls) == 1


def test_timeout_and_old_healthy_stays_pending_not_success(hr, world, monkeypatch):
    clock = Clock()
    def timeout(argv, **kw):
        world.calls.append(argv)
        clock.now = 180
        world.properties["Job"] = "77 /job/77"
        raise subprocess.TimeoutExpired(argv, 180)
    monkeypatch.setattr(hr, "command", timeout)
    receipt = hr.execute(world.request, clock=clock, sleep=clock.sleep)
    assert receipt["status"] == "pending"
    assert receipt["restart_exit"] is None
    assert receipt["observations"][-1]["Job"] == "77 /job/77"
    assert len(world.calls) == 1


@pytest.mark.parametrize("failure", ["same-cgroup", "non-owned-helper", "existing-job", "restart-failed"])
def test_failed_isolation_or_action_never_succeeds(hr, world, failure):
    clock = Clock()
    if failure == "same-cgroup":
        world.identities[os.getpid()]["cgroup"] = OLD["cgroup"] + "/worker"
    elif failure == "non-owned-helper":
        original = hr.unit_show
        hr.unit_show = lambda scope, unit: ({"MainPID": "999", "ControlGroup": "/elsewhere"}
                                          if unit == "restart.service" else original(scope, unit))
    elif failure == "existing-job":
        world.properties["Job"] = "88 /job/88"
    else:
        hr.command = lambda *a, **kw: SimpleNamespace(returncode=1)
    receipt = hr.execute(world.request, clock=clock, sleep=clock.sleep)
    assert receipt["status"] == "failed"
    if failure != "restart-failed":
        assert not world.calls


@pytest.mark.parametrize("bad", ["operation", "old", "expected_sha", "status", "successor", "restart_exit"])
def test_wrong_receipt_never_green(hr, world, bad):
    world.successor()
    snapshot = hr.healthy_snapshot(world.home, world.owner, expected_sha=SHA, old=OLD,
                                   channels=world.request["channels"])
    receipt = {"operation": "test-op", "old": OLD, "expected_sha": SHA, "status": "ok",
               "successor": snapshot, "restart_exit": 0, "isolation_verified": True,
               "job_completed": True, "unit_result": "success"}
    Path(world.request["receipt"]).write_text(json.dumps(receipt))
    assert hr.receipt_result(world.request)["status"] == "ok"
    receipt[bad] = "invalid"
    Path(world.request["receipt"]).write_text(json.dumps(receipt))
    with pytest.raises(hr.RestartError):
        hr.receipt_result(world.request)


@pytest.mark.parametrize("fault", ["permission", "malformed"])
def test_unknown_caller_cgroup_is_possible_self(hr, world, tmp_path, monkeypatch, fault):
    proc = tmp_path / "proc"
    caller = proc / str(os.getpid())
    caller.mkdir(parents=True)
    (caller / "stat").write_text(
        f"{os.getpid()} (upgrader) " + " ".join(["S"] + ["0"] * 18 + ["999"]))
    (caller / "cgroup").write_text("unsupported\n")
    real_read = Path.read_text

    def read(path, *args, **kwargs):
        if path == caller / "cgroup" and fault == "permission":
            raise PermissionError("fixture caller cgroup denied")
        return real_read(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", read)
    fake_identity = hr.process_identity
    monkeypatch.setattr(hr, "process_identity", lambda pid:
                        world.raw_process_identity(pid, proc) if pid == os.getpid()
                        else fake_identity(pid))
    prepared = []
    dispatch = hr.schedule(world.home, SHA, tmp_path / "backup", prepared=prepared.append)
    assert dispatch["status"] == "scheduled"
    assert dispatch["self_restart"] is True
    assert prepared[0]["self_restart"] is True
    assert len(world.calls) == 1


def test_schedule_self_returns_scheduled_independent_argv(hr, world, tmp_path):
    world.identities[os.getpid()]["cgroup"] = OLD["cgroup"] + "/worker"
    original = hr.unit_show
    hr.unit_show = lambda scope, unit: ({"ControlGroup": "/user.slice/independent.service"}
                                      if unit.startswith("hermes-restart-") else original(scope, unit))
    directory = tmp_path / "backup ; $(touch INJECTED)"
    dispatch = hr.schedule(world.home, SHA, directory)
    assert dispatch["status"] == "scheduled"
    assert dispatch["self_restart"] is True
    argv = world.calls[0][0]
    assert argv[0] == "systemd-run" and "--user" in argv
    assert "--" in argv and "-lc" not in argv and "nohup" not in argv
    assert argv[-1] == dispatch["request"]
    assert Path(dispatch["request"]).parent == directory
    assert not (tmp_path / "INJECTED").exists()
    assert not Path(dispatch["receipt"]).exists()


def test_schedule_wrong_cgroup_refuses_without_fallback(hr, world, tmp_path):
    original = hr.unit_show
    hr.unit_show = lambda scope, unit: ({"ControlGroup": OLD["cgroup"] + "/child"}
                                      if unit.startswith("hermes-restart-") else original(scope, unit))
    with pytest.raises(hr.RestartError, match="independent"):
        hr.schedule(world.home, SHA, tmp_path / "backup")
    assert len(world.calls) == 1


def test_process_identity_reads_ticks_and_cgroup_with_pm_launcher(hr, tmp_path):
    process = tmp_path / "52"
    process.mkdir()
    (process / "stat").write_text("52 (PM python (inline)) " + " ".join(["S"] + ["0"] * 18 + ["987"]))
    (process / "cgroup").write_text("0::/user.slice/hermes-gateway.service\n")
    (process / "cmdline").write_bytes(b"python\0-I\0-c\0PM launcher\0")
    assert hr.process_identity(52, proc=tmp_path) == {
        "pid": 52, "start_time": 987, "cgroup": "/user.slice/hermes-gateway.service"}


def test_observe_cli_is_read_only_and_pending_exit3(hr, world, tmp_path):
    request = tmp_path / "request.json"
    request.write_text(json.dumps(world.request))
    receipt = {"operation": "test-op", "old": OLD, "expected_sha": SHA, "status": "pending"}
    output = Path(world.request["receipt"])
    output.write_text(json.dumps(receipt))
    before = output.read_bytes()
    result = subprocess.run([sys.executable, "-B", str(SCRIPT), "--request", str(request), "--observe"],
                            capture_output=True, text=True, cwd=ROOT, timeout=10)
    assert result.returncode == 3
    assert json.loads(result.stdout)["status"] == "pending"
    assert output.read_bytes() == before
    assert not output.with_suffix(".claim").exists()


def test_failed_observe_cli_nonzero(hr, world, tmp_path):
    request = tmp_path / "request.json"
    request.write_text(json.dumps(world.request))
    Path(world.request["receipt"]).write_text(json.dumps({
        "operation": "test-op", "old": OLD, "expected_sha": SHA, "status": "failed"}))
    result = subprocess.run([sys.executable, "-B", str(SCRIPT), "--request", str(request), "--observe"],
                            capture_output=True, text=True, cwd=ROOT, timeout=10)
    assert result.returncode == 1
    assert json.loads(result.stdout)["status"] == "failed"


def test_async_helper_cli_subprocess_writes_its_own_terminal_receipt(hr, world, tmp_path):
    """Actual separate interpreter/CLI; only process and systemd I/O are simulated."""
    bootstrap = tmp_path / "fake_systemd_child.py"
    bootstrap.write_text('''import importlib.util, json, os, sys
from pathlib import Path
from types import SimpleNamespace
spec = importlib.util.spec_from_file_location("isolated_restart", sys.argv[1])
hr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hr)
request = json.loads(Path(sys.argv[2]).read_text())
old = request["old"]
new = {"pid": 42, "start_time": 456, "cgroup": old["cgroup"]}
identities = {old["pid"]: old, os.getpid(): {
    "pid": os.getpid(), "start_time": 999, "cgroup": "/independent.service"}}
properties = dict(request["properties"])
hr.process_identity = lambda pid: identities.get(pid)
def show(scope, unit):
    if scope != "user":
        raise hr.RestartError("not this scope")
    if unit == request["unit"]:
        return dict(properties)
    return {"MainPID": str(os.getpid()), "ControlGroup": "/independent.service"}
hr.unit_show = show
def command(argv, **kwargs):
    Path(sys.argv[3]).write_text(json.dumps({"argv": argv, "timeout": kwargs["timeout"]}))
    identities.pop(old["pid"])
    identities[42] = new
    properties["MainPID"] = "42"
    state_path = Path(request["home"]) / "gateway_state.json"
    state = json.loads(state_path.read_text())
    state.update(new)
    for platform in state["platforms"].values():
        platform.update(writer_pid=42, writer_start_time=456)
    state_path.write_text(json.dumps(state))
    return SimpleNamespace(returncode=0)
hr.command = command
raise SystemExit(hr.main(["--request", sys.argv[2]]))
''')
    processes = []
    outputs = []
    action_log = tmp_path / "action.json"
    original_show = hr.unit_show
    hr.unit_show = lambda scope, unit: ({"ControlGroup": "/independent.service"}
                                      if unit.startswith("hermes-restart-") else original_show(scope, unit))
    world.identities[os.getpid()]["cgroup"] = OLD["cgroup"] + "/worker"
    def launch(argv, **kwargs):
        assert argv[0] == "systemd-run" and "--property=Type=exec" in argv
        output = (tmp_path / "helper.stdout").open("w")
        outputs.append(output)
        process = subprocess.Popen([sys.executable, "-B", str(bootstrap), str(SCRIPT),
                                    argv[-1], str(action_log)], cwd=ROOT,
                                   stdout=output, stderr=subprocess.STDOUT)
        processes.append(process)
        return SimpleNamespace(returncode=0)
    hr.command = launch
    persisted = []
    dispatch = hr.schedule(world.home, SHA, tmp_path / "backup", prepared=lambda d: persisted.append(d))
    assert persisted[0]["request"] == dispatch["request"]
    assert dispatch["status"] == "scheduled" and dispatch["self_restart"] is True
    try:
        assert processes[0].wait(timeout=10) == 0
    finally:
        for output in outputs:
            output.close()
        for process in processes:
            if process.poll() is None:
                process.kill()
                process.wait()
    assert json.loads((tmp_path / "helper.stdout").read_text())["status"] == "ok"
    action = json.loads(action_log.read_text())
    assert action == {"argv": ["systemctl", "--user", "restart", "hermes-gateway.service"],
                      "timeout": 310}
    world.successor()
    request = hr.read_json(Path(dispatch["request"]))
    receipt = hr.receipt_result(request)
    assert receipt["status"] == "ok" and receipt["isolation_verified"] is True
    before = Path(dispatch["receipt"]).read_bytes()
    assert hr.main(["--request", dispatch["request"], "--observe"]) == 0
    assert Path(dispatch["receipt"]).read_bytes() == before


@pytest.mark.parametrize("after", ["unit-failed", "channel-failed", "show-timeout"])
def test_post_dispatch_failure_and_uncertainty_remain_distinct(hr, world, after):
    clock = Clock()
    original_show = hr.unit_show
    def command(argv, **kwargs):
        if after == "unit-failed":
            world.properties.update(Result="exit-code", ActiveState="failed")
        elif after == "channel-failed":
            world.successor()
            world.state["platforms"]["yquant:feishu"]["state"] = "disconnected"
            world.persist()
        else:
            def unavailable(scope, unit):
                raise subprocess.TimeoutExpired(["systemctl", "show", unit], 10)
            hr.unit_show = unavailable
        return SimpleNamespace(returncode=0)
    hr.command = command
    receipt = hr.execute(world.request, clock=clock, sleep=clock.sleep)
    assert receipt["status"] == ("failed" if after == "unit-failed" else "pending")
    if after == "channel-failed":
        assert clock.now == 90
    if after == "show-timeout":
        assert receipt["dispatch_started_at"]
    hr.unit_show = original_show


def test_prepared_record_written_before_dispatch(hr, world, tmp_path):
    prepared = []
    def command(argv, **kwargs):
        assert len(prepared) == 1
        assert Path(prepared[0]["request"]).is_file()
        return SimpleNamespace(returncode=1)
    hr.command = command
    with pytest.raises(hr.DispatchFailed):
        hr.schedule(world.home, SHA, tmp_path / "backup", prepared=prepared.append)


def test_missing_or_non_systemd_owner_never_dispatches(hr, world, tmp_path):
    world.identities[41]["cgroup"] = "/manual"
    with pytest.raises(hr.RestartError, match="non-systemd"):
        hr.schedule(world.home, SHA, tmp_path / "backup")
    assert not world.calls


def test_unit_show_real_subprocess_uses_fake_binary_only(hr, tmp_path, monkeypatch):
    binary = tmp_path / "systemctl"
    log = tmp_path / "argv.json"
    binary.write_text(f"#!{sys.executable}\nimport json, sys\nfrom pathlib import Path\n"
                      f"Path({str(log)!r}).write_text(json.dumps(sys.argv[1:]))\n"
                      "print('Id=hermes-gateway.service\\nLoadState=loaded\\nJob=0')\n")
    binary.chmod(0o755)
    monkeypatch.setenv("PATH", str(tmp_path))
    properties = hr.unit_show("user", "hermes-gateway.service")
    assert properties["Job"] == "0"
    argv = json.loads(log.read_text())
    assert argv[:3] == ["--user", "show", "hermes-gateway.service"]
    assert "--property=TimeoutStopUSec" in argv
    assert "--property=TimeoutStartUSec" in argv
    assert not any(action in argv for action in ["restart", "daemon-reload", "kill"])


@pytest.mark.parametrize("status", ["ok", "failed", "pending", "wrong-operation"])
def test_updater_real_scheduling_receipt_seam(hr, world, tmp_path, monkeypatch, status):
    spec = importlib.util.spec_from_file_location(
        "upgrade_restart_seam", ROOT / "scripts/upgrade/upgrade_hermes_agent.py")
    assert spec is not None and spec.loader is not None
    ua = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = ua
    spec.loader.exec_module(ua)
    monkeypatch.setattr(ua, "_restart_helper", lambda: hr)
    monkeypatch.setattr(ua.time, "sleep", lambda seconds: pytest.fail("terminal receipt must not wait"))
    monkeypatch.setenv("HERMES_HOME", str(world.home))
    cfg = ua.UpgradeConfig(repo=tmp_path, version_ref=SHA, backup_dir=tmp_path / "backup",
                           dry_run=False, restart=True, push=False, rollback_manifest=None,
                           yes=True, verbose=False)
    manifest = {"post_head": SHA, "commands": [], "_manifest_path": str(tmp_path / "manifest.json")}
    def dispatch(argv, **kwargs):
        # The updater must publish pending and exact operation identity BEFORE
        # the independent service can start draining/killing its caller.
        persisted = json.loads((tmp_path / "manifest.json").read_text())
        assert persisted["restart_status"] == "pending"
        assert persisted["restart_request"] == argv[-1]
        request = hr.read_json(Path(argv[-1]))
        receipt = {"operation": request["operation"], "old": OLD, "expected_sha": SHA,
                   "status": status if status != "wrong-operation" else "ok",
                   "observed_at": "fixture-terminal", "isolation_verified": True,
                   "job_completed": True, "unit_result": "success", "restart_exit": 0}
        if status in {"ok", "wrong-operation"}:
            world.successor()
            receipt["successor"] = hr.healthy_snapshot(world.home, request, old=OLD,
                                                       expected_sha=SHA, channels=request["channels"])
        if status == "wrong-operation":
            receipt["operation"] = "another-operation"
        Path(request["receipt"]).write_text(json.dumps(receipt))
        return SimpleNamespace(returncode=0)
    hr.command = dispatch
    if status in {"failed", "wrong-operation"}:
        with pytest.raises(ua.UpgradeError):
            ua.schedule_detached_restart(cfg, manifest)
        assert manifest["restart_status"] == ("failed" if status == "failed" else "pending")
    else:
        ua.schedule_detached_restart(cfg, manifest)
        assert manifest["restart_status"] == status
    on_disk = json.loads(Path(manifest["restart_log"]).read_text())
    assert on_disk["status"] == (status if status != "wrong-operation" else "ok")
    assert ua.verify_gateway_post(cfg, manifest) == ("healthy" if status == "ok" else "unknown")


def test_degraded_live_owner_can_restart_but_precheck_is_not_healthy(hr, world, tmp_path):
    world.state["platforms"]["yquant:feishu"]["state"] = "disconnected"
    world.persist()
    assert hr.probe(world.home)[0] == "unknown"
    dispatch = hr.schedule(world.home, SHA, tmp_path / "backup")
    request = hr.read_json(Path(dispatch["request"]))
    assert dispatch["status"] == "scheduled"
    assert request["channels"] == ["yquant:feishu"]
