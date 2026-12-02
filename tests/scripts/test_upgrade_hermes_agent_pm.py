# -*- coding: utf-8 -*-
"""Tests for the PM-runtime compatibility path of
scripts/upgrade/upgrade_hermes_agent.py.

The defect these cover: the upgrade script installed and verified a
checkout-local venv, while Hermes actually executes from PM's committed
dependency environment. A successful local pip install therefore proved
nothing about the runtime the gateway and dashboard run on.

Every test here runs offline against temporary fixtures. No real pip/PM
install, no gateway, no network.
"""
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = REPO_ROOT / "scripts" / "upgrade" / "upgrade_hermes_agent.py"


def _load_module():
    """Import the upgrade script as a module (it's not a package)."""
    name = "upgrade_hermes_agent_pm"
    spec = importlib.util.spec_from_file_location(name, SCRIPT_PATH)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def ua():
    return _load_module()


def _cfg(ua, repo: Path, tmp_path: Path, **kwargs):
    defaults = dict(
        repo=repo, version_ref="upstream/main", backup_dir=tmp_path,
        dry_run=False, restart=False, push=False, rollback_manifest=None,
        yes=True, verbose=False,
    )
    defaults.update(kwargs)
    return ua.UpgradeConfig(**defaults)


# ---------------------------------------------------------------------------
# Fake process boundary
# ---------------------------------------------------------------------------


class FakeResult:
    def __init__(self, exit_code=0, stdout="", stderr=""):
        self.exit_code = exit_code
        self.stdout = stdout
        self.stderr = stderr
        self.cmd = []
        self.cwd = None


def _install_fake_pm(monkeypatch, ua, *, responses=None, default=None,
                     probe=None):
    """Replace the PM helper runner with a recording fake.

    ``responses`` maps a helper label to a FakeResult; a callable value is
    invoked with the label. Labels absent from the map get a per-label
    default derived from *probe* (the state the fake PM reports), unless
    *default* overrides it.
    """
    responses = responses or {}
    calls = []
    state = probe if probe is not None else {}

    def _default_for(label):
        if label == "pm-probe":
            return FakeResult(exit_code=0, stdout=json.dumps(state))
        if label == "pm-current":
            return FakeResult(exit_code=0, stdout=json.dumps({"current": True}))
        if label in ("pm-env-version", "pm-store-version"):
            return FakeResult(exit_code=0, stdout=json.dumps({"python": [3, 14, 7]}))
        return FakeResult(exit_code=0, stdout="{}")

    def fake_run(config, manifest, interpreter, code, *, label, timeout):
        calls.append({"label": label, "interpreter": str(interpreter),
                      "code": code})
        if label in responses:
            result = responses[label]
        elif default is not None:
            result = default
        else:
            result = _default_for(label)
        if callable(result):
            result = result(label)
        if result is None:
            result = FakeResult(exit_code=0, stdout="{}")
        ua._record_pm_command(manifest, label, [str(interpreter), "-I", "-c",
                                                code, str(config.repo)], result)
        return result

    monkeypatch.setattr(ua, "_run_pm_code", fake_run)
    return calls


def _fake_store_python(tmp_path: Path) -> Path:
    """A stand-in for PM's managed interpreter: a real, executable file."""
    store = tmp_path / "store" / "bin" / "python3"
    store.parent.mkdir(parents=True, exist_ok=True)
    store.write_text("#!/bin/sh\nexit 0\n")
    store.chmod(0o755)
    return store


def _fake_environment(tmp_path: Path) -> Path:
    """A stand-in for PM's committed dependency environment."""
    env = tmp_path / "state" / "environments" / "abc" / "venv"
    (env / "bin").mkdir(parents=True, exist_ok=True)
    python = env / "bin" / "python"
    python.write_text("#!/bin/sh\nexit 0\n")
    python.chmod(0o755)
    return env


def _probe_payload(tmp_path: Path, *, managed=True, **overrides):
    payload = {
        "managed": managed,
        "store_python": str(_fake_store_python(tmp_path)),
        "environment": str(_fake_environment(tmp_path)),
        "generation": "abc",
        "pm_runtime_generation": "generations/xyz",
        "extras": ["all"],
    }
    payload.update(overrides)
    return payload


def _make_git_checkout(tmp_path: Path) -> Path:
    """A minimal git checkout with origin/upstream remotes, like the real one."""
    upstream_bare = tmp_path / "upstream.git"
    origin_bare = tmp_path / "origin.git"
    work = tmp_path / "work"

    def git(*args):
        subprocess.run(["git", "-C", str(work), *args], capture_output=True,
                       text=True, check=True)

    subprocess.run(["git", "init", "--bare", str(upstream_bare)],
                   capture_output=True, check=True)
    subprocess.run(["git", "init", "--bare", str(origin_bare)],
                   capture_output=True, check=True)
    subprocess.run(["git", "init", "-b", "main", str(work)],
                   capture_output=True, check=True)
    git("config", "user.email", "t@t.com")
    git("config", "user.name", "T")
    git("remote", "add", "origin", str(origin_bare))
    git("remote", "add", "upstream", str(upstream_bare))
    (work / "README.md").write_text("x")
    git("add", "-A")
    git("commit", "-m", "init")
    git("push", "origin", "main")
    git("push", "upstream", "main")
    (work / ".install_method").write_text("git")
    # The real checkout ignores its PM-managed launcher dir and its venv, so
    # the upgrade's untracked stash never sweeps them away.
    (work / ".gitignore").write_text(".hermes/\nvenv/\n")
    git("add", "-A")
    git("commit", "-m", "ignore pm-managed paths")
    git("push", "origin", "main")
    git("push", "upstream", "main")
    return work


def _publish_launcher(repo: Path, interpreter: Path) -> Path:
    """A launcher shaped like PM's published one (an exec of its interpreter)."""
    launcher = repo / ".hermes" / "bin" / "hermes"
    launcher.parent.mkdir(parents=True, exist_ok=True)
    launcher.write_text(
        f"#!/bin/sh\nexec {interpreter} -I -c 'import hermes_bootstrap'\n")
    launcher.chmod(0o755)
    return launcher


# ---------------------------------------------------------------------------
# RED: the defect itself
# ---------------------------------------------------------------------------


def test_pm_tree_does_not_install_into_checkout_local_venv(ua, tmp_path, monkeypatch):
    """A PM-managed tree must never take the checkout-local pip branch.

    RED against the pre-fix script: install_editable always ran
    `pip install -e .[all]` into <repo>/venv, which is not the runtime
    Hermes executes.
    """
    repo = tmp_path / "hermes-agent"
    repo.mkdir()
    cfg = _cfg(ua, repo, tmp_path)

    called = {"legacy": False}

    def fail_legacy(*_args, **_kwargs):
        called["legacy"] = True
        raise AssertionError("legacy pip install must not run for a PM tree")

    monkeypatch.setattr(ua, "_install_editable_legacy", fail_legacy)
    _install_fake_pm(monkeypatch, ua, probe=_probe_payload(tmp_path))

    manifest = {"commands": []}
    ua.install_editable(cfg, manifest)

    assert called["legacy"] is False
    assert manifest["install_mode"] == "pm"
    assert manifest["install_status"] == "ok"


def test_legacy_tree_keeps_original_pip_branch(ua, tmp_path, monkeypatch):
    """A tree PM never touched stays on the legacy uv/pip branch."""
    repo = tmp_path / "hermes-agent"
    repo.mkdir()
    cfg = _cfg(ua, repo, tmp_path)

    called = {"legacy": False}
    monkeypatch.setattr(ua, "_install_editable_legacy",
                        lambda *_a, **_k: called.__setitem__("legacy", True))
    _install_fake_pm(monkeypatch, ua, probe={"managed": False})

    manifest = {"commands": []}
    ua.install_editable(cfg, manifest)

    assert called["legacy"] is True
    assert manifest["install_mode"] == "legacy"


# ---------------------------------------------------------------------------
# PM preparation
# ---------------------------------------------------------------------------


def test_pm_prepare_failure_is_fatal_and_never_falls_back(ua, tmp_path, monkeypatch):
    """PM preparation failure must abort, never fall back to legacy pip."""
    repo = tmp_path / "hermes-agent"
    repo.mkdir()
    cfg = _cfg(ua, repo, tmp_path)

    def fail_legacy(*_args, **_kwargs):
        raise AssertionError("must not fall back to legacy pip after a PM failure")

    monkeypatch.setattr(ua, "_install_editable_legacy", fail_legacy)
    _install_fake_pm(monkeypatch, ua, responses={
        "pm-prepare": FakeResult(exit_code=1, stderr="uv sync failed"),
    }, probe=_probe_payload(tmp_path))

    manifest = {"commands": []}
    with pytest.raises(ua.UpgradeError) as excinfo:
        ua.install_editable(cfg, manifest)

    assert excinfo.value.stage == "install"
    assert manifest["install_status"] == "failed"
    assert any(e.get("code") == "pm_prepare_failed"
               for e in manifest.get("errors", []))


def test_pm_prepare_runs_on_the_managed_interpreter(ua, tmp_path, monkeypatch):
    """Preparation must run on PM's own interpreter, not the caller's."""
    repo = tmp_path / "hermes-agent"
    repo.mkdir()
    cfg = _cfg(ua, repo, tmp_path)

    calls = _install_fake_pm(monkeypatch, ua, probe=_probe_payload(tmp_path))
    monkeypatch.setattr(ua, "_install_editable_legacy", lambda *_a, **_k: None)

    manifest = {"commands": []}
    ua.install_editable(cfg, manifest)

    prepare = [c for c in calls if c["label"] == "pm-prepare"]
    assert len(prepare) == 1
    assert prepare[0]["interpreter"] == str(_fake_store_python(tmp_path))


def test_pm_prepare_records_environment_provenance(ua, tmp_path, monkeypatch):
    """The manifest must name the environment and generation actually used."""
    repo = tmp_path / "hermes-agent"
    repo.mkdir()
    cfg = _cfg(ua, repo, tmp_path)

    _install_fake_pm(monkeypatch, ua, probe=_probe_payload(tmp_path))
    monkeypatch.setattr(ua, "_install_editable_legacy", lambda *_a, **_k: None)

    manifest = {"commands": []}
    ua.install_editable(cfg, manifest)

    assert manifest["pm_environment"] == str(_fake_environment(tmp_path))
    assert manifest["pm_generation"] == "abc"
    assert manifest["pm_runtime_generation"] == "generations/xyz"
    assert manifest["pm_store_python"] == str(_fake_store_python(tmp_path))


# ---------------------------------------------------------------------------
# PM verification
# ---------------------------------------------------------------------------


def _pm_environment(tmp_path: Path) -> Path:
    """A fake committed dependency environment with a working interpreter."""
    env = tmp_path / "state" / "environments" / "abc" / "venv"
    (env / "bin").mkdir(parents=True)
    python = env / "bin" / "python"
    python.write_text("#!/bin/sh\nexit 0\n")
    python.chmod(0o755)
    return env


def test_verify_import_uses_the_pm_environment_interpreter(ua, tmp_path, monkeypatch):
    """Verification must import under PM's committed environment."""
    repo = tmp_path / "hermes-agent"
    repo.mkdir()
    environment = _pm_environment(tmp_path)
    _publish_launcher(repo, _fake_store_python(tmp_path))
    cfg = _cfg(ua, repo, tmp_path)

    calls = _install_fake_pm(monkeypatch, ua, probe=_probe_payload(tmp_path,
        environment=str(environment)))
    monkeypatch.setattr(ua, "_install_editable_legacy", lambda *_a, **_k: None)

    manifest = {"commands": [], "install_mode": "pm"}
    ua.verify_import(cfg, manifest)

    imported = [c for c in calls if c["label"] == "pm-import"]
    assert len(imported) == 1
    assert imported[0]["interpreter"] == str(environment / "bin" / "python")
    assert manifest["pm_verified"] is True
    # The manifest must name the runtime actually verified, so a later
    # reviewer can trace which generation the upgrade proved.
    assert manifest["pm_environment"] == str(environment)
    assert manifest["pm_store_python"] == str(_fake_store_python(tmp_path))
    assert manifest["pm_generation"] == "abc"
    assert manifest["pm_runtime_generation"] == "generations/xyz"
    assert manifest["pm_extras"] == ["all"]
    assert manifest["pm_environment_python"] == str(environment / "bin" / "python")


def test_verify_fails_when_environment_does_not_match_lock(ua, tmp_path, monkeypatch):
    """A stale environment (PM says not current) must fail verification."""
    repo = tmp_path / "hermes-agent"
    repo.mkdir()
    environment = _pm_environment(tmp_path)
    cfg = _cfg(ua, repo, tmp_path)

    _install_fake_pm(monkeypatch, ua, responses={
        "pm-current": FakeResult(exit_code=0, stdout=json.dumps({"current": False})),
    }, probe=_probe_payload(tmp_path, environment=str(environment)))

    manifest = {"commands": [], "install_mode": "pm"}
    with pytest.raises(ua.UpgradeError) as excinfo:
        ua.verify_import(cfg, manifest)

    assert excinfo.value.stage == "verify"
    assert manifest["verify_status"] == "failed"
    assert any(e.get("code") == "pm_environment_stale"
               for e in manifest.get("errors", []))


def test_verify_fails_when_import_breaks_in_pm_environment(ua, tmp_path, monkeypatch):
    """An import failure inside PM's environment must fail verification."""
    repo = tmp_path / "hermes-agent"
    repo.mkdir()
    environment = _pm_environment(tmp_path)
    cfg = _cfg(ua, repo, tmp_path)

    _install_fake_pm(monkeypatch, ua, responses={
        "pm-import": FakeResult(exit_code=1, stderr="ModuleNotFoundError: httpx"),
    }, probe=_probe_payload(tmp_path, environment=str(environment)))

    manifest = {"commands": [], "install_mode": "pm"}
    with pytest.raises(ua.UpgradeError) as excinfo:
        ua.verify_import(cfg, manifest)

    assert excinfo.value.stage == "verify"
    assert any(e.get("code") == "pm_import_failed"
               for e in manifest.get("errors", []))


def test_verify_fails_when_launcher_selects_a_foreign_interpreter(ua, tmp_path, monkeypatch):
    """The launcher must select PM's managed interpreter."""
    repo = tmp_path / "hermes-agent"
    (repo / ".hermes" / "bin").mkdir(parents=True)
    (repo / ".hermes" / "bin" / "hermes").write_text(
        "#!/bin/sh\nexec /some/other/python3 -I -c 'x'\n")
    environment = _pm_environment(tmp_path)
    cfg = _cfg(ua, repo, tmp_path)

    _install_fake_pm(monkeypatch, ua, probe=_probe_payload(tmp_path,
        environment=str(environment)))

    manifest = {"commands": [], "install_mode": "pm"}
    with pytest.raises(ua.UpgradeError) as excinfo:
        ua.verify_import(cfg, manifest)

    assert excinfo.value.stage == "verify"
    assert any(e.get("code") == "pm_launcher_runtime_mismatch"
               for e in manifest.get("errors", []))


def test_verify_fails_when_launcher_names_no_interpreter(ua, tmp_path, monkeypatch):
    """A launcher without a resolvable interpreter proves nothing.

    The file existing is not evidence: verification must fail instead of
    letting a later import/current probe stand in for the runtime identity.
    """
    repo = tmp_path / "hermes-agent"
    (repo / ".hermes" / "bin").mkdir(parents=True)
    (repo / ".hermes" / "bin" / "hermes").write_text(
        "#!/bin/sh\n# no interpreter here\necho hello\n")
    environment = _pm_environment(tmp_path)
    cfg = _cfg(ua, repo, tmp_path)

    _install_fake_pm(monkeypatch, ua, probe=_probe_payload(tmp_path,
        environment=str(environment)))

    manifest = {"commands": [], "install_mode": "pm"}
    with pytest.raises(ua.UpgradeError) as excinfo:
        ua.verify_import(cfg, manifest)

    assert excinfo.value.stage == "verify"
    assert manifest["verify_status"] == "failed"
    assert manifest.get("pm_verified") is not True
    assert any(e.get("code") == "pm_launcher_unresolved"
               for e in manifest.get("errors", []))


def test_launcher_python_reads_a_shell_quoted_interpreter(ua, tmp_path):
    """The published launcher may quote the interpreter path."""
    launcher = tmp_path / "hermes"
    launcher.write_text("#!/bin/sh\nexec '/opt/tools/python 3.14/bin/python3' -I -c 'x'\n")
    assert ua._launcher_python(launcher) == "/opt/tools/python 3.14/bin/python3"


def test_verify_fails_when_version_helper_reports_nothing(ua, tmp_path, monkeypatch):
    """An empty version report is not a matching ABI."""
    repo = tmp_path / "hermes-agent"
    repo.mkdir()
    environment = _pm_environment(tmp_path)
    _publish_launcher(repo, _fake_store_python(tmp_path))
    cfg = _cfg(ua, repo, tmp_path)

    _install_fake_pm(monkeypatch, ua, responses={
        "pm-env-version": FakeResult(exit_code=0, stdout="{}"),
    }, probe=_probe_payload(tmp_path, environment=str(environment)))

    manifest = {"commands": [], "install_mode": "pm"}
    with pytest.raises(ua.UpgradeError) as excinfo:
        ua.verify_import(cfg, manifest)

    assert excinfo.value.stage == "verify"
    assert manifest["verify_status"] == "failed"
    assert any(e.get("code") == "pm_python_version_invalid"
               for e in manifest.get("errors", []))


def test_verify_fails_when_version_helper_crashes(ua, tmp_path, monkeypatch):
    """A failed helper must not be masked by a later successful probe."""
    repo = tmp_path / "hermes-agent"
    repo.mkdir()
    environment = _pm_environment(tmp_path)
    _publish_launcher(repo, _fake_store_python(tmp_path))
    cfg = _cfg(ua, repo, tmp_path)

    _install_fake_pm(monkeypatch, ua, responses={
        "pm-store-version": FakeResult(exit_code=1, stderr="boom"),
    }, probe=_probe_payload(tmp_path, environment=str(environment)))

    manifest = {"commands": [], "install_mode": "pm"}
    with pytest.raises(ua.UpgradeError) as excinfo:
        ua.verify_import(cfg, manifest)

    assert excinfo.value.stage == "verify"
    assert manifest["verify_status"] == "failed"
    assert any(e.get("code") == "pm_python_version_failed"
               for e in manifest.get("errors", []))


def test_verify_fails_when_version_helper_returns_malformed_json(ua, tmp_path, monkeypatch):
    """Malformed helper output must fail the ABI check, not be ignored."""
    repo = tmp_path / "hermes-agent"
    repo.mkdir()
    environment = _pm_environment(tmp_path)
    _publish_launcher(repo, _fake_store_python(tmp_path))
    cfg = _cfg(ua, repo, tmp_path)

    _install_fake_pm(monkeypatch, ua, responses={
        "pm-env-version": FakeResult(exit_code=0, stdout="{not json"),
    }, probe=_probe_payload(tmp_path, environment=str(environment)))

    manifest = {"commands": [], "install_mode": "pm"}
    with pytest.raises(ua.UpgradeError) as excinfo:
        ua.verify_import(cfg, manifest)

    assert excinfo.value.stage == "verify"
    assert any(e.get("code") == "pm_python_version_invalid"
               for e in manifest.get("errors", []))


def test_verify_rejects_a_non_integer_version(ua, tmp_path, monkeypatch):
    """A version of the wrong type is not a comparable ABI."""
    repo = tmp_path / "hermes-agent"
    repo.mkdir()
    environment = _pm_environment(tmp_path)
    _publish_launcher(repo, _fake_store_python(tmp_path))
    cfg = _cfg(ua, repo, tmp_path)

    _install_fake_pm(monkeypatch, ua, responses={
        "pm-env-version": FakeResult(exit_code=0, stdout=json.dumps({"python": ["3", 14]})),
    }, probe=_probe_payload(tmp_path, environment=str(environment)))

    manifest = {"commands": [], "install_mode": "pm"}
    with pytest.raises(ua.UpgradeError) as excinfo:
        ua.verify_import(cfg, manifest)

    assert excinfo.value.stage == "verify"
    assert any(e.get("code") == "pm_python_version_invalid"
               for e in manifest.get("errors", []))


def test_pm_prepare_never_enables_plugin_eviction(ua):
    """Preparation must not let PM disable a profile's plugins.

    evict_incompatible_plugins=True would let the official mechanism rewrite
    the profile's plugin configuration — outside this script's boundary.
    """
    assert "evict_incompatible_plugins=True" not in ua.PM_PREPARE_CODE
    assert "evict_incompatible_plugins=False" in ua.PM_PREPARE_CODE


def test_verify_rejects_python311_venv_as_pm_success(ua, tmp_path, monkeypatch):
    """A 3.11 checkout venv is not evidence of a PM 3.14 runtime.

    The legacy in-tree venv holds Python 3.11; the PM runtime is 3.14. A
    verification that accepted the checkout venv would report success for a
    runtime Hermes never executes.
    """
    repo = tmp_path / "hermes-agent"
    legacy = repo / "venv" / "bin"
    legacy.mkdir(parents=True)
    (legacy / "python").write_text("#!/bin/sh\nexit 0\n")

    environment = _pm_environment(tmp_path)
    _publish_launcher(repo, _fake_store_python(tmp_path))
    cfg = _cfg(ua, repo, tmp_path)

    calls = _install_fake_pm(monkeypatch, ua, probe=_probe_payload(tmp_path,
        environment=str(environment)))

    manifest = {"commands": [], "install_mode": "pm"}
    ua.verify_import(cfg, manifest)

    # The legacy 3.11 interpreter must never be the one that imports.
    used = [c["interpreter"] for c in calls if c["label"] == "pm-import"]
    assert used == [str(environment / "bin" / "python")]
    assert str(legacy / "python") not in used


def test_verify_fails_when_environment_abi_differs_from_store(ua, tmp_path, monkeypatch):
    """The environment's interpreter must match PM's managed interpreter."""
    repo = tmp_path / "hermes-agent"
    repo.mkdir()
    environment = _pm_environment(tmp_path)
    cfg = _cfg(ua, repo, tmp_path)

    _install_fake_pm(monkeypatch, ua, responses={
        "pm-env-version": FakeResult(exit_code=0, stdout=json.dumps({"python": [3, 11, 15]})),
        "pm-store-version": FakeResult(exit_code=0, stdout=json.dumps({"python": [3, 14, 7]})),
    }, probe=_probe_payload(tmp_path, environment=str(environment)))

    manifest = {"commands": [], "install_mode": "pm"}
    with pytest.raises(ua.UpgradeError) as excinfo:
        ua.verify_import(cfg, manifest)

    assert excinfo.value.stage == "verify"
    assert any(e.get("code") == "pm_environment_abi_mismatch"
               for e in manifest.get("errors", []))


# ---------------------------------------------------------------------------
# Dry-run and mutation boundaries
# ---------------------------------------------------------------------------


def test_dry_run_performs_no_pm_preparation(ua, tmp_path, monkeypatch):
    """Dry-run must not prepare PM, install, or touch caches."""
    repo = _make_git_checkout(tmp_path)
    cfg = _cfg(ua, repo, tmp_path, dry_run=True)

    calls = _install_fake_pm(monkeypatch, ua)
    monkeypatch.setattr(ua, "_install_editable_legacy",
                        lambda *_a, **_k: pytest.fail("dry-run must not install"))

    manifest = {"commands": []}
    assert ua.upgrade(cfg) == 0
    assert calls == []


def test_bytecode_clear_never_touches_virtualenvs_or_node_trees(ua, tmp_path):
    """The cache sweep must skip venv/.venv/node_modules/.git."""
    repo = tmp_path / "hermes-agent"
    for rel in ("venv/lib/pkg/__pycache__", ".venv/lib/pkg/__pycache__",
                "node_modules/x/__pycache__", "hermes_cli/__pycache__"):
        d = repo / rel
        d.mkdir(parents=True)
        (d / "mod.cpython-311.pyc").write_text("x")
    (repo / ".git" / "__pycache__").mkdir(parents=True)
    (repo / ".git" / "__pycache__" / "x.pyc").write_text("x")

    removed = ua._clear_bytecode_cache(repo)

    assert removed == 1
    assert not (repo / "hermes_cli" / "__pycache__").exists()
    assert (repo / "venv" / "lib" / "pkg" / "__pycache__").exists()
    assert (repo / ".venv" / "lib" / "pkg" / "__pycache__").exists()
    assert (repo / "node_modules" / "x" / "__pycache__").exists()
    assert (repo / ".git" / "__pycache__").exists()


def test_upgrade_orchestration_uses_the_pm_path(ua, tmp_path, monkeypatch):
    """The orchestration itself must take the PM path, not only a helper.

    A helper-level test proves nothing if upgrade() still calls the legacy
    install; this drives upgrade() end to end with the external boundary
    faked.
    """
    work = _make_git_checkout(tmp_path)
    environment = _pm_environment(tmp_path)
    _publish_launcher(work, _fake_store_python(tmp_path))
    cfg = _cfg(ua, work, tmp_path)

    calls = _install_fake_pm(monkeypatch, ua, probe=_probe_payload(tmp_path,
        environment=str(environment)))
    monkeypatch.setattr(ua, "_install_editable_legacy",
                        lambda *_a, **_k: pytest.fail("must not use legacy install"))
    monkeypatch.setattr(ua, "verify_cli", lambda *_a, **_k: "v0.21.5+test")
    monkeypatch.setattr(ua, "verify_gateway_pre", lambda *_a, **_k: "healthy")

    assert ua.upgrade(cfg) == 0

    labels = [c["label"] for c in calls]
    assert "pm-prepare" in labels
    assert "pm-import" in labels

    manifests = list(tmp_path.glob("hermes-upgrade-*.json"))
    assert len(manifests) == 1
    manifest = json.loads(manifests[0].read_text(encoding="utf-8"))
    assert manifest["outcome"] == "succeeded"
    assert manifest["install_mode"] == "pm"
    assert manifest["install_status"] == "ok"
    assert manifest["verify_status"] == "ok"
    assert manifest["pm_environment"] == str(environment)
    assert manifest["pm_verified"] is True


def test_upgrade_aborts_when_pm_preparation_fails(ua, tmp_path, monkeypatch):
    """A PM failure must abort the upgrade and be recorded as failed."""
    work = _make_git_checkout(tmp_path)
    cfg = _cfg(ua, work, tmp_path)

    _install_fake_pm(monkeypatch, ua, responses={
        "pm-prepare": FakeResult(exit_code=1, stderr="uv sync failed"),
    }, probe=_probe_payload(tmp_path))
    monkeypatch.setattr(ua, "_install_editable_legacy",
                        lambda *_a, **_k: pytest.fail("must not use legacy install"))
    monkeypatch.setattr(ua, "verify_cli", lambda *_a, **_k: "v0.21.5+test")

    assert ua.upgrade(cfg) != 0

    manifests = list(tmp_path.glob("hermes-upgrade-*.json"))
    assert len(manifests) == 1
    manifest = json.loads(manifests[0].read_text(encoding="utf-8"))
    assert manifest["outcome"] != "succeeded"
    assert manifest["install_status"] == "failed"
    assert any(e.get("code") == "pm_prepare_failed"
               for e in manifest.get("errors", []))


# -----------------------------------------------------------------------------
# Probe-state contract: undetermined PM state must never authorise legacy
# -----------------------------------------------------------------------------


def _run_embedded_probe(ua, repo: Path, modules: dict, monkeypatch,
                        capsys) -> dict:
    """Run the real embedded PM probe against in-memory fake modules only.

    No real PM, no real interpreter, no filesystem state outside *repo*.
    """
    def fake_import(name):
        if name in modules:
            return modules[name]
        raise ModuleNotFoundError(f"fixture module absent: {name}", name=name)

    monkeypatch.setattr(importlib, "import_module", fake_import)
    for name, module in modules.items():
        monkeypatch.setitem(sys.modules, name, module)
    monkeypatch.setattr(sys, "argv", ["fixture", str(repo)])
    monkeypatch.setattr(sys, "path", list(sys.path))
    exec(compile(ua.PM_PROBE_CODE, "<fixture-only-pm-probe>", "exec"), {})
    return json.loads(capsys.readouterr().out)


def _fake_pm_modules(tmp_path: Path, *, state_error=None):
    """In-memory stand-ins for hermes_cli._launchers and pm.environments."""
    import types

    modules = {name: types.ModuleType(name) for name in
               ("hermes_cli", "hermes_cli._launchers", "pm", "pm.environments")}
    setattr(modules["hermes_cli._launchers"], "resolve_store_python",
            lambda root: Path("/fixture/pm/python"))
    setattr(modules["pm.environments"], "runtime_facts_path",
            state_error if state_error else (lambda root: tmp_path / "facts.json"))
    setattr(modules["pm.environments"], "install_state_dir", lambda root: tmp_path)
    setattr(modules["pm.environments"], "committed_venv", lambda root: tmp_path / "env")
    return modules


def test_probe_error_must_not_authorize_legacy_install(ua, tmp_path, monkeypatch,
                                                         capsys):
    """A probe that failed must not be read as "no PM" (reviewer MAJOR-1).

    The PM interpreter resolves, but its state API cannot be read. That is
    an undeterminable state, not a confirmed legacy tree: no install branch
    may run.
    """
    repo = tmp_path / "checkout"
    repo.mkdir()

    def inaccessible(root):
        raise PermissionError("fixture: PM dependency state is inaccessible")

    modules = _fake_pm_modules(tmp_path, state_error=inaccessible)
    probe = _run_embedded_probe(ua, repo, modules, monkeypatch, capsys)

    assert probe["probe_state"] == "error"
    assert probe["managed"] is False
    assert probe["probe_error"].startswith("PermissionError:")
    assert probe["store_python"] == "/fixture/pm/python"

    cfg = _cfg(ua, repo, tmp_path)
    legacy_calls = []
    _install_fake_pm(monkeypatch, ua, probe=probe)
    monkeypatch.setattr(ua, "_install_editable_legacy",
                        lambda *args: legacy_calls.append(True))

    manifest = {"commands": []}
    with pytest.raises(ua.UpgradeError) as excinfo:
        ua.install_editable(cfg, manifest)

    assert not legacy_calls
    assert excinfo.value.stage == "inspect"
    assert manifest["install_status"] == "failed"
    assert any(e.get("code") == "pm_probe_undetermined"
               for e in manifest.get("errors", []))


def test_probe_reports_a_confirmed_legacy_tree_when_pm_is_absent(ua, tmp_path,
                                                                 monkeypatch,
                                                                 capsys):
    """A tree without PM's modules at all is a confirmed legacy tree."""
    import types

    repo = tmp_path / "checkout"
    repo.mkdir()

    modules = {"hermes_cli": types.ModuleType("hermes_cli")}
    probe = _run_embedded_probe(ua, repo, modules, monkeypatch, capsys)

    assert probe["probe_state"] == "absent"
    assert "probe_error" not in probe

    cfg = _cfg(ua, repo, tmp_path)
    legacy_calls = []
    _install_fake_pm(monkeypatch, ua, probe=probe)
    monkeypatch.setattr(ua, "_install_editable_legacy",
                        lambda *args: legacy_calls.append(True))

    manifest = {"commands": []}
    ua.install_editable(cfg, manifest)

    assert legacy_calls == [True]
    assert manifest["install_mode"] == "legacy"


def test_probe_missing_pm_api_is_undetermined_not_legacy(ua, tmp_path,
                                                         monkeypatch, capsys):
    """A pm.environments without the state API is broken, not legacy."""
    import types

    repo = tmp_path / "checkout"
    repo.mkdir()

    modules = {"pm": types.ModuleType("pm"),
               "pm.environments": types.ModuleType("pm.environments")}
    probe = _run_embedded_probe(ua, repo, modules, monkeypatch, capsys)

    assert probe["probe_state"] == "error"
    assert "runtime_facts_path" in probe["probe_error"]


def test_probe_install_mode_classifies_the_three_outcomes(ua):
    """The branch selector must expose exactly three outcomes."""
    assert ua._probe_install_mode({"probe_state": "absent"}) == "legacy"
    assert ua._probe_install_mode({"probe_state": "ok", "managed": True}) == "pm"
    assert ua._probe_install_mode({"probe_state": "ok", "managed": False}) == "legacy"
    assert ua._probe_install_mode({"probe_state": "error",
                                   "probe_error": "PermissionError: x"}) == "error"
    assert ua._probe_install_mode({"probe_error": "PermissionError: x"}) == "error"


def test_upgrade_aborts_when_pm_state_cannot_be_determined(ua, tmp_path,
                                                            monkeypatch):
    """The orchestration must stop, install nothing and report failure."""
    work = _make_git_checkout(tmp_path)
    cfg = _cfg(ua, work, tmp_path, restart=True, push=True)

    _install_fake_pm(monkeypatch, ua, probe={
        "managed": False, "probe_state": "error",
        "probe_error": "PermissionError: fixture state inaccessible",
        "store_python": None,
    })
    monkeypatch.setattr(ua, "_install_editable_legacy",
                        lambda *_a, **_k: pytest.fail("must not install legacy"))
    monkeypatch.setattr(ua, "verify_cli",
                        lambda *_a, **_k: pytest.fail("must not verify"))
    for name in ("schedule_detached_restart", "push_origin_if_enabled",
                 "finalize_upgrade_success"):
        monkeypatch.setattr(ua, name,
                            lambda *_a, **_k: pytest.fail("must stop before side effects"))

    assert ua.upgrade(cfg) != 0

    manifests = list(tmp_path.glob("hermes-upgrade-*.json"))
    assert len(manifests) == 1
    manifest = json.loads(manifests[0].read_text(encoding="utf-8"))
    assert manifest["outcome"] != "succeeded"
    assert manifest["install_status"] == "failed"
    assert any(e.get("code") == "pm_probe_undetermined"
               for e in manifest.get("errors", []))
    # No restart and no push may have happened either.
    assert manifest["restart_status"] != "ok"
    assert manifest["push_status"] != "ok"


# -----------------------------------------------------------------------------
# Helper-process contract (offline, no real PM install)
# -----------------------------------------------------------------------------


def test_pm_helper_runs_isolated_from_foreign_environment(ua, tmp_path, monkeypatch):
    """The helper must not inherit PYTHONHOME/PYTHONPATH/VIRTUAL_ENV."""
    repo = tmp_path / "hermes-agent"
    repo.mkdir()
    cfg = _cfg(ua, repo, tmp_path)
    manifest = {"commands": []}

    captured = {}

    def fake_run_cmd(cmd, *, cwd=None, check=False, capture=True, env=None,
                     manifest=None, verbose=False, timeout=None):
        captured["env"] = dict(env or {})
        captured["cmd"] = cmd
        return FakeResult(exit_code=0, stdout="{}")

    monkeypatch.setenv("PYTHONPATH", "/foreign/path")
    monkeypatch.setenv("PYTHONHOME", "/foreign/home")
    monkeypatch.setenv("VIRTUAL_ENV", "/foreign/venv")
    monkeypatch.setattr(ua, "run_cmd", fake_run_cmd)

    ua._run_pm_code(cfg, manifest, Path(sys.executable), "pass",
                    label="pm-probe", timeout=10)

    assert "PYTHONPATH" not in captured["env"]
    assert "PYTHONHOME" not in captured["env"]
    assert "VIRTUAL_ENV" not in captured["env"]
    assert captured["cmd"][:2] == [str(Path(sys.executable)), "-I"]


def test_pm_helper_sources_are_syntactically_valid(ua):
    """Every embedded PM helper must be valid Python."""
    for name in ("PM_PROBE_CODE", "PM_PREPARE_CODE", "PM_CURRENT_CODE",
                 "PM_IMPORT_CODE", "PM_VERSION_CODE"):
        code = getattr(ua, name)
        compile(code, f"<{name}>", "exec")


def test_pm_helper_uses_only_the_documented_pm_api(ua):
    """The helpers must reach PM through its own API, not private paths."""
    forbidden = ("pm.install.sync_venv", "pip install", "uv pip install",
                 "sys.path.insert(0, '/")
    for name in ("PM_PROBE_CODE", "PM_PREPARE_CODE", "PM_CURRENT_CODE",
                 "PM_IMPORT_CODE", "PM_VERSION_CODE"):
        code = getattr(ua, name)
        for needle in forbidden:
            assert needle not in code, f"{name} must not contain {needle!r}"
    assert "from pm.client import" in ua.PM_PREPARE_CODE
    assert "sync_venv" in ua.PM_PREPARE_CODE
