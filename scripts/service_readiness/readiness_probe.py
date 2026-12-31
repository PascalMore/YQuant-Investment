#!/usr/bin/env python3.12
"""Audit DSA and the shared Gateway; keep TA-CN and single-channel diagnostics explicit.

The probe uses only local GET calls and local process/systemd/journal
queries.  The optional report is the sole writable artifact and is replaced
atomically.  Each status line is emitted as one JSON object (ndJSON).
"""

from __future__ import annotations

import argparse
import fcntl
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import Future
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock, Thread
from typing import Any, Iterator


# Reserve ten seconds of the 90s systemd window for launch and teardown.
ALL_BUDGET_SECONDS = 80.0
_OUTPUT_LOCK = Lock()
_COMMAND_DEADLINE = ContextVar[float | None]("command_deadline", default=None)
_LAST_DSA_STATE = ContextVar[dict[str, Any] | None]("last_dsa_state", default=None)

DSA_HEALTH_URL = "http://127.0.0.1:8888/health"
DSA_API_HEALTH_URL = "http://127.0.0.1:8888/api/health"
TACN_READYZ_URL = "http://localhost:8000/api/readyz"
TACN_HEALTH_URL = "http://localhost:8000/api/health"

DSA_SERVICE_NAME = "DSA"
TACN_SERVICE_NAME = "TA-CN"
GW_SERVICE_NAME = "hermes-gateway"
GW_YQUANT_SERVICE_NAME = "gw-yquant"
GW_YINGLONG_SERVICE_NAME = "gw-yinglong"

# ``--all`` observes exactly these two main items, in report order. TA-CN
# is NOT part of the default set and is never probed, timed, counted or
# reported unless an operator asks for it explicitly.
ALL_SERVICES = (DSA_SERVICE_NAME, GW_SERVICE_NAME)
# ``--service`` keeps the two main items plus the explicit diagnostics.
SERVICE_CHOICES = (
    DSA_SERVICE_NAME,
    GW_SERVICE_NAME,
    TACN_SERVICE_NAME,
    GW_YQUANT_SERVICE_NAME,
    GW_YINGLONG_SERVICE_NAME,
)
GW_SERVICES = (GW_SERVICE_NAME, GW_YQUANT_SERVICE_NAME, GW_YINGLONG_SERVICE_NAME)

DSA_UNIT = "daily-stock-analysis.service"
TACN_UNIT = "tradingagents-cn.service"

# After the 2026-10-27 multiplexed-gateway migration ONE systemd user unit
# (``hermes-gateway.service``) serves every profile, so both gateway
# readiness probes now target that single unit. The former per-profile
# units (``hermes-gateway-yquant.service`` /
# ``hermes-gateway-yinglong.service``) were deleted from disk and no
# longer exist.
GW_UNIT = "hermes-gateway.service"

# The multiplexed gateway serves many profiles from one unit, so the unit
# journal can no longer attribute a connection to a profile. The
# authoritative per-profile source is the gateway state file below.
GW_SERVICE_PROFILES = {
    GW_YQUANT_SERVICE_NAME: "yquant",
    GW_YINGLONG_SERVICE_NAME: "yinglong",
}
# The aggregate ``hermes-gateway`` item judges both named channels of the
# one shared process, always in this order.
GW_CHANNEL_PROFILES = ("yquant", "yinglong")
GW_PLATFORM = "feishu"
GATEWAY_STATE_PATH = Path.home() / ".hermes" / "gateway_state.json"

DEFAULT_TIMEOUT = 10.0
DEFAULT_INTERVAL = 5.0
DEFAULT_MAX_RETRIES = 3
DEFAULT_TOTAL_WAIT = 120.0
# DSA cold-start budget is frozen by RFC-10-010 §5.3.1 / SPEC §5.4.1 /
# DESIGN-10-010 §2.2 to exactly 14s measured API-ready + 10s safety
# margin = 24 seconds. The CLI rejects any value other than 24.0 so
# future callers cannot silently shorten the budget nor grow it into
# an unbounded wait.
DEFAULT_DSA_BUDGET_SECONDS = 24.0
DSA_HEALTH_LISTEN = "127.0.0.1:8888"
DSA_CGROUP_UNIT_FRAGMENT = "daily-stock-analysis.service"
EXIT_OK = 0
EXIT_FAILED = 1
EXIT_TIMEOUT = 2
EXIT_BAD_ARGS = 3
EXIT_INTERNAL = 10

SCRIPT_PATH = Path(__file__).resolve()
REPORT_PATH = SCRIPT_PATH.parents[2] / "logs" / "cold-start-report.json"
PLATFORM_CONNECTED_PATTERNS = re.compile(
    r"(?:\bconnected\b|session\s+started|platform\s*.*\bconnected\b|websocket\s*.*\bconnected\b)",
    re.IGNORECASE,
)
# Tests may replace this value without consuming a fake systemd response.
UNIT_ACTIVE_TS_OVERRIDE: int | None = None


class _CompletedProcess:
    """Small subprocess result seam used by offline tests."""

    __slots__ = ("returncode", "stdout", "stderr")

    def __init__(self, returncode: int, stdout: Any = "", stderr: Any = "") -> None:
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


def _run(
    cmd: list[str],
    *,
    timeout: float | None = None,
    capture: bool = False,
    text: bool | None = None,
    check: bool = False,
) -> _CompletedProcess:
    """Run a read-only local command behind an injectable test seam."""

    timeout = DEFAULT_TIMEOUT if timeout is None else min(timeout, DEFAULT_TIMEOUT)
    kwargs: dict[str, Any] = {"check": check}
    if capture:
        kwargs["capture_output"] = True
    else:
        kwargs["stdout"] = subprocess.DEVNULL  # keep ps output out of ndJSON
    if text is not None:
        kwargs["text"] = text
    deadline = _COMMAND_DEADLINE.get()
    if deadline is not None:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise subprocess.TimeoutExpired(cmd, 0)
        timeout = min(timeout, remaining)
    result = subprocess.run(list(cmd), timeout=timeout, **kwargs)
    return _CompletedProcess(
        result.returncode,
        result.stdout if capture else "",
        result.stderr if capture else "",
    )


def _journal(unit_name: str, since_ts: int) -> _CompletedProcess:
    """Read only the selected user unit's journal since its active timestamp.

    All YQuant readiness targets (DSA, TA-CN and the shared Gateway) are
    started under ``systemd --user``. The systemd journal records their
    records under the ``_SYSTEMD_USER_UNIT`` field, NOT the
    system-wide ``_SYSTEMD_UNIT`` field — querying the latter would
    always return empty output and silently mask the real readiness
    evidence. This helper is the single chokepoint for every caller
    that consumes unit journal entries (currently only
    ``probe_gwy_journal_connected``).
    """

    return _run(
        [
            "journalctl",
            f"--since=@{since_ts}",
            f"_SYSTEMD_USER_UNIT={unit_name}",
            "--output=short-iso",
            "--no-pager",
        ],
        timeout=10,
        capture=True,
        text=True,
    )


def _http_get(
    url: str, timeout: float, *, parse_json: bool = False
) -> tuple[bool, int | None, str | None, Any | None]:
    """Perform one bounded GET and return success, status, error, and body."""

    if parse_json:
        cmd = ["curl", "-sf", "--max-time", str(timeout), url]
    else:
        cmd = [
            "curl",
            "-sf",
            "-o",
            "/dev/null",
            "-w",
            "%{http_code}",
            "--max-time",
            str(timeout),
            url,
        ]
    # Local health checks must not inherit a proxy on interactive invocations.
    cmd[1:1] = ["-q", "--noproxy", "*"]
    try:
        result = _run(cmd, timeout=timeout, capture=True, text=True)
    except subprocess.TimeoutExpired:
        return False, None, "timeout", None
    except FileNotFoundError:
        return False, None, "curl_not_found", None

    if result.returncode != 0:
        # curl -f still supplies the HTTP code via -w on HTTP errors.
        raw = (result.stdout or "").strip()
        if not parse_json and re.fullmatch(r"[1-5][0-9]{2}", raw):
            return False, int(raw), f"http_status_{raw}", None
        error = "timeout" if result.returncode == 28 else f"curl_exit_{result.returncode}"
        return False, None, error, None

    if parse_json:
        try:
            payload = json.loads(result.stdout or "")
        except json.JSONDecodeError as exc:
            return False, None, f"invalid_json:{exc.msg}", None
        return True, 200, None, payload
    raw_status = (result.stdout or "").strip()
    status = int(raw_status) if re.fullmatch('[0-9]{3}', raw_status) else 0
    if status == 200:
        return True, status, None, None
    return False, status, f"http_status_{status}", None


def _build_state(
    *,
    service: str,
    status: str,
    probe: str,
    probe_http_status: int | None,
    probe_error: str | None,
    probe_count: int,
    elapsed_seconds: float,
    platform_connected: str | None,
    platform_evidence: str | None,
) -> dict[str, Any]:
    """Build the minimum status object required by the readiness contract."""

    return {
        "service": service,
        "status": status,
        "probe": probe,
        "probe_http_status": probe_http_status,
        "probe_error": probe_error,
        "probe_count": probe_count,
        "elapsed_seconds": round(float(elapsed_seconds), 3),
        "platform_connected": platform_connected,
        "platform_evidence": platform_evidence,
        "side_effect_free": True,
    }


def _emit(state: dict[str, Any]) -> None:
    with _OUTPUT_LOCK:
        sys.stdout.write(json.dumps(state, ensure_ascii=False) + "\n")
        sys.stdout.flush()
    if state["service"] == DSA_SERVICE_NAME:
        _LAST_DSA_STATE.set(state)


# Individual probe functions -------------------------------------------------


def probe_dsa_p1(timeout: float) -> tuple[bool, int | None, str | None]:
    ok, status, error, _ = _http_get(DSA_HEALTH_URL, timeout)
    return ok, status, error


def probe_dsa_p2(timeout: float) -> tuple[bool, int | None, str | None]:
    ok, status, error, _ = _http_get(DSA_API_HEALTH_URL, timeout)
    return ok, status, error


def probe_dsa_p3() -> tuple[bool, int | None, str | None]:
    return _probe_pid_alive(DSA_UNIT)


def probe_tacn_p1() -> tuple[bool, int | None, str | None]:
    try:
        result = _run(["ss", "-tlnp"], capture=True, text=True, timeout=10)
    except FileNotFoundError:
        return False, None, "ss_not_found"
    except subprocess.TimeoutExpired:
        return False, None, "ss_timeout"
    if result.returncode != 0:
        return False, None, (result.stderr or "").strip() or "ss_failed"
    if re.search(r"(?:\*|0\.0\.0\.0|127\.0\.0\.1|::):8000(?:\s|$)", result.stdout or ""):
        return True, None, None
    return False, None, "port_not_bound"


def probe_tacn_p2(timeout: float) -> tuple[bool, int | None, str | None]:
    ok, status, error, _ = _http_get(TACN_READYZ_URL, timeout)
    return ok, status, error


def probe_tacn_p3(timeout: float) -> tuple[bool, int | None, str | None]:
    ok, status, error, payload = _http_get(TACN_HEALTH_URL, timeout, parse_json=True)
    if not ok:
        return False, status, error
    if isinstance(payload, dict) and payload.get("success") is True:
        return True, 200, None
    return False, 200, "success_false"


def probe_tacn_p4() -> tuple[bool, int | None, str | None]:
    return _probe_pid_alive(TACN_UNIT)


def probe_gwy_p1(unit_name: str) -> tuple[bool, int | None, str | None]:
    try:
        result = _run(["systemctl", "--user", "is-active", "--quiet", unit_name], timeout=10)
    except FileNotFoundError:
        return False, None, "systemctl_not_found"
    except subprocess.TimeoutExpired:
        return False, None, "systemctl_timeout"
    return result.returncode == 0, None, None if result.returncode == 0 else "inactive"


def _sanitize_evidence(line: str) -> str:
    """Keep only timestamp and a bounded connection category."""

    timestamp = line[:25].strip()
    lowered = line.lower()
    if "session started" in lowered:
        category = "session started"
    elif "websocket" in lowered and "connected" in lowered:
        category = "websocket connected"
    elif "platform" in lowered and "connected" in lowered:
        category = "platform connected"
    elif "connected" in lowered and "profile:" in lowered:
        match = re.search(r"profile:\s*([A-Za-z0-9_.-]{1,64})", line)
        category = f"connected (profile: {match.group(1)})" if match else "connected"
    else:
        category = "connected"
    return f"{timestamp[:64]} [{category}]"[:128]


def probe_gwy_journal_connected(
    unit_name: str, unit_active_ts: int
) -> tuple[bool, str | None, str | None, str | None]:
    """Find bounded, redacted connection evidence in the unit journal.

    This is **unit-level corroboration only**. The multiplexed gateway
    serves every profile from one unit, so a journal ``connected`` line
    cannot be attributed to a specific profile — two profiles would
    share one piece of evidence. The authoritative per-profile judgement
    is :func:`probe_gwy_p3`, which evaluates the shared snapshot.
    """

    try:
        result = _journal(unit_name, unit_active_ts)
    except subprocess.TimeoutExpired:
        return False, None, None, "journal_timeout"
    except (OSError, UnicodeError):
        return False, None, None, "journal_unreadable"
    if result.returncode != 0:
        return False, None, None, "journal_unreadable"
    for line in (result.stdout or "").splitlines():
        if PLATFORM_CONNECTED_PATTERNS.search(line):
            timestamp = line[:25].strip() or None
            return True, timestamp, _sanitize_evidence(line), None
    return False, None, None, None


def _reject_nonfinite(value: str) -> None:
    raise ValueError("not a JSON number")


def _read_gateway_state() -> tuple[dict[str, Any] | None, str | None]:
    """Read and parse the multiplexed gateway state file.

    Returns ``(payload, error)``. The file is JSON; any read or parse
    failure is reported as an error so the caller can degrade to
    "no evidence" instead of raising.
    """

    try:
        raw = GATEWAY_STATE_PATH.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None, "gateway_state_missing"
    except (OSError, UnicodeError):
        return None, "gateway_state_unreadable"
    try:
        payload = json.loads(raw, parse_constant=_reject_nonfinite)
    except (ValueError, RecursionError):
        return None, "gateway_state_invalid_json"
    if not isinstance(payload, dict):
        return None, "gateway_state_invalid_payload"
    return payload, None


def _gateway_key(profile: str) -> str:
    """The only state-file key that can attribute a connection to a profile."""

    return f"{profile}:{GW_PLATFORM}"


def _gateway_profiles(service: str) -> tuple[str, ...]:
    """Channels this service judges; the aggregate judges both, aliases one."""

    if service == GW_SERVICE_NAME:
        return GW_CHANNEL_PROFILES
    return (GW_SERVICE_PROFILES[service],)


def _read_process_start_ticks(pid: int) -> int | None:
    """Return this process's start-time ticks (``/proc/<pid>/stat`` field 22).

    ``None`` means the current generation cannot be proven: the file is
    unreadable, truncated, belongs to another PID, or the field is not a
    decimal integer. The value stays internal to the round — it never
    reaches ndJSON, stderr or the report.
    """

    try:
        raw = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    close = raw.rfind(")")
    if close < 0:
        return None
    if not raw.startswith(f"{pid} (") or raw[close + 1:close + 2] != " ":
        return None
    fields = raw[close + 1 :].split()
    if len(fields) <= 19 or not re.fullmatch(r"[0-9]+", fields[19]):
        return None
    try:
        return int(fields[19])
    except ValueError:
        return None


def probe_gwy_p2(unit_name: str, main_pid: int | None = None) -> tuple[bool, None, str | None]:
    """Check the resolved PID, querying the unit only for standalone calls."""
    if main_pid is None:
        main_pid, error = _unit_main_pid(unit_name)
        if main_pid is None:
            return False, None, error
    return _probe_pid_alive_pid(main_pid)


def _observe_gateway_process(unit_name: str) -> tuple[dict[str, Any], int | None]:
    """Record each available fact, but only release ticks for a healthy process."""
    active, _, active_error = probe_gwy_p1(unit_name)
    pid, pid_error = _unit_main_pid(unit_name)
    alive = ticks = alive_error = None
    if pid is not None:
        alive, _, alive_error = probe_gwy_p2(unit_name, pid)
        if alive and _has_budget():
            ticks = _read_process_start_ticks(pid)
    error = None
    if not active:
        error = active_error or "inactive"
    elif pid is None:
        error = pid_error or "no_main_pid"
    elif not alive:
        error = alive_error or "pid_dead"
    elif ticks is None or not _has_budget():
        error = "process_identity_unknown"
    process = {
        "active": active if active_error in (None, "inactive") else None,
        "main_pid": pid,
        "alive": alive if alive_error in (None, "pid_dead") else None,
        "error": error,
    }
    return process, None if error else ticks


_GATEWAY_TIMESTAMP = re.compile(
    r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-](?:[01]\d|2[0-3]):?[0-5]\d)?",
    re.ASCII,
)


def _gateway_evidence(updated_at: Any, profile: str) -> str | None:
    """Rebuild a bounded, redacted evidence string from ``updated_at``.

    Only a whole-string ISO date-time is accepted; the timestamp is
    rebuilt from the parsed value so untrusted text never survives.
    """

    if not isinstance(updated_at, str) or not _GATEWAY_TIMESTAMP.fullmatch(updated_at):
        return None
    try:
        parsed = datetime.fromisoformat(updated_at)
    except ValueError:
        return None
    evidence = f"{parsed.isoformat()} [connected (profile: {profile})]"
    return evidence if len(evidence) <= 128 else None


def _root_identity_error(payload: dict[str, Any], main_pid: int, ticks: int) -> str | None:
    """Root writer fields may never contradict this round's process identity."""

    for key, expected, minimum in (("pid", main_pid, 1), ("start_time", ticks, 0)):
        if key not in payload:
            continue
        value = payload[key]
        if type(value) is not int or value < minimum:
            return "platform_identity_unknown"
        if value != expected:
            return "platform_state_stale"
    return None


def probe_gwy_p3(
    profile: str,
    payload: dict[str, Any] | None,
    read_error: str | None,
    main_pid: int,
    ticks: int,
) -> tuple[bool, str | None, str | None]:
    """P-GWY-3 — judge ONE channel key from this round's shared snapshot.

    The caller owns the single read/parse of the root state file and the
    single process identity observation; this function performs no I/O
    and never lets one key's outcome decide the other. Returns
    ``(confirmed, evidence, error)``.
    """

    if read_error is not None or payload is None:
        return False, None, read_error
    platforms = payload.get("platforms")
    if not isinstance(platforms, dict):
        return False, None, "gateway_state_no_platforms"

    key = _gateway_key(profile)
    if key not in platforms:
        return False, None, "platform_not_found"
    entry = platforms[key]
    if not isinstance(entry, dict):
        return False, None, "platform_invalid"

    # An entry may declare its own ownership; a conflict is a mismatch,
    # but a missing declaration never rejects a legitimately named key.
    for field, expected in (("profile", profile), ("platform", GW_PLATFORM)):
        if field in entry and entry[field] != expected:
            return False, None, "platform_owner_mismatch"

    writer_pid = entry.get("writer_pid")
    if writer_pid is None:
        return False, None, "platform_writer_pid_missing"
    if type(writer_pid) is not int or writer_pid <= 0:
        return False, None, "platform_writer_pid_invalid"
    if writer_pid != main_pid:
        return False, None, "platform_state_stale"

    writer_start = entry.get("writer_start_time")
    if type(writer_start) is not int or writer_start < 0:
        return False, None, "platform_identity_unknown"
    if writer_start != ticks:
        return False, None, "platform_state_stale"

    root_error = _root_identity_error(payload, main_pid, ticks)
    if root_error is not None:
        return False, None, root_error

    state = entry.get("state")
    if not isinstance(state, str):
        return False, None, "platform_state_invalid"
    if state != "connected":
        return False, None, "platform_not_connected"

    return True, _gateway_evidence(entry.get("updated_at"), profile), None


def _unit_main_pid(unit_name: str) -> tuple[int | None, str | None]:
    """Read a user unit's MainPID; returns ``(pid, error)``.

    ``pid`` is ``None`` whenever the unit has no live main process. The
    error strings are shared by P-GWY-2 and the gateway staleness guard
    so both report the same reason when the unit is down.
    """

    try:
        shown = _run(
            ["systemctl", "--user", "show", "-p", "MainPID", unit_name, "--value"],
            capture=True,
            text=True,
            timeout=10,
        )
    except FileNotFoundError:
        return None, "systemctl_not_found"
    except subprocess.TimeoutExpired:
        return None, "systemctl_timeout"
    if shown.returncode != 0:
        return None, "show_failed"
    pid = (shown.stdout or "").strip()
    if not pid.isascii() or not pid.isdecimal():
        return None, "no_main_pid"
    try:
        value = int(pid)
    except ValueError:
        return None, "no_main_pid"
    return (value, None) if value > 0 else (None, "no_main_pid")


def _probe_pid_alive_pid(main_pid: int) -> tuple[bool, int | None, str | None]:
    """Check that a known PID is still alive."""

    try:
        process = _run(["ps", "-p", str(main_pid)], timeout=10)
    except FileNotFoundError:
        return False, None, "ps_not_found"
    except subprocess.TimeoutExpired:
        return False, None, "ps_timeout"
    return process.returncode == 0, None, None if process.returncode == 0 else "pid_dead"


def _probe_pid_alive(unit_name: str) -> tuple[bool, int | None, str | None]:
    main_pid, error = _unit_main_pid(unit_name)
    if main_pid is None:
        return False, None, error
    return _probe_pid_alive_pid(main_pid)


def _unit_for_service(service: str) -> str:
    return {
        DSA_SERVICE_NAME: DSA_UNIT,
        TACN_SERVICE_NAME: TACN_UNIT,
        GW_SERVICE_NAME: GW_UNIT,
        GW_YQUANT_SERVICE_NAME: GW_UNIT,
        GW_YINGLONG_SERVICE_NAME: GW_UNIT,
    }[service]


def _has_budget() -> bool:
    deadline = _COMMAND_DEADLINE.get()
    return deadline is None or time.monotonic() < deadline


def _unit_active_ts(unit_name: str) -> int | None:
    """Skip auxiliary journal collection if the current start cannot be located."""

    if UNIT_ACTIVE_TS_OVERRIDE is not None:
        return UNIT_ACTIVE_TS_OVERRIDE
    legacy_override = getattr(_run, "_UNIT_ACTIVE_TS_OVERRIDE", None)
    if legacy_override is not None:
        return int(legacy_override)
    try:
        result = _run(
            [
                "systemctl",
                "--user",
                "show",
                "-p",
                "ActiveEnterTimestamp",
                unit_name,
                "--value",
            ],
            capture=True,
            text=True,
            timeout=10,
        )
        raw = (result.stdout or "").strip()
        match = re.search(r"(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2}:\d{2})", raw)
        if result.returncode == 0 and match:
            parsed = datetime.strptime(
                f"{match.group(1)} {match.group(2)}", "%Y-%m-%d %H:%M:%S"
            )
            return int(parsed.timestamp())
    except (OSError, ValueError, OverflowError, subprocess.SubprocessError):
        return None
    return None


# Round evaluators -----------------------------------------------------------


def _probe_pid_and_listener() -> tuple[int | None, str | None, int | None, list[str]]:
    """Return (main_pid, error, listener_pid, ls_cache_lines) for DSA's P-DSA-3 + P-DSA-4.

    The cache is exposed so ``_probe_dsa_with_budget`` can answer P-DSA-4's
    consistency checks without re-invoking ``ss -ltnp``. Listener PID is
    parsed only from a single ``127.0.0.1:8888`` line; if multiple distinct
    PIDs listen the round marks ``listener_pid_ambiguous`` so a foreign
    process squatting on 8888 cannot masquerade as DSA's ready evidence.
    """

    ls_cache: list[str] = []
    main_pid, error = _unit_main_pid(DSA_UNIT)
    if main_pid is None:
        return None, error, None, ls_cache
    alive, _, error = _probe_pid_alive_pid(main_pid)
    if not alive:
        return main_pid, error, None, ls_cache

    try:
        ss_result = _run(["ss", "-ltnp"], capture=True, text=True, timeout=10)
    except FileNotFoundError:
        return main_pid, None, None, ls_cache
    except subprocess.TimeoutExpired:
        return main_pid, "ss_timeout", None, ls_cache
    if ss_result.returncode != 0:
        return main_pid, None, None, ls_cache
    raw_lines: list[str] = [str(line) for line in ((ss_result.stdout or "").splitlines())]
    ls_cache = raw_lines
    listener_pids: set[int] = set()
    for line in raw_lines:
        if line.split()[3:4] == [DSA_HEALTH_LISTEN]:
            listener_pids.update(map(int, re.findall(r"\bpid=([0-9]+)\b", line)))
    if not listener_pids:
        return main_pid, None, None, ls_cache
    if len(listener_pids) > 1:
        return main_pid, "listener_pid_ambiguous", None, ls_cache
    return main_pid, None, next(iter(listener_pids)), ls_cache


def _cgroup_for_pid(pid: int) -> str | None:
    """Read ``/proc/<pid>/cgroup`` and return the raw, trimmed text.

    Errors (``No such file or directory``, permission denied) become
    ``None``; the caller decides whether a missing cgroup is fatal. We
    intentionally swallow permission errors so a partial read does not
    produce a false ``cgroup_mismatch`` against the systemd default.
    """

    try:
        return Path(f"/proc/{pid}/cgroup").read_text(encoding="utf-8", errors="replace")
    except (FileNotFoundError, PermissionError, OSError):
        return None


def _probe_dsa_p4(main_pid: int, listener_pid: int | None) -> tuple[bool, int | None, str | None]:
    """P-DSA-4 — MainPID == listener PID, both inside the DSA unit cgroup.

    A standalone ``DSA_HEALTH_URL`` 200 is NOT sufficient evidence: an
    unrelated process squatting on 8888 would otherwise be able to mark
    DSA ready. This probe enforces the unit/PID/PORT/cgroup quaternary
    contract required by RFC-10-010 §4.3.1 / SPEC §3.2.1.
    """

    if not main_pid or main_pid <= 0:
        return False, None, "no_main_pid"
    if listener_pid is None:
        return False, None, "listener_not_found"
    if listener_pid != main_pid:
        return False, None, "listener_pid_mismatch"
    main_cgroup = _cgroup_for_pid(main_pid)
    listener_cgroup = _cgroup_for_pid(listener_pid)
    if main_cgroup is None or listener_cgroup is None:
        return False, None, "cgroup_unreadable"
    if main_cgroup != listener_cgroup:
        return False, None, "cgroup_mismatch"
    if not any(DSA_CGROUP_UNIT_FRAGMENT in line.split('/') for line in main_cgroup.splitlines()):
        return False, None, "cgroup_unit_mismatch"
    return True, None, None


def _probe_round_dsa(args: argparse.Namespace) -> dict[str, Any]:
    p1 = (DSA_HEALTH_URL, *probe_dsa_p1(args.timeout))
    p2: tuple[str, bool, int | None, str | None] | None = None
    if not p1[1]:
        p2 = (DSA_API_HEALTH_URL, *probe_dsa_p2(args.timeout))
    main_pid, p3_error, listener_pid, _ls = _probe_pid_and_listener()
    p3_ok = main_pid is not None and p3_error is None
    p3 = (f"systemd:{DSA_UNIT}", p3_ok, None, p3_error)
    if listener_pid is None:
        p4 = ("listener:127.0.0.1:8888", False, None, "listener_not_found")
    elif main_pid is None:
        p4 = ("listener:127.0.0.1:8888", False, None, "no_main_pid")
    else:
        p4 = ("listener:127.0.0.1:8888", *_probe_dsa_p4(main_pid, listener_pid))
    result: dict[str, Any] = {"P-DSA-1": p1, "P-DSA-3": p3, "P-DSA-4": p4}
    if p2 is not None:
        result["P-DSA-2"] = p2
    result["_listener_pid"] = listener_pid
    result["_main_pid"] = main_pid
    return result


def _evaluate_dsa(results: dict[str, Any]) -> str:
    p1 = results["P-DSA-1"][1]
    p2 = results.get("P-DSA-2", (None, False, None, None))[1]
    p3 = results["P-DSA-3"][1]
    p4 = results["P-DSA-4"][1]
    return "ready" if ((p1 or p2) and p3 and p4) else "starting"


def _probe_round_tacn(args: argparse.Namespace) -> dict[str, Any]:
    p1 = ("tcp:8000", *probe_tacn_p1())
    p2 = (TACN_READYZ_URL, *probe_tacn_p2(args.timeout))
    p3 = (TACN_HEALTH_URL, *probe_tacn_p3(args.timeout))
    p4 = (f"systemd:{TACN_UNIT}", *probe_tacn_p4())
    return {"P-TACN-1": p1, "P-TACN-2": p2, "P-TACN-3": p3, "P-TACN-4": p4}


def _evaluate_tacn(results: dict[str, Any]) -> str:
    p1, p2, p3, p4 = (results[f"P-TACN-{i}"][1] for i in range(1, 5))
    p3_error = results["P-TACN-3"][3]
    if p1 and p2 and p4 and (p3 or p3_error == "timeout"):
        return "ready"
    if p1 and p4 and not p2 and p3_error == "success_false":
        return "degraded"
    return "starting"


def _probe_round_gwy(service: str, unit: str) -> dict[str, Any]:
    """Share one process generation and snapshot, never a previous channel verdict."""
    process, ticks = _observe_gateway_process(unit)
    channels = {}
    results = {"process": process, "channels": channels}
    if ticks is not None:
        payload, read_error = _read_gateway_state()
    for profile in _gateway_profiles(service):
        if ticks is None:
            ok, evidence, error = False, None, "process_unavailable"
        else:
            ok, evidence, error = probe_gwy_p3(
                profile, payload, read_error, process["main_pid"], ticks
            )
        channels[_gateway_key(profile)] = {
            "platform_connected": "confirmed_at_boot" if ok else "unknown",
            "platform_evidence": evidence,
            "error": error,
        }
    if ticks is not None and _has_budget():
        since = _unit_active_ts(unit)
        if since is not None and _has_budget():
            results["P-GWY-3J"] = probe_gwy_journal_connected(unit, since)
    return results


def _evaluate_gwy(results: dict[str, Any]) -> tuple[str, str | None, str | None, str | None]:
    process = results["process"]
    channels = results["channels"]
    if process["error"]:
        return "starting", None, None, process["error"]
    for channel in channels.values():
        if channel["error"]:
            return "degraded", "unknown", None, channel["error"]
    evidence = next(iter(channels.values()))["platform_evidence"] if len(channels) == 1 else None
    return "ready", "confirmed_at_boot", evidence, None


def _state_probe_details(service: str, results: dict[str, Any]) -> tuple[str, int | None, str | None]:
    """Keep the HTTP target and status together; never mask an unmet prerequisite."""
    if service == DSA_SERVICE_NAME:
        http = results.get("P-DSA-2", results["P-DSA-1"])
        checks = (http, results["P-DSA-3"], results["P-DSA-4"])
    else:
        http = results["P-TACN-2"]
        checks = results.values()
    error = next((entry[3] for entry in checks if not entry[1] and entry[3]), None)
    return http[0], http[2], error


# State machine --------------------------------------------------------------


def _dsa_max_probes_before_deadline(interval: float, timeout: float, budget: float) -> int:
    """Closed-form integer cap from RFC §5.3.1 / DESIGN §2.3 schedule.

    Returns the maximum number of DSA probe rounds that can fully
    complete before the 24-second budget deadline, given the configured
    per-probe HTTP timeout and the inter-round sleep interval.

    The formula assumes each round costs at most ``timeout + interval``
    wall-clock time. ``timeout + interval`` is clamped to ``budget`` so
    extreme inputs cannot make the cap negative.
    """

    slot = max(float(timeout) + float(interval), 1e-9)
    slot = min(slot, float(budget))
    complete = int(float(budget - float(timeout)) // slot) + 1
    return max(1, complete)


def _probe_dsa_with_budget(
    args: argparse.Namespace,
    started: float,
    deadline: float,
    count: int,
    interval: float,
    max_retries: int,
    consecutive_failures: int,
) -> tuple[dict[str, Any] | None, dict[str, Any] | None, int, int]:
    """Run the DSA-specific bounded-wait state machine.

    Returns ``(ready_state, final_failed_state, next_count, next_consecutive_failures)``.

    Semantics (DESIGN §2.3, SPEC R-006):

    * ``now < deadline`` → at most one new probe round may run; any
      non-ready status stays ``starting`` regardless of consecutive
      failures or the closed-form cap, and the cap is purely a
      scheduling capacity (it never emits ``failed`` by itself).
    * ``now >= deadline`` → MUST NOT call ``_probe_round_dsa`` or
      ``systemctl``/``ss``/``curl`` for a new probe; the helper
      adjudicates synchronously based on the last cached failure
      observation plus ``consecutive_failures``. Only the threshold
      branch can produce a terminal ``failed``; otherwise final state
      stays ``starting`` and the per-service observation ends.
    * ``max_retries`` is honored only as the confirmation guard for
      that final ``failed`` emission.

    TA-CN and Gateway use their own retry policy in ``_poll_service``.
    """

    now = time.monotonic()
    elapsed = now - started
    # Check before computing the cap: a late worker may have no budget at all.
    if now >= deadline:
        if not count:
            raise TimeoutError("no DSA observation")
        final_state = _build_dsa_deadline_state(
            elapsed=elapsed,
            count=count,
            consecutive_failures=consecutive_failures,
            max_retries=max_retries,
        )
        _emit(final_state)
        if final_state["status"] == "failed":
            return None, final_state, count, consecutive_failures
        # Under-threshold: the deadline observation ends the per-service
        # observation. Return the final ``starting`` as ``ready_state``
        # so the caller's ``if ready_state is not None: return ready_state``
        # catches it and terminates the probe loop (DESIGN §2.3 rule 4).
        return final_state, None, count, consecutive_failures

    # Schedule-gate: once the closed-form cap has been fully exhausted
    # (``count >= cap``), the helper MUST NOT issue any further probe
    # rounds. Instead, it waits for the deadline to arrive (computing
    # the remaining wall time directly) and then adjudicates
    # synchronously — bypassing the outer loop to avoid a 7th probe
    # round (DESIGN §2.3 rule 5).
    cap = _dsa_max_probes_before_deadline(interval, args.timeout, deadline - started)
    if count >= cap:
        remaining = max(0.0, deadline - now)
        if remaining > 0:
            time.sleep(remaining)
        deadline_now = time.monotonic()
        deadline_elapsed = deadline_now - started
        final_state = _build_dsa_deadline_state(
            elapsed=deadline_elapsed,
            count=count,
            consecutive_failures=consecutive_failures,
            max_retries=max_retries,
        )
        _emit(final_state)
        if final_state["status"] == "failed":
            return None, final_state, count, consecutive_failures
        return final_state, None, count, consecutive_failures

    # Within the budget: run exactly one round and adjudicate it.
    probe_count = count + 1
    results = _probe_round_dsa(args)
    status = _evaluate_dsa(results)
    probe, http_status, error = _state_probe_details(DSA_SERVICE_NAME, results)
    last_error = None if status == "ready" else error or "consecutive_failures"
    state = _build_state(
        service=DSA_SERVICE_NAME,
        status=status,
        probe=probe,
        probe_http_status=http_status,
        probe_error=last_error,
        probe_count=probe_count,
        elapsed_seconds=time.monotonic() - started,
        platform_connected=None,
        platform_evidence=None,
    )
    _emit(state)

    if status == "ready":
        return state, None, probe_count, 0

    return None, None, probe_count, consecutive_failures + 1


def _build_dsa_deadline_state(
    *,
    elapsed: float,
    count: int,
    consecutive_failures: int,
    max_retries: int,
) -> dict[str, Any]:
    """Produce the single terminal DSA observation at the deadline.

    Per DESIGN §2.3 rule 4: emit one terminal ``failed`` only when
    ``consecutive_failures >= max_retries``; otherwise emit the final
    ``starting`` and end the per-service observation. No new probe is
    triggered in either branch (DESIGN §2.3 rule 4 + SPEC R-006).
    """
    last = _LAST_DSA_STATE.get()
    if last is None or last["probe_count"] != count:
        raise RuntimeError("missing DSA observation")
    status = "failed" if consecutive_failures >= max_retries else "starting"
    return dict(last, status=status, elapsed_seconds=round(elapsed, 3))


def probe_service(service: str, args: argparse.Namespace) -> dict[str, Any]:
    """Poll one target with an independent DSA window or the shared audit deadline."""
    started = time.monotonic()
    if service == DSA_SERVICE_NAME:
        deadline = started + float(getattr(args, "dsa_budget_seconds", DEFAULT_DSA_BUDGET_SECONDS))
    else:
        deadline = started + float(getattr(args, "total_wait", DEFAULT_TOTAL_WAIT))
    deadline = min(deadline, getattr(args, "audit_deadline", deadline))
    token = _COMMAND_DEADLINE.set(deadline)
    try:
        return _poll_service(service, args, started, deadline)
    finally:
        _COMMAND_DEADLINE.reset(token)


def _poll_service(
    service: str, args: argparse.Namespace, started: float, deadline: float
) -> dict[str, Any]:
    unit = _unit_for_service(service)
    interval = max(0.0, float(args.interval))
    max_retries = max(1, int(args.max_retries))
    count = 0
    consecutive_failures = 0

    _LAST_DSA_STATE.set(None)
    state = None
    while True:
        now = time.monotonic()
        if service == DSA_SERVICE_NAME:
            # DSA budget-gated state machine. The helper owns both the
            # ``_emit`` calls and the probe-count management; it returns
            # ``count`` so the outer loop does not increment on its own.
            ready_state, failed_state, count, next_cf = _probe_dsa_with_budget(
                args, started, deadline, count, interval, max_retries,
                consecutive_failures,
            )
            consecutive_failures = next_cf
            if ready_state is not None:
                return ready_state
            if failed_state is not None:
                return failed_state
            # Still inside the budget. Honor ``interval`` but never sleep
            # past the deadline; convert any remaining budget to the
            # next round's cadence.
            sleep_for = min(interval, max(0.0, deadline - time.monotonic()))
            if sleep_for > 0:
                time.sleep(sleep_for)
            continue
        if now >= deadline:
            if state is None:
                raise TimeoutError("no observation")
            # A deadline observation is not another probe. Keep profile-specific errors.
            state["elapsed_seconds"] = round(now - started, 3)
            if state["status"] == "starting":
                state["status"] = "failed"
            state["probe_error"] = state["probe_error"] or "total_timeout"
            _emit(state)
            return state
        count += 1
        if service == TACN_SERVICE_NAME:
            results = _probe_round_tacn(args)
            status = _evaluate_tacn(results)
            platform_connected = platform_evidence = None
            probe, http_status, error = _state_probe_details(service, results)
            if status == "ready":
                error = None
        else:
            results = _probe_round_gwy(service, unit)
            status, platform_connected, platform_evidence, error = _evaluate_gwy(results)
            http_status = None
            probe = "gateway_state:platform_connected"
            if status == "starting":
                probe = f"systemd:{unit}" if results['process']['active'] is not True else f"pid:{unit}"
        elapsed = time.monotonic() - started
        state = _build_state(
            service=service,
            status=status,
            probe=probe,
            probe_http_status=http_status,
            probe_error=error,
            probe_count=count,
            elapsed_seconds=elapsed,
            platform_connected=platform_connected,
            platform_evidence=platform_evidence,
        )
        if service == GW_SERVICE_NAME:
            state.update(process=results["process"], channels=results["channels"])
        _emit(state)

        if status == "ready":
            return state
        if status == "degraded" and service not in GW_SERVICES:
            return state

        if status == "starting":
            consecutive_failures += 1
        else:
            consecutive_failures = 0

        if status == "starting" and consecutive_failures >= max_retries:
            state["status"] = "failed"
            state["probe_error"] = error or "consecutive_failures"
            _emit(state)
            return state
        remaining = deadline - time.monotonic()
        if interval and remaining > 0:
            time.sleep(min(interval, remaining))


def _boot_id() -> str:
    try:
        value = Path("/proc/sys/kernel/random/boot_id").read_text(encoding="ascii").strip()
        if value:
            return value
    except (OSError, UnicodeError):
        pass
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _report_service(state: dict[str, Any]) -> dict[str, Any]:
    """Map ndJSON status fields to the cold-start report contract."""

    item = state.copy()
    item.pop("probe")
    http_status = item.pop("probe_http_status")
    if state["service"] == GW_SERVICE_NAME and http_status is not None:
        raise ValueError("unexpected gateway HTTP result")
    item.update(name=item.pop("service"), elapsed=item.pop("elapsed_seconds"),
                error=item.pop("probe_error"))
    if len(item) != len(state) - 2:
        raise ValueError("conflicting projection fields")
    return item


_STATE_ERRORS = {
    "gateway_state_missing", "gateway_state_unreadable", "gateway_state_invalid_json",
    "gateway_state_invalid_payload", "gateway_state_no_platforms",
}
_CHANNEL_ERRORS = _STATE_ERRORS | {
    "platform_not_found", "platform_invalid", "platform_owner_mismatch",
    "platform_writer_pid_missing", "platform_writer_pid_invalid", "platform_state_stale",
    "platform_identity_unknown", "platform_state_invalid", "platform_not_connected",
}


def _require(condition: bool) -> None:
    if not condition:
        raise ValueError("invalid report")


def _seconds(value: Any) -> bool:
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


def _validate_gateway(item: dict[str, Any]) -> None:
    process = item["process"]
    _require(type(process) is dict and set(process) == {"active", "main_pid", "alive", "error"})
    active, pid, alive, error = (process[k] for k in ("active", "main_pid", "alive", "error"))
    _require(active is None or type(active) is bool)
    _require(alive is None or type(alive) is bool)
    _require(pid is None or (type(pid) is int and pid > 0))
    _require(pid is not None or alive is None)
    system_errors = ("systemctl_not_found", "systemctl_timeout")
    if active is None:
        _require(error in system_errors)
    elif not active:
        _require(error == "inactive")
    elif pid is None:
        _require(error in (*system_errors, "show_failed", "no_main_pid"))
    elif alive is None:
        _require(error in ("ps_timeout", "ps_not_found"))
    elif not alive:
        _require(error == "pid_dead")
    else:
        _require(error in (None, "process_identity_unknown"))

    channels = item["channels"]
    _require(type(channels) is dict and set(channels) == set(map(_gateway_key, GW_CHANNEL_PROFILES)))
    reasons = []
    for profile in GW_CHANNEL_PROFILES:
        channel = channels[_gateway_key(profile)]
        _require(type(channel) is dict and set(channel) == {
            "platform_connected", "platform_evidence", "error"
        })
        reason, evidence = channel["error"], channel["platform_evidence"]
        reasons.append(reason)
        if error:
            _require(reason == "process_unavailable")
        if reason is None:
            _require(channel["platform_connected"] == "confirmed_at_boot")
            if evidence is not None:
                _require(isinstance(evidence, str) and len(evidence) <= 128)
                _require(_gateway_evidence(evidence.partition(" [")[0], profile) == evidence)
        else:
            _require(channel["platform_connected"] == "unknown" and evidence is None)
            _require(bool(error) or reason in _CHANNEL_ERRORS)
    if any(reason in _STATE_ERRORS for reason in reasons):
        _require(reasons[0] == reasons[1])
    summary = error or reasons[0] or reasons[1]
    _require(item["error"] == summary)
    _require(item["status"] == ("failed" if error else "degraded" if summary else "ready"))
    _require(item["platform_connected"] == (
        None if error else "unknown" if summary else "confirmed_at_boot"
    ))


def _validate_report(payload: dict[str, Any]) -> None:
    """Only this invocation's complete two-item format may reach the lock."""
    _require(type(payload) is dict and set(payload) == {
        "boot_id", "services", "total_wait_seconds", "side_effect_free"
    })
    _require(payload["side_effect_free"] is True)
    _require(isinstance(payload["boot_id"], str) and bool(payload["boot_id"]))
    services = payload["services"]
    _require(type(services) is list and len(services) == 2)
    fields = {"name", "status", "probe_count", "elapsed", "platform_connected",
              "platform_evidence", "error", "side_effect_free"}
    for name, item in zip(ALL_SERVICES, services, strict=True):
        expected = fields if name == DSA_SERVICE_NAME else fields | {"process", "channels"}
        _require(type(item) is dict and set(item) == expected and item["name"] == name)
        _require(item["side_effect_free"] is True and item["platform_evidence"] is None)
        _require(type(item["probe_count"]) is int and item["probe_count"] > 0)
        _require(_seconds(item["elapsed"]))
    dsa, gateway = services
    _require(dsa["platform_connected"] is None and dsa["status"] in ("starting", "failed", "ready"))
    if dsa["status"] == "ready":
        _require(dsa["error"] is None)
    else:
        _require(isinstance(dsa["error"], str) and bool(dsa["error"]))
    _validate_gateway(gateway)
    total = payload["total_wait_seconds"]
    _require(_seconds(total) and total == max(dsa["elapsed"], gateway["elapsed"]))


@contextmanager
def _report_lock(parent: Path) -> Iterator[None]:
    """Serialize report replacements using a lock on the report directory."""

    directory_fd = os.open(parent, os.O_RDONLY)
    try:
        lock_deadline = time.monotonic() + 2.0
        while True:
            try:
                fcntl.flock(directory_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                remaining = lock_deadline - time.monotonic()
                if remaining <= 0:
                    raise
                time.sleep(min(0.05, remaining))
        yield
    finally:
        fcntl.flock(directory_fd, fcntl.LOCK_UN)
        os.close(directory_fd)


def _write_report(path: Path, payload: dict[str, Any]) -> None:
    """Atomically replace a report; inability to write is warning-only."""

    try:
        _validate_report(payload)
        path.parent.mkdir(parents=True, exist_ok=True)
        with _report_lock(path.parent):
            fd, temporary = tempfile.mkstemp(
                prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent)
            )
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as stream:
                    json.dump(payload, stream, ensure_ascii=False, indent=2, allow_nan=False)
                    stream.write("\n")
                    stream.flush()
                    os.fsync(stream.fileno())
                os.replace(temporary, path)
            except BaseException:
                try:
                    os.unlink(temporary)
                except FileNotFoundError:
                    pass
                raise
    except Exception as exc:  # report persistence must not alter readiness
        print(f"readiness_probe: cannot write report: {type(exc).__name__}", file=sys.stderr)


def _build_report(services: list[dict[str, Any]], boot_id: str | None = None) -> dict[str, Any]:
    converted = [_report_service(state) for state in services]
    return {
        "boot_id": boot_id or _boot_id(),
        "services": converted,
        "total_wait_seconds": max(item["elapsed"] for item in converted),
        "side_effect_free": True,
    }


class _ArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        self.print_usage(sys.stderr)
        self.exit(EXIT_BAD_ARGS, f"{self.prog}: error: {message}\n")


def _build_arg_parser() -> argparse.ArgumentParser:
    parser = _ArgumentParser(
        prog="readiness_probe.py",
        description="Probe YQuant service readiness using bounded, read-only checks.",
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--service", choices=SERVICE_CHOICES)
    group.add_argument("--all", action="store_true")
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT)
    parser.add_argument("--interval", type=float, default=DEFAULT_INTERVAL)
    parser.add_argument("--max-retries", type=int, default=DEFAULT_MAX_RETRIES)
    parser.add_argument(
        "--dsa-budget-seconds",
        type=float,
        default=DEFAULT_DSA_BUDGET_SECONDS,
        help=(
            "DSA-only cold-start budget in seconds. The RFC-10-010 / "
            "DESIGN-10-010 freeze this value at exactly 14s measured "
            "API-ready + 10s safety margin = 24. Any other value is "
            "rejected with EXIT_BAD_ARGS=3; the parameter exists only "
            "for documentation / future re-evaluation, not for silent "
            "shrinking or unlimited growth."
        ),
    )
    parser.add_argument("--report", type=str)
    parser.add_argument("--boot-id", type=str)
    return parser


def _validate_args(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    if not 0 < args.timeout <= DEFAULT_TIMEOUT:
        parser.error("--timeout must be in (0, 10]")
    if not math.isfinite(args.interval) or args.interval < 0:
        parser.error("--interval must be non-negative")
    if args.max_retries < 1:
        parser.error("--max-retries must be at least 1")
    if args.dsa_budget_seconds != DEFAULT_DSA_BUDGET_SECONDS:
        parser.error(
            f"--dsa-budget-seconds must be exactly "
            f"{DEFAULT_DSA_BUDGET_SECONDS} (got {args.dsa_budget_seconds})"
        )
    if args.report is not None:
        try:
            requested = Path(args.report).expanduser().resolve(strict=False)
            allowed = REPORT_PATH.resolve(strict=False)
        except (OSError, RuntimeError, ValueError):
            parser.error("--report path cannot be resolved")
        if requested != allowed:
            parser.error(f"--report must be exactly {allowed}")


def _probe_all(args: argparse.Namespace) -> list[dict[str, Any]]:
    """Run independent observations, retaining canonical order in the report."""
    args.audit_deadline = time.monotonic() + ALL_BUDGET_SECONDS
    jobs = {name: Future() for name in ALL_SERVICES}

    def observe(name: str) -> None:
        try:
            jobs[name].set_result(probe_service(name, args))
        except Exception as exc:
            jobs[name].set_exception(exc)

    # A blocked local file read cannot be cancelled by subprocess timeouts.
    # Avoid an executor's unbounded interpreter-exit join in this one-shot CLI.
    workers = [Thread(target=observe, args=(name,), daemon=True) for name in jobs]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join(max(0.0, args.audit_deadline + 2.0 - time.monotonic()))
    if not all(job.done() for job in jobs.values()):
        raise TimeoutError("audit worker did not finish within deadline grace")
    return [job.result() for job in jobs.values()]


def main(argv: list[str] | None = None) -> int:
    parser = _build_arg_parser()
    args = parser.parse_args(argv)
    _validate_args(parser, args)
    try:
        final_states = _probe_all(args) if args.all else [probe_service(args.service, args)]
    except Exception as exc:  # unexpected command/runtime failure
        print(f"readiness_probe: internal error: {type(exc).__name__}", file=sys.stderr)
        return EXIT_INTERNAL

    if args.report:
        if args.all:
            try:
                _write_report(REPORT_PATH, _build_report(final_states, boot_id=args.boot_id))
            except Exception as exc:
                print(f"readiness_probe: cannot build report: {type(exc).__name__}", file=sys.stderr)
        else:
            print(
                "readiness_probe: skipping canonical report write for --service; "
                "use --all --report to write the two-service report",
                file=sys.stderr,
            )
    if any(state["status"] == "failed" for state in final_states):
        return EXIT_FAILED
    if any(
        state["probe_error"] == "total_timeout" and state["status"] != "degraded"
        for state in final_states
    ):
        return EXIT_TIMEOUT
    return EXIT_OK


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
