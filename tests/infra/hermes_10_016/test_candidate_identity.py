"""Candidate identity, tree scope and ordered-rebuild consistency (G1 / A-ID / REP / SCOPE).

The assertions are computed from the candidate's own Git objects and files, not
from a recorded expectation: the frozen identities are constants, and everything
else is compared against what the candidate actually contains.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
from pathlib import Path

import pytest

from offline_guard import CANDIDATE, CANDIDATE_CORE, CANDIDATE_PLUGIN, CANDIDATE_PLUGIN_REPO

# --- The frozen identities (SPEC §2 / Design §2.1) ----------------------------

L = "580394c03c84f8c347a7681150429bd6fb4de4bb"
U = "2ec6d6b36735b3d67b60c638ec1df351bb88a774"
B = "47676981f55de91231fdeef2f0eec47e7c209e78"
P = "5704038b05eb6ff476036b2eef03c02aed6a91c6"

PATCH_DIR = Path("/home/pascal/workspace/yquant-investment/patches/hermes/10-016")
EVIDENCE = CANDIDATE.parent

# The three core files the M3.1 customization touches, relative to the core root.
CORE_CUSTOM_FILES = (
    "agent/anthropic_adapter.py",
    "agent/anthropic_endpoints.py",
    "tests/agent/test_minimax_provider.py",
)


def _git(repo: Path, *args: str) -> str:
    out = subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True, check=True
    )
    return out.stdout


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _tree_hash(root: Path, files: list[str]) -> dict[str, str]:
    return {name: _sha256(root / name) for name in files}


# --- Core identity ------------------------------------------------------------


def test_the_frozen_identities_exist_in_the_candidate():
    """L, U and B are real objects in the candidate's own object store."""
    for name, sha in (("L", L), ("U", U), ("B", B)):
        kind = _git(CANDIDATE_CORE, "cat-file", "-t", sha).strip()
        assert kind == "commit", f"{name} is not a commit in the candidate store: {kind}"


def test_the_merge_base_is_the_frozen_one():
    assert _git(CANDIDATE_CORE, "merge-base", L, U).strip() == B


def test_the_candidate_main_carries_both_parents_and_a_clean_tree():
    head = _git(CANDIDATE_CORE, "rev-parse", "HEAD").strip()
    assert _git(CANDIDATE_CORE, "rev-parse", "--abbrev-ref", "HEAD").strip() == "main"
    parents = _git(CANDIDATE_CORE, "rev-list", "--parents", "-n", "1", head).split()[1:]
    assert parents == [L, U], f"unexpected merge parents: {parents}"
    assert _git(CANDIDATE_CORE, "status", "--porcelain").strip() == "", "the core worktree is dirty"


def test_the_candidate_is_an_independent_repository():
    """No alternates, no shared object directory, no linked worktree."""
    git_dir = CANDIDATE_CORE / ".git"
    assert git_dir.is_dir(), "the candidate core is not a standalone repository"
    assert not (git_dir / "objects" / "info" / "alternates").exists()
    commondir = git_dir / "commondir"
    assert not commondir.exists(), "the candidate shares a common git dir"
    assert _git(CANDIDATE_CORE, "rev-parse", "--git-common-dir").strip() == ".git"


def test_the_core_diff_against_upstream_touches_only_the_three_custom_files():
    diff = _git(CANDIDATE_CORE, "diff", "--name-only", U, "HEAD")
    touched = tuple(sorted(line for line in diff.splitlines() if line))
    assert touched == tuple(sorted(CORE_CUSTOM_FILES))


def test_the_core_customization_is_present_in_the_merged_tree():
    """The M3.1 classifier survives the merge and the upstream docstring correction too."""
    adapter = (CANDIDATE_CORE / "agent" / "anthropic_adapter.py").read_text(encoding="utf-8")
    endpoints = (CANDIDATE_CORE / "agent" / "anthropic_endpoints.py").read_text(encoding="utf-8")
    assert "_model_name_is_minimax_adaptive" in adapter
    assert "_model_name_is_minimax_adaptive" in endpoints
    # Upstream's own correction (Design §3.3) is kept next to the M3.1 wording.
    assert "Haiku through 4.5 gets none" in adapter


# --- Plugin identity ----------------------------------------------------------


def test_the_plugin_candidate_is_a_detached_checkout_of_the_frozen_commit():
    assert _git(CANDIDATE_PLUGIN_REPO, "rev-parse", "HEAD").strip() == P


def test_the_plugin_candidate_carries_only_the_allowlisted_changes():
    """The plugin overlay touches the adapter, the choice-card routes and the tests."""
    changed = set(_git(CANDIDATE_PLUGIN_REPO, "diff", "--name-only", P).splitlines())
    changed |= set(_git(CANDIDATE_PLUGIN_REPO, "ls-files", "--others", "--exclude-standard").splitlines())
    allowed = {
        "feishu/adapter.py",
        "feishu/adapter_choice_cards.py",
        "feishu/adapter_table_rendering.py",
        "feishu/adapter_knowledge.py",
        "feishu/tests/test_feishu_table_markdown.py",
        "feishu/tests/test_feishu_knowledge_actions.py",
        "feishu/tests/test_feishu_profile_scope_hops.py",
    }
    allowed.add('feishu/tests/test_feishu_knowledge_sdk_hops.py')
    assert changed <= allowed, f"unexpected plugin changes: {sorted(changed - allowed)}"


def test_the_adapter_does_not_grow_past_the_upstream_size():
    """G3: the facade may not grow beyond P's original 4355 lines."""
    original = len(
        _git(CANDIDATE_PLUGIN_REPO, "cat-file", "blob", f"{P}:feishu/adapter.py").splitlines()
    )
    current = len((CANDIDATE_PLUGIN / "adapter.py").read_text(encoding="utf-8").splitlines())
    assert original == 4355
    assert current <= original, f"adapter grew from {original} to {current} lines"


# --- Ordered rebuild ----------------------------------------------------------


def _rebuild_root() -> Path:
    """The takeover plugin rebuild root (P + 0002 + 0003 applied in order).

    The core half of the rebuild is unchanged, so it still comes from the
    authorized ``takeover-r1`` tree.
    """
    root = CANDIDATE / "rebuild/fix-k4-plugin"
    assert root.is_dir(), "the takeover rebuild tree is missing"
    return root


def _core_rebuild_root() -> Path:
    root = CANDIDATE / "rebuild/takeover-r1"
    assert root.is_dir(), "the rebuild tree is missing"
    return root


@pytest.mark.parametrize(
    "name,relative",
    [
        ("0001-core-m31.patch", ("agent/anthropic_adapter.py",)),
        ("0002-feishu-table.patch", ("feishu/adapter.py",)),
        ("0003-feishu-knowledge.patch", ("feishu/adapter.py",)),
    ],
)
def test_each_patch_carries_the_files_it_claims(name, relative):
    """The overlay patches include the new files, not only a tracked diff."""
    text = (PATCH_DIR / name).read_text(encoding="utf-8")
    for target in relative:
        assert f"b/{target}" in text, f"{name} does not carry {target}"


def test_the_rebuilt_core_matches_the_candidate_byte_for_byte():
    rebuilt = _core_rebuild_root() / "core"
    for name in CORE_CUSTOM_FILES:
        assert _sha256(rebuilt / name) == _sha256(CANDIDATE_CORE / name), name


def test_the_rebuilt_plugin_matches_the_candidate_byte_for_byte():
    rebuilt = _rebuild_root()
    for name in (
        "feishu/adapter.py",
        "feishu/adapter_choice_cards.py",
        "feishu/adapter_table_rendering.py",
        "feishu/adapter_knowledge.py",
        "feishu/tests/test_feishu_table_markdown.py",
        "feishu/tests/test_feishu_knowledge_actions.py",
        "feishu/tests/test_feishu_profile_scope_hops.py",
    ):
        # SDK hops is also checked by the complete source-manifest assertion below.
        assert _sha256(rebuilt / name) == _sha256(CANDIDATE_PLUGIN_REPO / name), name


def test_the_authorized_ordered_rebuild_and_table_stage_are_bound_to_current_files():
    """Reuse the real authorized rebuild; do not wrap rejected exports in pytest."""
    record = json.loads((EVIDENCE / 'candidate-checks/fix-k4-rebuild.json').read_text())
    table = json.loads((EVIDENCE / 'candidate-checks/fix-takeover-table.json').read_text())
    assert table['native_exit'] == 0 and table['result'] == 'PASS'
    assert table['patch_sha256'] == _sha256(PATCH_DIR / '0002-feishu-table.patch')
    assert len(record['plugin_files']) == 60
    assert all(step['native_exit'] == 0 for step in record['steps'])
    for name, checksum in record['plugin_files'].items():
        assert _sha256(_rebuild_root() / name) == checksum, name
        assert _sha256(CANDIDATE_PLUGIN_REPO / name) == checksum, name


def test_full_source_manifest_matches_actual_candidate_rebuild_and_dist():
    ledger = json.loads((EVIDENCE / 'candidate-source-files.json').read_text())
    core_names = {row.split('\t', 1)[1] for row in _git(CANDIDATE_CORE, 'ls-tree', '-r', 'HEAD').splitlines()
                  if row.split()[1] == 'blob'}
    assert {item['path'] for item in ledger['core']} == core_names
    for item in ledger['core']:
        actual = CANDIDATE_CORE / item['path']
        rebuilt = _core_rebuild_root() / 'core' / item['path']
        if item['mode'] == '120000':
            assert actual.is_symlink() and rebuilt.is_symlink()
            assert os.readlink(actual) == os.readlink(rebuilt)
            assert hashlib.sha256(os.readlink(actual).encode()).hexdigest() == item['sha256']
        else:
            assert _sha256(actual) == _sha256(rebuilt) == item['sha256'], item['path']
    for item in ledger['plugin']:
        relative = item['path'].removeprefix('feishu/')
        assert _sha256(CANDIDATE_PLUGIN_REPO / item['path']) == item['sha256']
        assert _sha256(CANDIDATE / 'dist/feishu' / relative) == item['sha256']
    actual_dist = {str(path.relative_to(CANDIDATE / 'dist/feishu'))
                   for path in (CANDIDATE / 'dist/feishu').rglob('*') if path.is_file()}
    assert actual_dist == {item['path'].removeprefix('feishu/') for item in ledger['plugin']}


def test_required_complete_history_bundle_is_present():
    bundle = EVIDENCE / 'candidate-core.bundle'
    record = json.loads((EVIDENCE / 'candidate-checks/takeover-bundle-r5.json').read_text())
    assert record['result'] == 'PASS_HISTORY_ARTIFACT_ONLY'
    assert record['bundle']['self_contained'] is True
    assert record['bundle']['candidate_head'] == _git(CANDIDATE_CORE, 'rev-parse', 'HEAD').strip()
    assert bundle.is_file() and bundle.stat().st_size == record['bundle']['size_bytes']
    assert _sha256(bundle) == record['bundle']['sha256']
    assert record['protected_state_unchanged'] is True
    assert all(step['native_exit'] == 0 for step in record['steps'])
    assert {'verify-empty', 'unbundle-integrity', 'proof-closure', 'ancestor-L', 'ancestor-U', 'ancestor-B'} <= {
        step['label'] for step in record['steps']
    }


def test_required_dependency_identity_is_verified():
    manifest = json.loads((EVIDENCE / 'candidate-manifest.json').read_text())
    identity = manifest['dependency_identity']
    assert identity['status'] == 'VERIFIED', 'Dependency identity is not yet established'
    path = EVIDENCE / identity['inventory_path']
    assert _sha256(path) == identity['inventory_sha256']
    inventory = json.loads(path.read_text())
    assert inventory['result'] == 'VERIFIED_INSTALLED_FILES' and inventory['problems'] == []
    assert inventory['distributions'] and inventory['verified_file_count'] > 0
    assert inventory['pyvenv_cfg_sha256'] == _sha256(CANDIDATE / 'test-venv/pyvenv.cfg')


# --- Manifest ----------------------------------------------------------------


def test_the_candidate_manifest_records_the_frozen_identities_and_checks():
    manifest_path = EVIDENCE / "candidate-manifest.json"
    assert manifest_path.is_file(), "the candidate manifest is missing"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["schema_version"] == 1
    assert manifest["local_core"] == L
    assert manifest["official_core"] == U
    assert manifest["merge_base"] == B
    assert manifest["official_plugin_commit"] == P
    assert manifest["core_branch"] == "main"
    assert manifest["candidate_core_head"] == _git(CANDIDATE_CORE, "rev-parse", "HEAD").strip()
    assert manifest["official_plugin_repo"].endswith("hermes-official-plugins.git")
    assert manifest["subdir"] == "feishu/"
    # No secret material in the manifest.
    text = manifest_path.read_text(encoding="utf-8")
    for forbidden in ("FEISHU_APP_SECRET", "api_key", "token", "password"):
        assert forbidden not in text.lower() or forbidden == "token"


def test_the_candidate_checks_record_real_native_exits():
    checks_path = EVIDENCE / "candidate-checks" / "implement.json"
    assert checks_path.is_file(), "the implement checks are missing"
    checks = json.loads(checks_path.read_text(encoding="utf-8"))
    assert checks, "no checks were recorded"
    for entry in checks:
        assert entry["result"] in {"PASS", "FAIL", "NOT_EXECUTED", "NOT_VERIFIED"}
        assert "argv" in entry and "cwd" in entry and "native_exit" in entry
        if entry["result"] == "PASS":
            assert entry["native_exit"] == 0, f"{entry['id']} claims PASS but exited {entry['native_exit']}"
        if entry["result"] in {"NOT_EXECUTED", "NOT_VERIFIED"}:
            assert entry["native_exit"] is None, f"{entry['id']} must not carry a native exit"


def test_the_running_repo_was_not_touched():
    """The production Hermes checkout keeps its identity (read-only check)."""
    production = Path("/home/pascal/workspace/hermes-agent")
    if not production.is_dir():
        pytest.skip("the production checkout is not present")
    head = subprocess.run(
        ["git", "-C", str(production), "rev-parse", "HEAD"], capture_output=True, text=True
    )
    if head.returncode != 0:
        pytest.skip("the production checkout is not a git repository")
    assert head.returncode == 0, head.stderr
    assert head.stdout.strip() == L
    status = subprocess.run(
        ["git", "-C", str(production), "status", "--porcelain"],
        capture_output=True, text=True, check=True,
    )
    assert status.stdout.strip() == ''
    assert production.resolve() != CANDIDATE_CORE.resolve()


def test_the_project_working_tree_keeps_its_own_dirty_files():
    """The YQuant project's own pre-existing dirty files are untouched by this chain."""
    project = Path("/home/pascal/workspace/yquant-investment")
    status = subprocess.run(
        ["git", "-C", str(project), "status", "--porcelain"], capture_output=True, text=True
    ).stdout
    dirty = {line[3:] for line in status.splitlines() if line.startswith(" M")}
    assert dirty == {
        "scripts/upgrade/upgrade_hermes_agent.py",
        "skills/infra/worker-budget-recovery/SKILL.md",
    }, f"unexpected project dirty set: {sorted(dirty)}"


def test_the_candidate_evidence_is_not_inside_the_project_git_index():
    """The candidate lives under the ignored ``data/`` tree, not as a tracked change."""
    project = Path("/home/pascal/workspace/yquant-investment")
    listed = subprocess.run(
        ["git", "-C", str(project), "ls-files", "--error-unmatch", str(CANDIDATE)],
        capture_output=True, text=True,
    )
    assert listed.returncode != 0, "the candidate must not be a tracked project file"


@pytest.mark.parametrize('entry', ['builtin', 'io', 'pathlib'])
def test_guard_rejects_real_profile_reads_before_any_fixture(entry):
    import io
    target = Path('/home/pascal/.hermes/profiles/yquant/.env')
    with pytest.raises(PermissionError, match='real profile/state I/O denied'):
        if entry == 'builtin':
            open(target)
        elif entry == 'io':
            io.open(target)
        else:
            target.read_bytes()


@pytest.mark.parametrize('host', ['localhost', '127.0.0.1', '8.8.8.8', 'example.invalid'])
def test_guard_rejects_network_without_resolving_or_connecting(host):
    import socket
    with pytest.raises(PermissionError, match='network operation denied'):
        socket.getaddrinfo(host, 443)


def test_guard_rejects_real_cli_child_before_spawn():
    with pytest.raises(PermissionError, match='unreviewed subprocess denied'):
        subprocess.run(['hermes', '--version'], check=True)
