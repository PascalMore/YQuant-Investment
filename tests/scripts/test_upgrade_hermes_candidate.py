"""Offline public CLI/orchestrator tests; only temporary Git and fake homes.

PM/install, ordinary Hermes import/CLI and services are explicit mock boundaries.
The candidate parser, graph validation, backup, ff and plugin publication are real.
"""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import zipfile
from types import SimpleNamespace

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts/upgrade/upgrade_hermes_agent.py"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def candidate(tmp_path, monkeypatch):
    home = tmp_path / "home"
    home.mkdir()
    temporary = tmp_path / "tmp"
    temporary.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("HERMES_HOME", str(home))
    monkeypatch.setenv("TMPDIR", str(temporary))
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_OPTIONAL_LOCKS", "0")
    monkeypatch.setenv("GIT_NO_LAZY_FETCH", "1")
    monkeypatch.setattr(socket.socket, "connect", lambda *a: pytest.fail("network forbidden"))
    source = tmp_path / "source"
    source.mkdir()

    def git(repo, *args):
        result = subprocess.run(["git", "-C", str(repo), *args], check=True,
                                capture_output=True, text=True)
        return result.stdout.strip()

    git(source, "init", "-b", "main", "--template=")
    git(source, "config", "user.email", "fixture@example.invalid")
    git(source, "config", "user.name", "Fixture")
    (source / "base").write_text("base")
    git(source, "add", ".")
    git(source, "commit", "-m", "base")
    base = git(source, "rev-parse", "HEAD")
    git(source, "checkout", "-b", "official")
    (source / "official").write_text("official")
    git(source, "add", ".")
    git(source, "commit", "-m", "official")
    upstream = git(source, "rev-parse", "HEAD")
    git(source, "checkout", "main")
    (source / "local").write_text("local")
    git(source, "add", ".")
    git(source, "commit", "-m", "local")
    local = git(source, "rev-parse", "HEAD")
    target = tmp_path / "target"
    git(source, "clone", "--no-hardlinks", str(source), str(target))
    git(source, "merge", "--no-ff", "official", "-m", "fixed merge")
    merged = git(source, "rev-parse", "HEAD")
    bundle = tmp_path / "core.bundle"
    git(source, "bundle", "create", str(bundle), "main")
    dist = tmp_path / "dist"
    (dist / "cards").mkdir(parents=True)
    (dist / "__init__.py").write_text("# fixture plugin\n")
    (dist / "cards" / "plain.py").write_text("# fixture card\n")
    manifest = tmp_path / "candidate.json"
    data = dict(schema_version=1, local_core=local, official_core=upstream,
                merge_base=base, candidate_core_head=merged,
                bundle=dict(path=str(bundle), sha256=digest(bundle), candidate_head=merged),
                plugin_files=[dict(path="feishu/" + str(path.relative_to(dist)), sha256=digest(path))
                              for path in sorted(dist.rglob("*")) if path.is_file()])
    manifest.write_text(json.dumps(data))
    name = "upgrade_candidate_test"
    spec = importlib.util.spec_from_file_location(name, SCRIPT)
    assert spec is not None and spec.loader is not None
    api = importlib.util.module_from_spec(spec)
    sys.modules[name] = api
    spec.loader.exec_module(api)
    calls = []

    def boundary(label, result=None):
        def run(config, record):
            assert git(target, "rev-parse", "HEAD") == merged
            deployed = home / "plugins" / "feishu"
            assert {str(path.relative_to(deployed)): path.read_bytes()
                    for path in deployed.rglob("*") if path.is_file()} == {
                        str(path.relative_to(dist)): path.read_bytes()
                        for path in dist.rglob("*") if path.is_file()}
            assert os.environ["HERMES_HOME"] == str(home)
            calls.append(label)
            record["install_status" if label == "install" else "verify_status"] = "ok"
            return result
        return run

    monkeypatch.setattr(api, "install_editable", boundary("install"))
    monkeypatch.setattr(api, "verify_cli", boundary("cli", "fixture-version"))
    monkeypatch.setattr(api, "verify_import", boundary("import"))
    monkeypatch.setattr(api, "verify_gateway_pre", boundary("gateway", "fixture"))
    monkeypatch.setattr(api, "_launcher_python", lambda launcher: sys.executable)

    def plugin_probe(config, record, interpreter, code, *, label, timeout):
        assert label == "candidate-feishu"
        boundary("plugin")(config, record)
        return SimpleNamespace(exit_code=0, stderr="", stdout=json.dumps(
            {"plugin": "feishu", "registered": True, "dependencies": True}))

    monkeypatch.setattr(api, "_run_pm_code", plugin_probe)
    for name in ("fetch_remotes", "push_origin_if_enabled", "schedule_detached_restart"):
        monkeypatch.setattr(api, name, lambda *a: pytest.fail("remote/service forbidden"))
    # No accidental ordinary Hermes import, command, pip or PM process.
    monkeypatch.setattr(api, "run_cmd", lambda *a, **kw: pytest.fail("unmocked runtime boundary"))
    return SimpleNamespace(api=api, git=git, home=home, repo=target, source=source,
                           dist=dist, manifest=manifest, data=data, bundle=bundle,
                           head=merged, local=local, calls=calls, root=tmp_path)


def argv(c, *extra):
    return ["--repo", str(c.repo), "--version", c.head,
            "--candidate-manifest", str(c.manifest),
            "--candidate-manifest-sha256", digest(c.manifest),
            "--candidate-bundle", str(c.bundle), "--candidate-plugin-dist", str(c.dist),
            "--candidate-plugin-home", str(c.home), "--backup-dir", str(c.root / "backups"),
            "--no-restart", "--no-push", "--yes", *extra]


def record(c):
    paths = list((c.root / "backups").glob("*.json"))
    assert len(paths) == 1
    return json.loads(paths[0].read_text())


def test_public_orchestration_ff_and_order(candidate):
    c = candidate
    old_env = os.environ.copy()
    assert c.api.main(argv(c)) == 0
    assert c.git(c.repo, "rev-parse", "HEAD") == c.head
    assert c.git(c.repo, "show", "-s", "--format=%P", "HEAD").split() == [
        c.local, c.data["official_core"]]
    assert c.calls == ["install", "cli", "import", "plugin", "gateway"]
    assert os.environ == old_env
    result = record(c)
    assert result["outcome"] == "succeeded"
    assert result["restart_status"] == result["push_status"] == "skipped"
    assert Path(result["backup_zip"]).is_file()
    assert result["plugin_backup"] == "absent"
    assert not any("fetch" in item["cmd"] for item in result["commands"])
    assert all("exit_code" in item for item in result["commands"])


def snapshot(root):
    return {str(path.relative_to(root)): (path.stat().st_mtime_ns, path.read_bytes())
            for path in root.rglob("*") if path.is_file()}


def test_real_cli_dry_run_zero_write(candidate):
    c = candidate
    before = snapshot(c.root)
    result = subprocess.run([sys.executable, "-B", str(SCRIPT), *argv(c, "--dry-run")],
                            cwd=c.root, env=os.environ.copy(), capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert "NOT_EXECUTED" in result.stdout
    assert "not a full bundle/ancestry validation" in result.stdout
    assert snapshot(c.root) == before
    assert c.calls == []


@pytest.mark.parametrize("case", [
    "binding", "missing_manifest", "missing_bundle", "bad_bundle", "bad_pack",
    "wrong_M", "wrong_L", "wrong_U", "wrong_base", "nonff", "dirty", "ignored",
    "missing_plugin", "extra_plugin", "sha_plugin", "link_file", "link_dir",
    "link_root", "escape", "absolute", "duplicate", "git_source", "catalog_source",
    "unknown_source", "metadata_root", "filter", "bad_json",
])
def test_reject_before_deployment(candidate, case):
    c = candidate
    arguments = argv(c)
    if case == "binding":
        c.manifest.write_text(c.manifest.read_text() + " ")
    elif case == "missing_manifest":
        c.manifest.unlink()
    elif case == "missing_bundle":
        c.bundle.unlink()
    elif case == "bad_bundle":
        c.bundle.write_bytes(b"corrupt")
    elif case == "bad_pack":
        content = c.bundle.read_bytes()
        c.bundle.write_bytes(content[:-15])
        c.data["bundle"]["sha256"] = digest(c.bundle)
    elif case == "wrong_M":
        c.data["candidate_core_head"] = "a" * 40
    elif case == "wrong_L":
        c.data["local_core"] = c.data["merge_base"]
    elif case in ("wrong_U", "wrong_base"):
        c.data["official_core" if case == "wrong_U" else "merge_base"] = c.local
    elif case == "nonff":
        c.git(c.repo, "config", "user.name", "Fixture")
        c.git(c.repo, "config", "user.email", "fixture@example.invalid")
        (c.repo / "diverged").write_text("different")
        c.git(c.repo, "add", ".")
        c.git(c.repo, "commit", "-m", "diverged")
    elif case in ("dirty", "ignored"):
        (c.repo / "dirty").write_text("untracked")
        if case == "ignored":
            (c.repo / ".git/info/exclude").write_text("dirty\n")
    elif case == "missing_plugin":
        (c.dist / "__init__.py").unlink()
    elif case == "extra_plugin":
        (c.dist / "extra.py").write_text("extra")
    elif case == "sha_plugin":
        (c.dist / "__init__.py").write_text("tampered")
    elif case == "link_file":
        (c.dist / "__init__.py").unlink()
        (c.dist / "__init__.py").symlink_to(c.dist / "cards/plain.py")
    elif case == "link_dir":
        (c.dist / "extra-link").symlink_to(c.dist / "cards", target_is_directory=True)
    elif case == "link_root":
        moved = c.root / "moved-dist"
        c.dist.rename(moved)
        c.dist.symlink_to(moved, target_is_directory=True)
    elif case in ("escape", "absolute"):
        c.data["plugin_files"][0]["path"] = "feishu/../escape" if case == "escape" else "/escape"
    elif case == "duplicate":
        c.data["plugin_files"].append(c.data["plugin_files"][0])
    elif case in ("git_source", "catalog_source", "unknown_source", "metadata_root"):
        target = c.home / "plugins/feishu"
        target.mkdir(parents=True)
        name = {"git_source": ".git", "catalog_source": ".install-metadata.json",
                "unknown_source": "unknown", "metadata_root": "../.install-metadata.json"}[case]
        (target / name).write_text("preserve me")
    elif case == "filter":
        c.git(c.repo, "config", "filter.evil.smudge", "false")
    elif case == "bad_json":
        c.manifest.write_text("{")
    if case in ("bad_pack", "wrong_M", "wrong_L", "wrong_U", "wrong_base", "escape", "absolute", "duplicate"):
        c.manifest.write_text(json.dumps(c.data))
    if case not in ("binding", "missing_manifest"):
        arguments = argv(c)
    before_repo = snapshot(c.repo)
    before_home = snapshot(c.home)
    assert c.api.main(arguments) != 0
    assert snapshot(c.repo) == before_repo
    assert snapshot(c.home) == before_home
    assert c.calls == []
    result = record(c)
    assert result["outcome"] == "failed" and result["errors"]
    assert result["backup_zip"] is None


def test_install_failure_keeps_native_code_and_pair(candidate, monkeypatch):
    c = candidate

    def failed(config, manifest):
        assert (c.home / "plugins/feishu/__init__.py").is_file()
        manifest["install_status"] = "failed"
        raise c.api.UpgradeError("install", "fixture native failure", exit_code=17)

    monkeypatch.setattr(c.api, "install_editable", failed)
    assert c.api.main(argv(c)) == 17
    result = record(c)
    assert result["outcome"] == "failed" and result["install_status"] == "failed"
    assert result["post_head"] == c.head and result["plugin_status"] == "verified"
    assert c.calls == []
    assert c.api.main(["--rollback", str(next((c.root / "backups").glob("*.json"))), "--yes"]) == 1


@pytest.mark.parametrize("existing", ["empty", "controlled"])
def test_supported_plugin_targets(candidate, existing):
    c = candidate
    target = c.home / "plugins/feishu"
    target.mkdir(parents=True)
    if existing == "controlled":
        shutil.copytree(c.dist, target, dirs_exist_ok=True)
    assert c.api.main(argv(c)) == 0
    result = record(c)
    if existing == "controlled":
        assert Path(result["plugin_backup"]).is_dir()
    else:
        assert result["plugin_backup"] == "empty"


@pytest.mark.parametrize("flag", ["--candidate-bundle", "--candidate-manifest-sha256", "--no-restart", "--no-push"])
def test_partial_or_unsafe_cli_rejected(candidate, flag):
    c = candidate
    arguments = argv(c)
    index = arguments.index(flag)
    del arguments[index:index + (1 if flag.startswith("--no-") else 2)]
    assert c.api.main(arguments) == 2
    assert not (c.root / "backups").exists()


def test_failed_dry_run_also_zero_write(candidate):
    c = candidate
    (c.dist / "extra").write_text("unexpected")
    before = snapshot(c.root)
    assert c.api.main(argv(c, "--dry-run")) != 0
    assert snapshot(c.root) == before


@pytest.mark.parametrize("case", ["symlink", "overlap"])
def test_unsafe_backup_never_writes_failure_record(candidate, case):
    c = candidate
    arguments = argv(c)
    backup = c.root / "backups"
    if case == "symlink":
        backup.symlink_to(c.home, target_is_directory=True)
    else:
        arguments[arguments.index("--backup-dir") + 1] = str(c.repo / "backups")
    before = snapshot(c.repo), snapshot(c.home)
    assert c.api.main(arguments) != 0
    assert (snapshot(c.repo), snapshot(c.home)) == before
    assert c.calls == []


def test_bundle_with_non_ff_candidate_rejected(candidate):
    c = candidate
    c.head = c.data["official_core"]
    c.data["candidate_core_head"] = c.head
    c.bundle.unlink()
    c.git(c.source, "bundle", "create", str(c.bundle), "refs/heads/official", "refs/heads/main")
    c.data["bundle"].update(candidate_head=c.head, sha256=digest(c.bundle))
    c.manifest.write_text(json.dumps(c.data))
    assert c.api.main(argv(c)) != 0
    assert c.git(c.repo, "rev-parse", "HEAD") == c.local
    assert c.calls == []
    result = record(c)
    assert result["backup_zip"] is None
    assert any(item["exit_code"] != 0 for item in result["commands"])


def test_git_hooks_never_executed(candidate):
    c = candidate
    hook = c.repo / ".git/hooks/post-merge"
    hook.parent.mkdir(exist_ok=True)
    marker = c.root / "unexpected-hook"
    hook.write_text(f"#!/bin/sh\ntouch {marker}\n")
    hook.chmod(0o755)
    assert c.api.main(argv(c)) == 0
    assert not marker.exists()


@pytest.mark.parametrize("value", ["true", "false"])
@pytest.mark.parametrize("missing_blob", [False, True])
def test_promisor_with_bundle_complete_graph(candidate, value, missing_blob):
    """Migrate marker-only rejection to actual offline object availability."""
    c = candidate
    c.git(c.repo, "config", "remote.origin.promisor", value)
    c.git(c.repo, "config", "extensions.partialClone", "origin")
    config_before = (c.repo / ".git/config").read_bytes()
    if missing_blob:
        blob = c.git(c.repo, "rev-parse", "HEAD:local")
        (c.repo / ".git/objects" / blob[:2] / blob[2:]).unlink()
    assert c.api.main(argv(c)) == 0
    assert (c.repo / ".git/config").read_bytes() == config_before
    assert c.git(c.repo, "rev-parse", "HEAD") == c.head
    assert c.calls == ["install", "cli", "import", "plugin", "gateway"]
    assert not any("fetch" in row["cmd"] for row in record(c)["commands"])


@pytest.mark.parametrize("missing_from_bundle", [False, True])
def test_missing_objects_without_lazy_fetch(candidate, monkeypatch, missing_from_bundle):
    c = candidate
    blob = c.git(c.repo, "rev-parse", "HEAD:local")
    (c.repo / ".git/objects" / blob[:2] / blob[2:]).unlink()
    c.git(c.repo, "config", "remote.origin.promisor", "true")
    marker = c.root / "forbidden-upload-pack"
    c.git(c.repo, "config", "remote.origin.uploadpack", f"touch {marker}; false")
    if missing_from_bundle:
        # A syntactically valid self-contained bundle header with a real pack
        # deliberately lacking a required L blob must fail isolated fsck.
        objects = c.git(c.source, "rev-list", "--objects", c.head).splitlines()
        object_ids = [row.split()[0] for row in objects if row.split()[0] != blob]
        pack = subprocess.run(["git", "-C", str(c.source), "pack-objects", "--stdout"],
                              input=("\n".join(object_ids) + "\n").encode(),
                              capture_output=True, check=True).stdout
        header = c.bundle.read_bytes().split(b"\n\n", 1)[0] + b"\n\n"
        c.bundle.write_bytes(header + pack)
    else:
        # A prerequisite bundle is not self-contained even if the target's
        # promisor remote could supply that prerequisite.
        c.bundle.unlink()
        c.git(c.source, "bundle", "create", str(c.bundle), "main", "^" + c.local)
    c.data["bundle"]["sha256"] = digest(c.bundle)
    c.manifest.write_text(json.dumps(c.data))
    before = snapshot(c.repo)
    original = subprocess.run

    def guarded_run(command, **kwargs):
        if command[0] == "git" and "env" in kwargs:
            assert kwargs["env"]["GIT_NO_LAZY_FETCH"] == "1"
            assert kwargs["env"]["GIT_ALLOW_PROTOCOL"] == ""
        return original(command, **kwargs)

    monkeypatch.setattr(subprocess, "run", guarded_run)
    assert c.api.main(argv(c)) != 0
    assert snapshot(c.repo) == before
    assert not marker.exists()
    assert c.calls == []
    assert record(c)["backup_zip"] is None


@pytest.mark.parametrize("directory", ["venv", ".hermes", "node_modules"])
def test_runtime_preserved_without_read_or_backup(candidate, monkeypatch, directory):
    c = candidate
    runtime = c.repo / directory
    runtime.mkdir()
    payload = runtime / "sensitive-runtime"
    payload.write_text("fixture secret, not to be read")
    # Real venvs contain symlinks. These must remain untouched, not followed.
    (runtime / "python").symlink_to(c.root / "outside-runtime")
    (c.repo / ".git/info/exclude").write_text(directory + "/\n")
    before = payload.stat()
    original = Path.open

    def guarded_open(path, *args, **kwargs):
        assert runtime not in path.parents, "runtime content must not be read"
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", guarded_open)
    original_write = zipfile.ZipFile.write

    def guarded_zip_write(archive, filename, *args, **kwargs):
        assert runtime not in Path(filename).parents, "runtime must be pruned before ZIP reads"
        return original_write(archive, filename, *args, **kwargs)

    monkeypatch.setattr(zipfile.ZipFile, "write", guarded_zip_write)
    assert c.api.main(argv(c)) == 0
    after = payload.stat()
    assert (after.st_size, after.st_mtime_ns) == (before.st_size, before.st_mtime_ns)
    assert (runtime / "python").is_symlink()
    with zipfile.ZipFile(record(c)["backup_zip"]) as archive:
        assert not any(name.startswith(directory + "/") for name in archive.namelist())
    merge = next(row for row in record(c)["commands"] if "merge" in row["cmd"])
    assert "--no-overwrite-ignore" in merge["cmd"]


def add_candidate_path(c, name, *, symlink=False):
    path = c.source / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if symlink:
        path.symlink_to("elsewhere")
    else:
        path.write_text("candidate content")
    c.git(c.source, "add", "--", name)
    c.git(c.source, "commit", "--amend", "--no-edit")
    c.head = c.git(c.source, "rev-parse", "HEAD")
    c.bundle.unlink()
    c.git(c.source, "bundle", "create", str(c.bundle), "main")
    c.data["candidate_core_head"] = c.head
    c.data["bundle"].update(candidate_head=c.head, sha256=digest(c.bundle))
    c.manifest.write_text(json.dumps(c.data))


@pytest.mark.parametrize("directory", ["venv", ".hermes", "node_modules"])
@pytest.mark.parametrize("shape", ["child", "root_file", "root_link", "local_link"])
def test_runtime_candidate_path_conflicts_before_deployment(candidate, directory, shape):
    c = candidate
    runtime = c.repo / directory
    if shape == "local_link":
        runtime.symlink_to(c.root / "absent-outside", target_is_directory=True)
    else:
        runtime.mkdir()
        (runtime / "keep").write_text("runtime fixture")
    (c.repo / ".git/info/exclude").write_text(directory + "/\n" + directory + "\n")
    add_candidate_path(c, directory + "/new" if shape == "child" else directory,
                       symlink=shape == "root_link")
    before = snapshot(c.repo)
    assert c.api.main(argv(c)) != 0
    assert snapshot(c.repo) == before
    assert runtime.is_symlink() if shape == "local_link" else runtime.is_dir()
    assert c.calls == []
    assert record(c)["backup_zip"] is None


@pytest.mark.parametrize("case", ["tracked_dirty", "staged_dirty", "untracked_runtime",
                                  "unknown_ignored", "runtime_file"])
def test_runtime_allowlist_does_not_relax_source_safety(candidate, case):
    c = candidate
    if case in ("tracked_dirty", "staged_dirty"):
        (c.repo / "local").write_text("dirty")
        if case == "staged_dirty":
            c.git(c.repo, "add", "local")
    elif case == "untracked_runtime":
        (c.repo / "venv").mkdir()
        (c.repo / "venv/unknown").write_text("not ignored")
    elif case == "runtime_file":
        (c.repo / "venv").write_text("not a directory")
        (c.repo / ".git/info/exclude").write_text("venv\n")
    else:
        (c.repo / "unknown").mkdir()
        (c.repo / "unknown/keep").write_text("unknown ignored")
        (c.repo / ".git/info/exclude").write_text("unknown/\n")
    before = snapshot(c.repo)
    assert c.api.main(argv(c)) != 0
    assert snapshot(c.repo) == before
    assert c.calls == []
    assert record(c)["backup_zip"] is None


def test_combined_runtime_and_promisor_bundle_repair(candidate):
    c = candidate
    c.git(c.repo, "config", "remote.origin.promisor", "true")
    config_before = (c.repo / ".git/config").read_bytes()
    blob = c.git(c.repo, "rev-parse", "HEAD:local")
    (c.repo / ".git/objects" / blob[:2] / blob[2:]).unlink()
    directories = ("venv", ".hermes", "node_modules")
    for name in directories:
        (c.repo / name).mkdir()
        (c.repo / name / "keep").write_text("runtime " + name)
    (c.repo / ".git/info/exclude").write_text("\n".join(name + "/" for name in directories))
    before = {name: snapshot(c.repo / name) for name in directories}
    assert c.api.main(argv(c)) == 0
    assert {name: snapshot(c.repo / name) for name in directories} == before
    assert (c.repo / ".git/config").read_bytes() == config_before
    assert c.calls == ["install", "cli", "import", "plugin", "gateway"]


def test_merge_does_not_overwrite_late_ignored_file(candidate, monkeypatch):
    c = candidate
    (c.repo / ".git/info/exclude").write_text("official\n")
    original = c.api.write_manifest
    injected = False

    def late_file(manifest, path):
        nonlocal injected
        if not injected:
            (c.repo / "official").write_text("late local payload")
            injected = True
        return original(manifest, path)

    monkeypatch.setattr(c.api, "write_manifest", late_file)
    assert c.api.main(argv(c)) != 0
    assert c.git(c.repo, "rev-parse", "HEAD") == c.local
    assert (c.repo / "official").read_text() == "late local payload"
    assert c.calls == []
    assert not (c.home / "plugins").exists()
    merge = next(row for row in record(c)["commands"] if "merge" in row["cmd"])
    assert merge["exit_code"] != 0


@pytest.mark.parametrize("key", ["include.path", "includeIf.gitdir:/.path", "filter.fixture.clean"])
def test_execution_risk_config_still_rejected(candidate, key):
    c = candidate
    c.git(c.repo, "config", key, str(c.root / "nonexistent"))
    before = snapshot(c.repo)
    assert c.api.main(argv(c)) != 0
    assert snapshot(c.repo) == before
    assert c.calls == []
    assert record(c)["backup_zip"] is None


# Closed observed inventory, not a generic build-output allowlist. The 142 cache
# paths reproduce the observed count/shapes, not private production path names.
OBSERVED_DIRECTORIES = (
    ".hermes", ".pytest-cache", ".pytest_cache", ".venv",
    "apps/desktop/node_modules", "hermes_agent.egg-info", "hermes_cli/web_dist",
    "node_modules", "ui-tui/dist", "ui-tui/node_modules", "venv", "web/node_modules",
)
OBSERVED_FILES = (".bytecode-fingerprint", "install-stamp.json", "test_durations.json")
CACHE_DIRECTORIES = ("__pycache__",) + tuple(
    "/".join(["packages", f"module-{index}", *(["nested"] * (index % 7)), "__pycache__"])
    for index in range(141)
)
OBSERVED_PATHS = OBSERVED_DIRECTORIES + OBSERVED_FILES + CACHE_DIRECTORIES


def seed_ignored(c, directories, files=()):
    for name in directories:
        root = c.repo / name
        (root / "nested").mkdir(parents=True)
        (root / "nested/payload").write_bytes(b"must not be read or archived")
        (root / "link").symlink_to(c.root / "absent-outside")
    for name in files:
        (c.repo / name).write_bytes(b"generated file marker")
    (c.repo / ".git/info/exclude").write_text(
        "\n".join('/' + name + '/' for name in directories) + "\n" +
        "\n".join('/' + name for name in files) + "\n")


def payload_snapshot(c, directories, files):
    result = {}
    for name in directories:
        root = c.repo / name
        for path in (root, *root.rglob("*")):
            info = path.lstat()
            value = (os.readlink(path) if path.is_symlink() else
                     path.read_bytes() if path.is_file() else None)
            result[path.relative_to(c.repo).as_posix()] = (info.st_mtime_ns, value)
    for name in files:
        path = c.repo / name
        result[name] = (path.stat().st_mtime_ns, path.read_bytes())
    return result


@pytest.mark.parametrize("dry_run", [True, False])
def test_observed_157_ignored_preserved(candidate, monkeypatch, dry_run):
    c = candidate
    directories = OBSERVED_DIRECTORIES + CACHE_DIRECTORIES
    assert len(CACHE_DIRECTORIES) == 142 and len(OBSERVED_PATHS) == 157
    seed_ignored(c, directories, OBSERVED_FILES)
    status = c.git(c.repo, "status", "--porcelain", "--ignored=matching").splitlines()
    assert len(status) == 157 and all(row.startswith("!! ") for row in status)
    before = payload_snapshot(c, directories, OBSERVED_FILES)
    protected = tuple(c.repo / name for name in OBSERVED_PATHS)

    def forbidden(path):
        path = Path(path).absolute()
        return any(root == path or root in path.parents for root in protected)

    original_open = Path.open
    original_zip = zipfile.ZipFile.write
    original_walk = os.walk

    def guarded_open(path, *args, **kwargs):
        assert not forbidden(path), "approved payload must not be opened"
        return original_open(path, *args, **kwargs)

    def guarded_zip(archive, filename, *args, **kwargs):
        assert not forbidden(filename), "approved payload must not enter ZIP"
        return original_zip(archive, filename, *args, **kwargs)

    def guarded_walk(root, *args, **kwargs):
        for entry in original_walk(root, *args, **kwargs):
            assert not forbidden(entry[0]), "approved directories must be pruned"
            yield entry

    with monkeypatch.context() as guarded:
        guarded.setattr(Path, "open", guarded_open)
        guarded.setattr(zipfile.ZipFile, "write", guarded_zip)
        guarded.setattr(os, "walk", guarded_walk)
        assert c.api.main(argv(c, *(["--dry-run"] if dry_run else []))) == 0
    assert payload_snapshot(c, directories, OBSERVED_FILES) == before
    assert c.git(c.repo, "rev-parse", "HEAD") == (c.local if dry_run else c.head)
    if dry_run:
        assert not (c.root / "backups").exists() and c.calls == []
    else:
        with zipfile.ZipFile(record(c)["backup_zip"]) as archive:
            assert {"base", "local"} <= set(archive.namelist())
            assert not any(name == root or name.startswith(root + "/")
                           for name in archive.namelist() for root in OBSERVED_PATHS)
        merge = next(row for row in record(c)["commands"] if "merge" in row["cmd"])
        assert "--no-overwrite-ignore" in merge["cmd"]


def test_observed_157_real_cli_dry_run(candidate):
    c = candidate
    seed_ignored(c, OBSERVED_DIRECTORIES + CACHE_DIRECTORIES, OBSERVED_FILES)
    before = snapshot(c.root)
    result = subprocess.run([sys.executable, "-B", str(SCRIPT), *argv(c, "--dry-run")],
                            cwd=c.root, env=os.environ.copy(), capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert "NOT_EXECUTED" in result.stdout
    assert snapshot(c.root) == before
    assert not (c.root / "backups").exists()


@pytest.mark.parametrize("name", OBSERVED_DIRECTORIES + OBSERVED_FILES +
                         ("pkg/deep/__pycache__",))
@pytest.mark.parametrize("case", ["wrong_type", "root_link", "not_ignored",
                                  "candidate_same", "candidate_child", "candidate_link"])
def test_observed_payload_rejections(candidate, name, case):
    c = candidate
    is_file = name in OBSERVED_FILES
    path = c.repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if case == "root_link":
        path.symlink_to(c.root / "missing-outside", target_is_directory=not is_file)
    elif is_file != (case == "wrong_type"):
        path.write_text("keep generated file")
    else:
        path.mkdir()
        (path / "keep").write_text("keep generated directory")
    if case != "not_ignored":
        (c.repo / ".git/info/exclude").write_text('/' + name + "\n")
    if case.startswith("candidate_"):
        add_candidate_path(c, name + "/new" if case == "candidate_child" else name,
                           symlink=case == "candidate_link")
    before = snapshot(c.repo)
    assert c.api.main(argv(c)) != 0
    assert snapshot(c.repo) == before
    assert path.is_symlink() if case == "root_link" else path.exists()
    assert c.git(c.repo, "rev-parse", "HEAD") == c.local
    assert c.calls == [] and record(c)["backup_zip"] is None


@pytest.mark.parametrize("name", ["apps/desktop/node_modules", "hermes_cli/web_dist",
                                  "ui-tui/dist", "web/node_modules", "pkg/deep/__pycache__"])
@pytest.mark.parametrize("case", ["candidate_ancestor", "local_ancestor_link", "local_ancestor_file"])
def test_observed_ancestor_conflicts(candidate, name, case):
    c = candidate
    ancestor = name.split('/')[0]
    if case == "candidate_ancestor":
        seed_ignored(c, (name,))
        add_candidate_path(c, ancestor, symlink=True)
    else:
        path = c.repo / ancestor
        if case == "local_ancestor_link":
            outside = c.root / "outside"
            outside.mkdir()
            (outside / "marker").write_text("untouched")
            path.symlink_to(outside, target_is_directory=True)
        else:
            path.write_text("not a directory")
        (c.repo / ".git/info/exclude").write_text('/' + ancestor + "\n")
    before = snapshot(c.repo)
    assert c.api.main(argv(c)) != 0
    assert snapshot(c.repo) == before
    assert c.calls == [] and record(c)["backup_zip"] is None


@pytest.mark.parametrize("name", [".bytecode-fingerprint", "hermes_agent.egg-info/keep",
                                  "pkg/__pycache__/keep"])
def test_clean_tracked_payload_is_not_preserved(candidate, name):
    c = candidate
    path = c.repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("tracked source is not runtime")
    c.git(c.repo, "config", "user.name", "Fixture")
    c.git(c.repo, "config", "user.email", "fixture@example.invalid")
    c.git(c.repo, "add", "--", name)
    c.git(c.repo, "commit", "-m", "tracked payload")
    (c.repo / ".git/info/exclude").write_text(name.split('/')[0] + "/\n" + name + "\n")
    # Exercise the source gate directly: normal public entry also rejects this
    # changed L, but that alone would not prove the clean-tracked safety rule.
    c.api.main(argv(c, "--dry-run"))
    helper = sys.modules["hermes_candidate"]
    with pytest.raises(helper.CandidateError):
        helper._check_worktree(c.repo, {"commands": []})



@pytest.mark.parametrize("exit_code,output", [(1, ""), (0, "{}")])
def test_candidate_rejects_unusable_plugin(candidate, monkeypatch, exit_code, output):
    c = candidate
    monkeypatch.setattr(c.api, "_run_pm_code", lambda *args, **kwargs: SimpleNamespace(
        exit_code=exit_code, stderr="requires hermes >=0.23.4, running 0.22.2", stdout=output))
    assert c.api.main(argv(c)) != 0
    result = record(c)
    assert result["outcome"] != "succeeded"
    assert result["verify_status"] == "failed"
    assert c.calls == ["install", "cli", "import"]
