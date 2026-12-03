"""Explicit offline fixed-candidate input for the existing upgrade orchestrator.

No Hermes imports occur here. Dry-run is read-only; full bundle graph checks
require an isolated unpack during execution, before changing the target.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import tempfile
from dataclasses import dataclass


class CandidateError(Exception):
    """Reject an artifact or target without attempting source conversion."""


@dataclass(frozen=True)
class CandidateSpec:
    manifest_path: Path
    core_head: str
    local_core: str
    official_core: str
    merge_base: str
    bundle_path: Path
    bundle_sha256: str
    plugin_dist: Path
    plugin_files: dict[str, str]


def sha256_file(path: Path) -> str:
    """Return the SHA256 of a regular artifact file."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _plain_path(path: Path) -> None:
    for part in (path.absolute(), *path.absolute().parents):
        if part.is_symlink():
            raise CandidateError(f"symlink rejected: {part}")


def load_candidate(manifest_path: Path, expected_sha256: str, *,
                   bundle_path: Path, plugin_dist: Path) -> CandidateSpec:
    """Bind the exact manifest bytes before interpreting its real schema."""
    for path in (manifest_path, bundle_path, plugin_dist):
        _plain_path(path)
    raw = manifest_path.read_bytes()
    if not re.fullmatch(r"[0-9a-f]{64}", expected_sha256 or ""):
        raise CandidateError("manifest SHA256 must be explicit lowercase hex")
    if hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise CandidateError("manifest digest mismatch")
    data = json.loads(raw)
    if data.get("schema_version") != 1:
        raise CandidateError("unsupported candidate schema")
    commits = [data[key] for key in (
        "candidate_core_head", "local_core", "official_core", "merge_base")]
    if not all(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{40}", value)
               for value in commits):
        raise CandidateError("invalid exact commit identity")
    digest = data["bundle"]["sha256"]
    if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise CandidateError("invalid bundle digest")
    if data["bundle"].get("candidate_head") != commits[0]:
        raise CandidateError("bundle candidate identity mismatch")
    files = {}
    for entry in data["plugin_files"]:
        path = entry["path"]
        if not isinstance(path, str) or not path.startswith("feishu/"):
            raise CandidateError("plugin path must start with feishu/")
        relative = path[len("feishu/"):]
        parts = PurePosixPath(relative).parts
        if (not parts or "\\" in relative or relative.startswith("/")
                or any(part in (".", "..", ".git", ".install-metadata.json")
                       for part in parts)
                or PurePosixPath(relative).as_posix() != relative or relative in files):
            raise CandidateError(f"unsafe or duplicate plugin path: {path}")
        value = entry["sha256"]
        if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
            raise CandidateError(f"invalid plugin digest: {path}")
        files[relative] = value
    if not files:
        raise CandidateError("empty plugin inventory")
    return CandidateSpec(
        manifest_path=manifest_path, core_head=commits[0], local_core=commits[1],
        official_core=commits[2], merge_base=commits[3], bundle_path=bundle_path,
        bundle_sha256=digest, plugin_dist=plugin_dist, plugin_files=files)


def verify_plugin_tree(spec: CandidateSpec, root: Path) -> None:
    """Require the complete exact inventory, rejecting all links/special files."""
    _plain_path(root)
    if not root.is_dir():
        raise CandidateError(f"missing plugin directory: {root}")
    found = {}
    directories = set()
    for base, names, files in os.walk(root, followlinks=False):
        for name in names + files:
            path = Path(base) / name
            mode = path.lstat().st_mode
            relative = path.relative_to(root).as_posix()
            if stat.S_ISLNK(mode) or not (stat.S_ISDIR(mode) or stat.S_ISREG(mode)):
                raise CandidateError(f"plugin symlink/special file rejected: {relative}")
            if stat.S_ISREG(mode):
                found[relative] = path
            else:
                directories.add(relative)
    expected_dirs = {parent.as_posix() for name in spec.plugin_files
                     for parent in PurePosixPath(name).parents if str(parent) != "."}
    if set(found) != set(spec.plugin_files) or directories != expected_dirs:
        raise CandidateError(f"plugin inventory mismatch: {root}")
    # Never read unknown files (which could be credentials/source metadata).
    if any(sha256_file(found[name]) != value for name, value in spec.plugin_files.items()):
        raise CandidateError(f"plugin bytes mismatch: {root}")


def _git(args: list[str], *, cwd: Path, manifest: dict,
         input_bytes: bytes | None = None,
         object_dir: Path | None = None) -> subprocess.CompletedProcess:
    # Do not inherit alternate object directories/config or credential helpers.
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1",
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_TERMINAL_PROMPT="0", GIT_ALLOW_PROTOCOL="")
    # Bundle plumbing reads explicit local files, not a Git transport. Deny even
    # file-remote lazy fetches (including on Git versions ignoring NO_LAZY_FETCH).
    if object_dir is not None:
        env["GIT_OBJECT_DIRECTORY"] = str(object_dir)
    command = ["git", "-c", f"core.hooksPath={os.devnull}", "-c", "core.fsmonitor=false",
               "-c", "submodule.recurse=false", *args]
    result = subprocess.run(command, cwd=cwd, env=env, input=input_bytes,
                            capture_output=True, timeout=180, check=False)
    manifest["commands"].append({
        "cmd": command, "cwd": str(cwd), "exit_code": result.returncode,
        "stdout": result.stdout.decode(errors="replace"),
        "stderr": result.stderr.decode(errors="replace"),
    })
    if result.returncode:
        raise CandidateError(f"git {args[0]} failed (native exit {result.returncode}): "
                             f"{result.stderr.decode(errors='replace')[:300]}")
    return result


def _out(args: list[str], repo: Path, manifest: dict) -> str:
    return _git(args, cwd=repo, manifest=manifest).stdout.decode().strip()


# Closed observed inventory: do not generalize to arbitrary ignored build output.
RUNTIME_DIRECTORIES = (
    "venv", ".hermes", "node_modules", ".venv", ".pytest-cache", ".pytest_cache",
    "apps/desktop/node_modules", "hermes_agent.egg-info", "hermes_cli/web_dist",
    "ui-tui/dist", "ui-tui/node_modules", "web/node_modules",
)
RUNTIME_FILES = (".bytecode-fingerprint", "install-stamp.json", "test_durations.json")


def _runtime_root(name: str) -> str | None:
    """Classify only known roots or the first __pycache__ path component."""
    name = name.rstrip("/")
    for root in (*RUNTIME_DIRECTORIES, *RUNTIME_FILES):
        if name == root or (root in RUNTIME_DIRECTORIES and name.startswith(root + "/")):
            return root
    parts = PurePosixPath(name).parts
    if "__pycache__" in parts:
        return PurePosixPath(*parts[:parts.index("__pycache__") + 1]).as_posix()
    return None


def _plain_runtime_root(repo: Path, name: str) -> bool:
    # Inspect ancestors from the checkout downward, never through a link.
    path = repo
    parts = PurePosixPath(name).parts
    for index, part in enumerate(parts):
        path = path / part
        try:
            mode = path.lstat().st_mode
        except FileNotFoundError:
            return False
        is_file = index == len(parts) - 1 and name in RUNTIME_FILES
        if not (stat.S_ISREG(mode) if is_file else stat.S_ISDIR(mode)):
            raise CandidateError("runtime root/ancestor must have its declared plain file/directory type")
    return True


def _check_worktree(repo: Path, manifest: dict,
                    object_dir: Path | None = None) -> tuple[str, ...]:
    """Allow only ignored, untracked observed payloads; never inspect their bytes."""
    preserved = {name for name in (*RUNTIME_DIRECTORIES, *RUNTIME_FILES)
                 if _plain_runtime_root(repo, name)}
    tracked = _git(["ls-files", "-z"], cwd=repo, manifest=manifest,
                   object_dir=object_dir).stdout.split(b"\0")
    if any(_runtime_root(os.fsdecode(path)) is not None for path in tracked if path):
        raise CandidateError("tracked runtime/cache paths cannot be preserved")
    status = _git(["status", "--porcelain=v1", "-z", "--untracked-files=all",
                   "--ignored=matching"], cwd=repo, manifest=manifest,
                  object_dir=object_dir).stdout
    for entry in status.split(b"\0"):
        if not entry:
            continue
        root = _runtime_root(os.fsdecode(entry[3:]))
        if entry[:3] != b"!! " or root is None:
            raise CandidateError("dirty/unknown ignored target files rejected; no automatic stash")
        if not _plain_runtime_root(repo, root):
            raise CandidateError("missing preserved runtime root")
        preserved.add(root)
    if preserved:
        ignored = _git(["check-ignore", "--stdin", "-z"], cwd=repo, manifest=manifest,
                       object_dir=object_dir,
                       input_bytes=b"\0".join(os.fsencode(name) for name in sorted(preserved)) + b"\0")
        if set(ignored.stdout.split(b"\0")) - {b""} != {os.fsencode(name) for name in preserved}:
            raise CandidateError("preserved runtime roots must themselves be Git ignored")
    return tuple(sorted(preserved))


def _check_runtime_paths(spec: CandidateSpec, repo: Path, staging: Path,
                         manifest: dict) -> tuple[str, ...]:
    # Check the complete M tree, not just its diff: unchanged tracked ancestors
    # (including links/files) can also collide with an existing preserved root.
    preserved = _check_worktree(repo, manifest, staging / "objects")
    paths = _git(["ls-tree", "-r", "--name-only", "-z", spec.core_head],
                 cwd=staging, manifest=manifest).stdout.split(b"\0")
    for name in preserved:
        root = os.fsencode(name)
        if any(path == root or path.startswith(root + b"/") or root.startswith(path + b"/")
               for path in paths if path):
            raise CandidateError("candidate tracked path conflicts with preserved runtime")
    return preserved


def _check_target(config, spec: CandidateSpec, manifest: dict, *,
                  check_worktree: bool = True, object_dir: Path | None = None) -> Path:
    repo = config.repo.absolute()
    _plain_path(repo)
    if _out(["rev-parse", "--show-toplevel"], repo, manifest) != str(repo):
        raise CandidateError("target must be the checkout root")
    # Historical promisor markers do not imply missing objects. Actual-mode
    # status uses only the verified, self-contained staging object database.
    config_text = _out(["config", "--local", "--no-includes", "--name-only", "--list"],
                       repo, manifest)
    for line in config_text.lower().splitlines():
        if line.startswith(("filter.", "include.", "includeif.")):
            raise CandidateError("checkout filters/includes not supported")
    if _out(["branch", "--show-current"], repo, manifest) != config.branch:
        raise CandidateError("target branch mismatch")
    head = _out(["rev-parse", "HEAD"], repo, manifest)
    manifest.update(pre_head=head, pre_branch=config.branch)
    if head != spec.local_core:
        raise CandidateError("target HEAD must equal manifest local_core (L)")
    if check_worktree:
        _check_worktree(repo, manifest, object_dir)
    home = config.candidate_plugin_home.absolute()
    target = home / "plugins" / "feishu"
    _plain_path(target)
    plugins = home / "plugins"
    if plugins.exists():
        # No metadata is interpreted, erased or rewritten. Unknown root files and
        # install markers require a separately supported source conversion.
        if any(path.name.startswith(".") or not path.is_dir() or path.is_symlink()
               for path in plugins.iterdir()):
            raise CandidateError("plugin source metadata/markers require supported source conversion")
    if target.exists() and any(target.iterdir()):
        try:
            verify_plugin_tree(spec, target)
        except CandidateError as exc:
            raise CandidateError("nonempty/Git/catalog plugin requires supported source conversion") from exc
    # Keep backups, input and deployment outside the core checkout and each other.
    locations = [repo, spec.plugin_dist.absolute(), target, config.backup_dir.absolute()]
    for index, left in enumerate(locations):
        for right in locations[index + 1:]:
            if left == right or left in right.parents or right in left.parents:
                raise CandidateError("overlapping core/dist/plugin/backup paths rejected")
    return target


def _check_graph(spec: CandidateSpec, repo: Path, manifest: dict) -> None:
    for commit in (spec.core_head, spec.local_core, spec.official_core, spec.merge_base):
        if _out(["rev-parse", f"{commit}^{{commit}}"], repo, manifest) != commit:
            raise CandidateError("commit type/identity mismatch")
    for ancestor, descendant in ((spec.local_core, spec.core_head),
                                 (spec.official_core, spec.core_head),
                                 (spec.merge_base, spec.local_core),
                                 (spec.merge_base, spec.official_core)):
        _git(["merge-base", "--is-ancestor", ancestor, descendant], cwd=repo, manifest=manifest)
    if _out(["merge-base", spec.local_core, spec.official_core], repo, manifest) != spec.merge_base:
        raise CandidateError("merge base mismatch")
    parents = _out(["show", "-s", "--format=%P", spec.core_head], repo, manifest).split()
    if parents != [spec.local_core, spec.official_core]:
        raise CandidateError("candidate must have the exact L/U merge parents")
    # Submodule checkout is not an implicit executable deployment step.
    tree = _out(["ls-tree", "-r", spec.core_head], repo, manifest)
    if any(line.startswith("160000 ") for line in tree.splitlines()):
        raise CandidateError("candidate gitlinks not supported")


PLUGIN_PROBE_CODE = """
import json, sys
sys.path.insert(0, sys.argv[1])
import hermes_bootstrap
from hermes_cli.plugins import discover_plugins, get_plugin_manager
from gateway.platform_registry import platform_registry
discover_plugins()
plugin = next((p for p in get_plugin_manager().list_plugins() if p['key'] == 'feishu'), None)
if plugin is None or not plugin['enabled'] or plugin['error']:
    raise SystemExit('Feishu plugin unavailable: ' + str(plugin and plugin['error']))
entry = platform_registry.get('feishu')
if entry is None or not entry.check_fn():
    raise SystemExit('Feishu platform registration or dependencies unavailable')
print(json.dumps({'plugin': 'feishu', 'registered': True, 'dependencies': True}))
"""


def verify_candidate_plugin(api, config, manifest: dict) -> None:
    """Reject a copied plugin that the selected owner cannot actually load."""
    interpreter = api._launcher_python(config.hermes_bin)
    if not interpreter:
        manifest['verify_status'] = 'failed'
        raise CandidateError('cannot resolve the plugin runtime interpreter')
    result = api._run_pm_code(config, manifest, Path(interpreter), PLUGIN_PROBE_CODE,
                              label='candidate-feishu', timeout=120)
    if result.exit_code != 0:
        manifest['verify_status'] = 'failed'
        raise CandidateError('Feishu plugin verification failed: ' + api.redact(result.stderr)[-600:])
    payload = api._pm_json(result)
    if payload != {'plugin': 'feishu', 'registered': True, 'dependencies': True}:
        manifest['verify_status'] = 'failed'
        raise CandidateError('Feishu plugin verification returned no readiness evidence')
    manifest['plugin_readiness'] = payload


def upgrade_candidate(api, config) -> int:
    """Run the explicit candidate path, reusing backup/install/verify/manifest."""
    manifest = api.init_manifest(config)
    manifest.update(candidate_manifest=str(config.candidate_manifest),
                    candidate_manifest_sha256=config.candidate_manifest_sha256,
                    restart_status="skipped", push_status="skipped", mode="fixed-candidate")
    mpath = api.manifest_path(config.backup_dir)
    # An unsafe error-output path must not be used even to report rejection.
    try:
        backup = config.backup_dir.absolute()
        _plain_path(backup)
        inputs = (config.repo, config.candidate_plugin_dist, config.candidate_plugin_home,
                  config.candidate_manifest, config.candidate_bundle)
        for path in inputs:
            if path is None:
                raise CandidateError("incomplete candidate inputs")
            path = path.absolute()
            if backup == path or backup in path.parents or path in backup.parents:
                raise CandidateError("backup must not overlap candidate inputs/core/plugin home")
    except CandidateError as exc:
        api.log_err(f"[candidate] unsafe output: {exc}; no failure manifest written")
        return 1
    try:
        if (config.restart or config.push or config.preserve_features
                or config.patches_manifest or config.rollback_manifest):
            raise CandidateError("candidate mode requires --no-restart --no-push; no remote/rollback options")
        spec = load_candidate(config.candidate_manifest, config.candidate_manifest_sha256,
                              bundle_path=config.candidate_bundle,
                              plugin_dist=config.candidate_plugin_dist)
        if config.version_ref != spec.core_head:
            raise CandidateError("--version must equal exact candidate M")
        if not spec.bundle_path.is_file() or sha256_file(spec.bundle_path) != spec.bundle_sha256:
            raise CandidateError("bundle missing/digest mismatch")
        heads = _out(["bundle", "list-heads", str(spec.bundle_path.absolute())],
                     config.repo, manifest)
        if not any(line.split()[0] == spec.core_head for line in heads.splitlines()):
            raise CandidateError("bundle missing candidate M")
        verify_plugin_tree(spec, spec.plugin_dist)
        target = _check_target(config, spec, manifest, check_worktree=config.dry_run)
        manifest.update(target_sha=spec.core_head, plugin_target=str(target),
                        plugin_preexisting=target.exists(), merge_mode="ff-only")
        if config.dry_run:
            print("FIXED-CANDIDATE DRY-RUN: digest, bundle refs, full plugin bytes, target L/clean/source checked.")
            print("NOT_EXECUTED: isolated bundle unpack/fsck/exact ancestry, runtime/candidate path conflicts (requires writes), backup, ff-only, plugin publish, PM install/verify.")
            print("No writes, network, lazy-fetch, import, restart or push; not a full bundle/ancestry validation.")
            return 0
        if not config.yes:
            raise CandidateError("candidate execution requires --yes")
        # Isolated bundle validation precedes backups or changes to the target.
        with tempfile.TemporaryDirectory(prefix="hermes-candidate-") as temporary:
            staging = Path(temporary)
            _git(["init", "--bare", "--template=", str(staging)], cwd=staging, manifest=manifest)
            _git(["bundle", "verify", str(spec.bundle_path.absolute())], cwd=staging, manifest=manifest)
            _git(["bundle", "unbundle", str(spec.bundle_path.absolute())], cwd=staging, manifest=manifest)
            _git(["fsck", "--full", "--no-reflogs", spec.core_head], cwd=staging, manifest=manifest)
            _check_graph(spec, staging, manifest)
            # Revalidate inputs/target just before the first deployment write.
            if sha256_file(spec.bundle_path) != spec.bundle_sha256:
                raise CandidateError("bundle changed during validation")
            verify_plugin_tree(spec, spec.plugin_dist)
            preserved = _check_runtime_paths(spec, config.repo, staging, manifest)
            _check_target(config, spec, manifest, object_dir=staging / "objects")
            api.create_zip_backup(config.repo, api.backup_zip_path(config.backup_dir),
                                  manifest, verbose=config.verbose,
                                  exclude_dirs=tuple(name for name in preserved
                                                     if name not in RUNTIME_FILES),
                                  exclude_files=RUNTIME_FILES)
            manifest["plugin_backup"] = "absent" if not target.exists() else "empty"
            if target.exists() and any(target.iterdir()):
                plugin_backup = config.backup_dir / (mpath.stem + "-feishu")
                shutil.copytree(target, plugin_backup)
                manifest["plugin_backup"] = str(plugin_backup)
            api.write_manifest(manifest, mpath)
            _git(["bundle", "unbundle", str(spec.bundle_path.absolute())],
                 cwd=config.repo, manifest=manifest)
            _git(["merge", "--ff-only", "--no-edit", "--no-overwrite-ignore", spec.core_head],
                 cwd=config.repo, manifest=manifest)
            manifest["post_head"] = _out(["rev-parse", "HEAD"], config.repo, manifest)
            if manifest["post_head"] != spec.core_head:
                raise CandidateError("post HEAD mismatch")
            if not target.exists() or not any(target.iterdir()):
                target.parent.mkdir(parents=True, exist_ok=True)
                # Publish a complete directory, not a partially copied plugin.
                with tempfile.TemporaryDirectory(prefix=".candidate-", dir=target.parent) as directory:
                    ready = Path(directory) / "feishu"
                    shutil.copytree(spec.plugin_dist, ready)
                    verify_plugin_tree(spec, ready)
                    if target.exists():
                        target.rmdir()  # only an empty preflight-approved directory
                    ready.rename(target)
            verify_plugin_tree(spec, target)
            manifest["plugin_status"] = "verified"
            api.write_manifest(manifest, mpath)
        # First new-core ordinary import/PM operation occurs after plugin publish.
        # Bind discovery to the explicit owner, not an ambient foreign profile.
        previous = {name: os.environ.get(name) for name in ("HERMES_HOME", "HERMES_PROFILE")}
        try:
            os.environ["HERMES_HOME"] = str(config.candidate_plugin_home.absolute())
            os.environ.pop("HERMES_PROFILE", None)
            api.install_editable(config, manifest)
            version = api.verify_cli(config, manifest)
            api.verify_import(config, manifest)
            verify_candidate_plugin(api, config, manifest)
            api.verify_gateway_pre(config, manifest)
            api.set_verify_ok(manifest)
        finally:
            for name, value in previous.items():
                if value is None:
                    os.environ.pop(name, None)
                else:
                    os.environ[name] = value
        api.finalize_upgrade_success(manifest, post_head=spec.core_head, effective_version=version)
        api.write_manifest(manifest, mpath)
        print(f"Fixed candidate completed; manifest: {mpath}")
        return 0
    except (CandidateError, OSError, ValueError, KeyError, TypeError,
            subprocess.SubprocessError, api.UpgradeError) as exc:
        manifest["outcome"] = "failed"
        api.add_manifest_error(manifest, "candidate", type(exc).__name__, str(exc),
                               ["Stop; preserve paired core/plugin and PM recovery anchors. No automatic rollback."])
        if not config.dry_run:
            api.write_manifest(manifest, mpath)
        api.log_err(f"[candidate] {exc}")
        return getattr(exc, "exit_code", 1)
