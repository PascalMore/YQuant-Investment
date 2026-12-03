#!/usr/bin/env python3
"""Bounded, systemd-owned Hermes restart and read-only receipt observation.

No Hermes imports, argv scanning, fallback gateway, unit edits, retries or rollback.
Only the explicitly selected home's gateway_state.json is read. Unsupported owners
fail closed. A transient oneshot (not a timer/installed service) owns the restart;
the caller never owns the receipt and never waits for its own gateway to drain.
"""
from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import uuid
from datetime import datetime, timezone
from typing import Callable

PROPERTIES = (
    "Id", "LoadState", "ActiveState", "SubState", "MainPID", "ControlGroup",
    "TimeoutStopUSec", "TimeoutStartUSec", "Job", "Result",
)
CONTROL_TIMEOUT = 10
CONNECT_TIMEOUT = 90
POLL_INTERVAL = 2


class RestartError(RuntimeError):
    """Unsupported or unverified restart; never permission to try another backend."""


class DispatchFailed(RestartError):
    """The service manager returned an explicit nonzero dispatch result."""


def read_json(path: Path) -> dict:
    """Read one JSON object, rejecting malformed/unknown records."""
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise RestartError("JSON object required")
    return value


def atomic_json(path: Path, value: dict) -> None:
    """Publish one receipt atomically; only the helper writes its receipt."""
    temporary = path.with_name(path.name + f".{os.getpid()}.tmp")
    with temporary.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2)
        handle.flush()
        os.fsync(handle.fileno())
    temporary.replace(path)


def command(argv: list[str], *, timeout: float = CONTROL_TIMEOUT) -> subprocess.CompletedProcess:
    """Run a fixed argv without a shell and with a finite client deadline."""
    return subprocess.run(argv, capture_output=True, text=True, timeout=timeout)


def controller(scope: str) -> list[str]:
    """Select only supported systemd scopes."""
    if scope not in {"user", "system"}:
        raise RestartError("unsupported systemd scope")
    return ["systemctl"] + (["--user"] if scope == "user" else [])


def unit_show(scope: str, unit: str) -> dict:
    """Read exact unit properties; never refresh or edit the unit."""
    if not re.fullmatch(r"[A-Za-z0-9_.@\\:-]+\.service", unit):
        raise RestartError("invalid unit name")
    result = command(controller(scope) + ["show", unit, "--no-pager"] +
                     [f"--property={name}" for name in PROPERTIES])
    if result.returncode:
        raise RestartError("systemd show failed")
    properties = dict(line.split("=", 1) for line in result.stdout.splitlines() if "=" in line)
    if properties.get("LoadState") != "loaded" or properties.get("Id") != unit:
        raise RestartError("unit not loaded or exact owner not identified")
    return properties


def process_identity(pid: int, proc: Path = Path("/proc")) -> dict | None:
    """Read PID/start identity; None proves exit, unreadable stat stays unverified.

    An unavailable cgroup is empty, not evidence of exit. Old-instance checks
    need only stat; live owner and helper checks still require a verified cgroup.
    """
    try:
        fields = (proc / str(pid) / "stat").read_bytes().rsplit(b")", 1)[1].split()
        start_time = int(fields[19])
        if fields[0] not in b"R S D T t Z X x K W P I".split() or start_time <= 0:
            raise ValueError("invalid process state or start time")
        if fields[0] in {b"Z", b"X", b"x"}:
            return None
    except FileNotFoundError:
        return None
    except (OSError, IndexError, ValueError) as exc:
        raise RestartError("process exit unverified: stat unavailable or malformed") from exc
    try:
        groups = (proc / str(pid) / "cgroup").read_text().splitlines()
        group = next(line[3:] for line in groups if line.startswith("0::/"))
    except (OSError, UnicodeError, StopIteration):
        group = ""
    return {"pid": pid, "start_time": start_time, "cgroup": group}


def within(group: str, parent: str) -> bool:
    """Whether group belongs to an exact cgroup subtree (not a string prefix)."""
    return bool(parent and parent != "/" and (group == parent or group.startswith(parent + "/")))


def live_record(home: Path) -> tuple[dict, dict]:
    """Bind a runtime record to a live Linux process, without inspecting argv."""
    state = read_json(home / "gateway_state.json")
    pid = state.get("pid")
    if type(pid) is not int or pid <= 0 or state.get("kind") != "hermes-gateway":
        raise RestartError("missing gateway owner identity")
    identity = process_identity(pid)
    if (not identity or not identity["cgroup"]
            or state.get("start_time") != identity["start_time"]):
        raise RestartError("stale runtime owner")
    return state, identity


def discover(home: Path) -> dict:
    """Resolve one state owner to one loaded systemd service; ambiguity refuses."""
    state, identity = live_record(home)
    services = [part for part in identity["cgroup"].split("/") if part.endswith(".service")]
    if not services:
        raise RestartError("non-systemd gateway is not verified; use manual restart")
    unit = services[-1]
    owners = []
    for scope in ("user", "system"):
        try:
            properties = unit_show(scope, unit)
        except (RestartError, OSError, subprocess.TimeoutExpired):
            continue
        if (properties.get("MainPID") == str(identity["pid"])
                and within(identity["cgroup"], properties.get("ControlGroup", ""))):
            owners.append({"scope": scope, "unit": unit, "properties": properties,
                           "old": identity, "home": str(home.resolve())})
    if len(owners) != 1:
        raise RestartError("gateway systemd owner missing or ambiguous")
    return owners[0]


def duration(value: str) -> float:
    """Parse systemd's finite duration syntax (show prints e.g. 3min 30s)."""
    scales = {"us": 1e-6, "ms": .001, "s": 1, "min": 60, "h": 3600, "d": 86400}
    tokens = re.findall(r"([0-9]+(?:\.[0-9]+)?)(us|ms|min|s|h|d)", value)
    if not tokens or re.sub(r"([0-9]+(?:\.[0-9]+)?)(us|ms|min|s|h|d)", "", value).strip():
        raise RestartError("finite systemd timeout required")
    seconds = sum(float(number) * scales[unit] for number, unit in tokens)
    if not math.isfinite(seconds) or not 0 < seconds <= 86400:
        raise RestartError("systemd timeout outside bounded supported range")
    return seconds


def budgets(properties: dict, *, client_wait: float | None = None) -> dict:
    """Keep stop/start, channel connection and client transport budgets separate."""
    stop = duration(properties["TimeoutStopUSec"])
    start = duration(properties["TimeoutStartUSec"])
    client = stop + start + CONTROL_TIMEOUT if client_wait is None else client_wait
    if not math.isfinite(client) or not 0 < client <= stop + start + CONTROL_TIMEOUT:
        raise RestartError("invalid client wait budget")
    return {"stop": stop, "start": start, "connect": CONNECT_TIMEOUT,
            "client_wait": client, "total": stop + start + CONNECT_TIMEOUT + CONTROL_TIMEOUT}


def job_pending(properties: dict) -> bool:
    """Read systemctl's Job id; missing/unknown output is not a completed job."""
    value = properties.get("Job", "").split(" ")[0]
    if not value.isdigit():
        raise RestartError("systemd job identity unavailable")
    return int(value) != 0


def healthy_snapshot(home: Path, owner: dict, *, expected_sha: str | None = None,
                     old: dict | None = None, channels: list[str] | None = None) -> dict:
    """Require live service owner, booted code and per-channel writer identities."""
    state, identity = live_record(home)
    properties = unit_show(owner["scope"], owner["unit"])
    if (properties.get("ActiveState") != "active" or properties.get("SubState") != "running"
            or properties.get("MainPID") != str(identity["pid"])
            or not within(identity["cgroup"], properties.get("ControlGroup", ""))
            or state.get("gateway_state") != "running" or state.get("healthy") is False
            or state.get("restart_requested") is True or job_pending(properties)):
        raise RestartError("gateway is not healthy")
    if old is not None:
        prior = process_identity(old["pid"])
        if identity == old or (prior and prior["start_time"] == old["start_time"]):
            raise RestartError("old gateway instance has not exited")
    if expected_sha is not None and state.get("code_sha") != expected_sha:
        raise RestartError("booted SHA mismatch")
    platforms = state.get("platforms")
    if not isinstance(platforms, dict) or not platforms:
        raise RestartError("channel health unavailable")
    required = channels if channels is not None else list(platforms)
    if not required:
        raise RestartError("channel health unavailable")
    for name in required:
        platform = platforms.get(name)
        if (not isinstance(platform, dict) or platform.get("state") != "connected"
                or platform.get("needs_attention") is True
                or platform.get("writer_pid") != identity["pid"]
                or platform.get("writer_start_time") != identity["start_time"]):
            raise RestartError("channel not connected by current owner")
    # A concurrent owner change invalidates the whole observation.
    if process_identity(identity["pid"]) != identity:
        raise RestartError("owner changed during observation")
    return {"identity": identity, "code_sha": state.get("code_sha"), "channels": required}


def probe(home: Path) -> tuple[str, dict | None]:
    """Read-only precheck; absent/negative/unsupported data is never healthy."""
    try:
        owner = discover(home)
        snapshot = healthy_snapshot(home, owner)
        return "healthy", snapshot
    except (RestartError, OSError, ValueError, KeyError, subprocess.TimeoutExpired):
        return "unknown", None


def receipt_result(request: dict) -> dict:
    """Read the exact operation's receipt, rejecting wrong identities and bad success."""
    receipt = read_json(Path(request["receipt"]))
    if (receipt.get("operation") != request["operation"]
            or receipt.get("old") != request["old"]
            or receipt.get("expected_sha") != request["expected_sha"]
            or receipt.get("status") not in {"pending", "ok", "failed"}):
        raise RestartError("invalid restart receipt")
    if receipt["status"] == "ok":
        snapshot = healthy_snapshot(Path(request["home"]), request,
                                    expected_sha=request["expected_sha"],
                                    old=request["old"], channels=request["channels"])
        action_ok = (type(receipt.get("restart_exit")) is int and receipt["restart_exit"] == 0) or (
            receipt.get("restart_exit") is None and receipt.get("client_timeout") is True
            and receipt.get("job_completed") is True and receipt.get("unit_result") == "success")
        if (snapshot != receipt.get("successor") or not action_ok
                or receipt.get("isolation_verified") is not True
                or receipt.get("job_completed") is not True
                or receipt.get("unit_result") != "success"):
            raise RestartError("receipt does not prove current restart success")
    return receipt


def execute(request: dict, *, clock: Callable = time.monotonic,
            sleep: Callable = time.sleep) -> dict:
    """Perform exactly one restart; client timeout leads only to observation.

    Claim survives crashes. Re-executing the request cannot issue a second restart.
    Pending receipt deliberately stays pending if the bounded helper is interrupted.
    """
    receipt_path = Path(request["receipt"])
    claim = receipt_path.with_suffix(".claim")
    with claim.open("x"):
        pass
    receipt = {"operation": request["operation"], "old": request["old"],
               "expected_sha": request["expected_sha"], "status": "pending",
               "job_before": request["properties"].get("Job"), "observations": []}
    atomic_json(receipt_path, receipt)
    try:
        own = process_identity(os.getpid())
        target = request["properties"]["ControlGroup"]
        helper = unit_show(request["scope"], request["helper_unit"])
        if (not own or within(own["cgroup"], target)
                or not within(own["cgroup"], helper.get("ControlGroup", ""))
                or helper.get("MainPID") != str(own["pid"])):
            raise RestartError("restart helper is not independently systemd-owned")
        receipt["isolation_verified"] = True
        current = unit_show(request["scope"], request["unit"])
        if budgets(current, client_wait=request["budgets"]["client_wait"]) != request["budgets"]:
            raise RestartError("unit budgets changed or request budgets invalid")
        live_owner = discover(Path(request["home"]))
        if (process_identity(request["old"]["pid"]) != request["old"]
                or any(live_owner[key] != request[key] for key in ("scope", "unit", "old"))
                or current.get("MainPID") != str(request["old"]["pid"])
                or job_pending(current)):
            raise RestartError("owner changed or job already running; observe, do not restart")
        deadline = clock() + request["budgets"]["total"]
        receipt["dispatch_started_at"] = datetime.now(timezone.utc).isoformat()
        atomic_json(receipt_path, receipt)
        try:
            result = command(controller(request["scope"]) + ["restart", request["unit"]],
                             timeout=request["budgets"]["client_wait"])
            receipt["restart_exit"] = result.returncode
            if result.returncode:
                raise RestartError("systemctl restart failed; no retry")
        except subprocess.TimeoutExpired:
            receipt["client_timeout"] = True
            receipt["restart_exit"] = None
        # A completed stop/start gets its own connection window. A still-running
        # systemd job after client timeout keeps the original stop+start budget.
        connect_deadline = None
        while clock() < deadline and (connect_deadline is None or clock() < connect_deadline):
            properties = unit_show(request["scope"], request["unit"])
            observation = {key: properties.get(key) for key in
                           ("Job", "MainPID", "ActiveState", "Result")}
            if not receipt["observations"] or receipt["observations"][-1] != observation:
                receipt["observations"].append(observation)
            receipt["observation_count"] = receipt.get("observation_count", 0) + 1
            pending = job_pending(properties)
            if not pending:
                if properties.get("Result") not in {"success", None}:
                    receipt.update(status="failed", reason="systemd unit result failed",
                                   unit_result=properties["Result"])
                    break
                if connect_deadline is None:
                    connect_deadline = min(deadline, clock() + request["budgets"]["connect"])
            try:
                snapshot = healthy_snapshot(Path(request["home"]), request,
                                            expected_sha=request["expected_sha"],
                                            old=request["old"], channels=request["channels"])
                if not pending:
                    if properties.get("Result") != "success":
                        raise RestartError("unit result not successful")
                    receipt.update(status="ok", successor=snapshot, job_completed=True,
                                   unit_result=properties["Result"])
                    break
            except RestartError:
                pass  # A bounded observation, never a retry of the restart action.
            atomic_json(receipt_path, receipt)
            sleep(min(POLL_INTERVAL, max(0, deadline - clock())))
        if receipt["status"] == "pending":
            receipt["reason"] = "observation budget exhausted; do not re-dispatch"
    except (RestartError, OSError, ValueError, KeyError, subprocess.TimeoutExpired) as exc:
        # Loss of observation after dispatch cannot establish that systemd stopped
        # the job. Preserve uncertainty instead of encouraging another restart.
        uncertain = ("dispatch_started_at" in receipt
                     and receipt.get("restart_exit") in {None, 0})
        receipt.update(status="pending" if uncertain else "failed", reason=str(exc))
    receipt["observed_at"] = datetime.now(timezone.utc).isoformat()
    atomic_json(receipt_path, receipt)
    return receipt


def schedule(home: Path, expected_sha: str, directory: Path,
             *, prepared: Callable | None = None) -> dict:
    """Dispatch a finite transient unit; return scheduled, never a health PASS."""
    if not re.fullmatch(r"[0-9a-f]{40}", expected_sha):
        raise RestartError("exact expected boot SHA required")
    owner = discover(home)
    state, identity = live_record(home)
    channels = state.get("platforms")
    if identity != owner["old"] or not isinstance(channels, dict) or not channels:
        raise RestartError("stable owner and expected channel inventory required")
    budget = budgets(owner["properties"])
    operation = uuid.uuid4().hex
    directory.mkdir(parents=True, exist_ok=True)
    request_path = directory.resolve() / f"hermes-restart-{operation}.json"
    receipt_path = request_path.with_suffix(".result.json")
    helper_unit = f"hermes-restart-{operation}.service"
    request = {**owner, "operation": operation, "expected_sha": expected_sha,
               "channels": list(channels), "budgets": budget,
               "receipt": str(receipt_path), "helper_unit": helper_unit}
    with request_path.open("x", encoding="utf-8") as handle:
        json.dump(request, handle, indent=2)
    own = process_identity(os.getpid())
    # Unknown caller membership may still be inside the gateway being drained.
    self_restart = (own is None or not own["cgroup"]
                    or within(own["cgroup"], owner["properties"]["ControlGroup"]))
    argv = ["systemd-run"] + (["--user"] if owner["scope"] == "user" else []) + [
        "--quiet", "--collect", f"--unit={helper_unit}", "--property=Type=exec",
        f"--property=RuntimeMaxSec={math.ceil(budget['total'] + CONTROL_TIMEOUT)}",
        "--", sys.executable, "-B", str(Path(__file__).resolve()),
        "--request", str(request_path)]
    dispatch = {"status": "scheduled", "request": str(request_path), "receipt": str(receipt_path),
                "self_restart": self_restart, "budgets": budget, "argv": argv}
    if prepared is not None:
        prepared(dispatch)
    result = command(argv)
    if result.returncode:
        raise DispatchFailed(f"transient restart dispatch failed; request: {request_path}")
    try:
        helper = unit_show(owner["scope"], helper_unit)
    except RestartError as exc:
        # A fast oneshot can already be collected. Its identity-bound receipt
        # must prove that it checked isolation itself before dispatching.
        if not receipt_path.exists() or receipt_result(request).get("isolation_verified") is not True:
            raise RestartError(f"independent helper cgroup not verified; observe {receipt_path}") from exc
    else:
        group = helper.get("ControlGroup", "")
        if (not group or within(group, owner["properties"]["ControlGroup"])
                or within(owner["properties"]["ControlGroup"], group)):
            raise RestartError(f"independent helper cgroup not verified; observe {receipt_path}")
    return dispatch


def main(argv: list[str] | None = None) -> int:
    """Execute a pre-created request once, or observe its receipt without mutations."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", required=True, type=Path)
    parser.add_argument("--observe", action="store_true")
    args = parser.parse_args(argv)
    try:
        request = read_json(args.request)
        result = receipt_result(request) if args.observe else execute(request)
        print(json.dumps(result, indent=2))
        return {"ok": 0, "pending": 3, "failed": 1}[result["status"]]
    except (RestartError, OSError, ValueError, KeyError) as exc:
        print(f"restart unverified: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
