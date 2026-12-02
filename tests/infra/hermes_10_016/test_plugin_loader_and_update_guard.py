"""The candidate plugin must load through the REAL upstream loader, and the
controlled-directory delivery must survive the upstream update/migration paths.

Everything runs against a fixture HOME and the candidate's own dist tree — no
production profile, no PM store, no network, no real install.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from offline_guard import CANDIDATE, CANDIDATE_CORE, CANDIDATE_PLUGIN, CANDIDATE_VENV, fixture_subprocess
import os

DIST = CANDIDATE / "dist" / "feishu"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _tree_digest(root: Path) -> dict[str, str]:
    return {
        str(path.relative_to(root)): _sha256(path)
        for path in sorted(root.rglob("*"))
        if path.is_file() and "__pycache__" not in path.parts
    }


@pytest.fixture
def fixture_home(tmp_path):
    """A fake home whose ``plugins/feishu`` holds the candidate's dist tree."""
    home = tmp_path / "home"
    (home / "plugins").mkdir(parents=True)
    target = home / "plugins" / "feishu"
    shutil.copytree(DIST, target)
    (home / "config.yaml").write_text("plugins:\n  enabled: [feishu]\n", encoding="utf-8")
    return home


# --- The delivery shape --------------------------------------------------------


def test_the_dist_tree_carries_the_manifest_and_the_package():
    assert (DIST / "plugin.yaml").is_file()
    assert (DIST / "pyproject.toml").is_file()
    assert (DIST / "adapter.py").is_file()


def test_the_dist_tree_carries_no_git_and_no_installation_identity():
    """A controlled directory has no Git checkout and no catalog/source sidecar."""
    assert not (DIST / ".git").exists()
    assert not (DIST / ".install-metadata.json").exists()
    assert not list(DIST.rglob(".git"))


def test_the_dist_tree_carries_no_bytecode_or_test_cache():
    offenders = [
        str(path)
        for path in DIST.rglob("*")
        if path.is_file() and ("__pycache__" in path.parts or path.suffix == ".pyc")
    ]
    assert offenders == []


def test_the_dist_tree_matches_the_candidate_package():
    """Every shipped file is byte-identical to the candidate's own package file."""
    for name in ("adapter.py", "adapter_choice_cards.py", "adapter_knowledge.py",
                 "adapter_table_rendering.py", "register.py", "plugin.yaml", "pyproject.toml"):
        assert _sha256(DIST / name) == _sha256(CANDIDATE_PLUGIN / name), name


# --- The real loader -----------------------------------------------------------


def test_the_real_plugin_manager_loads_the_candidate_from_a_fixture_home(fixture_home, monkeypatch):
    """A NEW process runs the real U PluginManager over the fixture home."""
    monkeypatch.setenv("HERMES_HOME", str(fixture_home))
    script = (
        "import json, sys\n"
        "import offline_guard\n"
        "from hermes_cli.plugins import PluginManager\n"
        "manager = PluginManager()\n"
        "manager.discover_and_load()\n"
        "print(json.dumps([p['name'] for p in manager.list_plugins()]))\n"
    )
    env = {
        "PATH": f"{CANDIDATE_VENV / 'bin'}:/usr/bin:/bin",
        "HOME": str(fixture_home),
        "HERMES_HOME": str(fixture_home),
        "LANG": "C.UTF-8",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONPATH": str(CANDIDATE_CORE),
    }
    env['TMPDIR'] = os.environ['TMPDIR']
    env['PYTHONPATH'] += os.pathsep + str(Path(__file__).parent)
    env['HERMES_DISABLE_LAZY_INSTALLS'] = '1'
    env['HERMES_ENABLE_PROJECT_PLUGINS'] = '0'
    argv = [str(CANDIDATE_VENV / 'bin/python'), '-c', script]
    with fixture_subprocess(argv):
        completed = subprocess.run(argv, capture_output=True, text=True, env=env, cwd=str(CANDIDATE_CORE))
    assert completed.returncode == 0, completed.stderr
    names = json.loads(completed.stdout.strip().splitlines()[-1])
    assert "feishu" in names, f"the candidate plugin was not loaded: {names}"


def test_the_core_no_longer_ships_feishu_so_the_plugin_is_active(fixture_home):
    """Upstream dropped the built-in adapter; the plugin must therefore register."""
    from hermes_cli import plugins  # noqa: F401  (the candidate core is importable)

    assert not (CANDIDATE_CORE / "plugins" / "platforms" / "feishu").exists()
    assert not (CANDIDATE_CORE / "tools" / "feishu_doc_tool.py").exists()


def test_exactly_one_feishu_adapter_is_registered(fixture_home, monkeypatch):
    monkeypatch.setenv("HERMES_HOME", str(fixture_home))
    from hermes_cli.plugins import PluginManager

    manager = PluginManager()
    manager.discover_and_load()
    feishu_entries = [p for p in manager.list_plugins() if p["name"] == "feishu"]
    assert len(feishu_entries) == 1, feishu_entries
    assert feishu_entries[0]["error"] is None, feishu_entries[0]["error"]


def test_the_adapter_class_comes_from_the_candidate_tree(fixture_home, monkeypatch):
    monkeypatch.setenv("HERMES_HOME", str(fixture_home))
    from hermes_cli.plugins import PluginManager

    manager = PluginManager()
    manager.discover_and_load()
    module = manager._plugins["feishu"].module
    adapter_path = Path(module.__file__).resolve()
    assert str(adapter_path).startswith(str(fixture_home)), adapter_path


def test_the_manifest_declares_the_five_drive_and_doc_tools(fixture_home, monkeypatch):
    monkeypatch.setenv("HERMES_HOME", str(fixture_home))
    from hermes_cli.plugins import PluginManager

    manager = PluginManager()
    manager.discover_and_load()
    registered = set(manager._plugin_tool_names)
    assert {
        "feishu_doc_read",
        "feishu_drive_list_comments",
        "feishu_drive_list_comment_replies",
        "feishu_drive_reply_comment",
        "feishu_drive_add_comment",
    } <= registered, sorted(registered)


# --- The update / migration protection ----------------------------------------


def _update_refusal(candidate_dir: Path, home: Path) -> str:
    """Run the real upstream update core against a controlled directory."""
    script = (
        "import json, sys\n"
        "from pathlib import Path\n"
        "from hermes_cli.plugins_cmd_update import _pull_plugin_update\n"
        "import offline_guard\n"
        "from hermes_cli.plugins_cmd import PluginOperationError\n"
        "target = Path(sys.argv[1])\n"
        "try:\n"
        "    _pull_plugin_update(target, lambda rec: 'pinned', lambda: 'not git', None)\n"
        "except PluginOperationError as exc:\n"
        "    print(json.dumps({'refused': str(exc)}))\n"
        "else:\n"
        "    print(json.dumps({'refused': None}))\n"
    )
    env = {
        "PATH": f"{CANDIDATE_VENV / 'bin'}:/usr/bin:/bin",
        "HOME": str(home),
        "HERMES_HOME": str(home),
        "LANG": "C.UTF-8",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONPATH": str(CANDIDATE_CORE),
    }
    env['TMPDIR'] = os.environ['TMPDIR']
    env['PYTHONPATH'] += os.pathsep + str(Path(__file__).parent)
    env['HERMES_DISABLE_LAZY_INSTALLS'] = '1'
    env['HERMES_ENABLE_PROJECT_PLUGINS'] = '0'
    argv = [str(CANDIDATE_VENV / 'bin/python'), '-c', script, str(candidate_dir)]
    with fixture_subprocess(argv):
        completed = subprocess.run(argv, capture_output=True, text=True, env=env, cwd=str(CANDIDATE_CORE))
    assert completed.returncode == 0, completed.stderr
    return json.loads(completed.stdout.strip().splitlines()[-1])["refused"]


def test_a_controlled_directory_without_git_or_source_is_refused(fixture_home):
    """The controlled delivery has neither a Git checkout nor a recorded source."""
    before = _tree_digest(fixture_home / "plugins" / "feishu")
    refusal = _update_refusal(fixture_home / "plugins" / "feishu", fixture_home)
    assert refusal, "the update core did not refuse a source-less directory"
    after = _tree_digest(fixture_home / "plugins" / "feishu")
    assert before == after, "the refused update changed the tree"


def test_the_refusal_message_is_the_no_source_one(fixture_home):
    refusal = _update_refusal(fixture_home / "plugins" / "feishu", fixture_home)
    assert "not git" in refusal.lower() or "source" in refusal.lower(), refusal


def test_a_user_placed_tree_counts_as_settled(fixture_home):
    """``default_plugins._settled`` treats the user's own tree as settled."""
    from hermes_cli.default_plugins import _settled

    class _Entry:
        name = "feishu"

    assert _settled(fixture_home, _Entry()) is True


def test_a_user_placed_tree_counts_as_installed_for_good(fixture_home):
    """``left_core_migration._installed_for_good`` skips the migration for it."""
    from hermes_cli.left_core_migration.homes import _installed_for_good

    assert _installed_for_good(fixture_home, "feishu") is True


def test_an_interrupted_install_marker_makes_the_tree_owed(fixture_home):
    """The counter-example: a stale installing marker must NOT read as settled."""
    from hermes_cli.default_plugins import installing_marker, _settled
    from hermes_cli.left_core_migration.homes import _installed_for_good

    (fixture_home / 'config.yaml').write_text('plugins: {}\n')
    marker = installing_marker(fixture_home, "feishu")
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text("", encoding="utf-8")

    class _Entry:
        name = "feishu"

    assert _settled(fixture_home, _Entry()) is False
    assert _installed_for_good(fixture_home, "feishu") is False


def test_a_missing_tree_is_not_installed_for_good(tmp_path):
    from hermes_cli.left_core_migration.homes import _installed_for_good

    assert _installed_for_good(tmp_path, "feishu") is False


def test_the_stale_catalog_row_case_is_recognised_as_a_stop(fixture_home):
    """A recorded catalog row for a tree whose content drifted must STOP, not update."""
    """The catalog row names a source; the controlled tree has none, so the update
    core's own refusal path covers it. This asserts the row does not make the tree
    updateable: the directory identity is still source-less."""
    sidecar = fixture_home / "plugins" / "sidecar.json"
    sidecar.write_text(
        json.dumps({"feishu": {"catalog": {"name": "feishu", "source": "https://example.invalid/feishu"}}}),
        encoding="utf-8",
    )
    refusal = _update_refusal(fixture_home / "plugins" / "feishu", fixture_home)
    assert refusal is not None


def _isolated_operation(home, source):
    """Execute reviewed candidate code in a fresh fixture process with the fence."""
    script = 'import offline_guard\n' + source
    argv = [str(CANDIDATE_VENV / 'bin/python'), '-c', script, str(home)]
    env = {
        'PATH': f'{CANDIDATE_VENV / "bin"}:/usr/bin:/bin', 'HOME': str(home),
        'HERMES_HOME': str(home), 'TMPDIR': os.environ['TMPDIR'], 'LANG': 'C.UTF-8',
        'PYTHONDONTWRITEBYTECODE': '1', 'HERMES_ENABLE_PROJECT_PLUGINS': '0',
        'GIT_NO_LAZY_FETCH': '1', 'GIT_OPTIONAL_LOCKS': '0',
        'PYTHONPATH': str(CANDIDATE_CORE) + os.pathsep + str(Path(__file__).parent),
    }
    with fixture_subprocess(argv):
        result = subprocess.run(argv, env=env, cwd=CANDIDATE_CORE, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr + result.stdout
    return json.loads(result.stdout.strip().splitlines()[-1])


def test_dashboard_actual_update_refuses_source_less_tree_without_mutation(fixture_home):
    before = _tree_digest(fixture_home / 'plugins/feishu')
    outcome = _isolated_operation(fixture_home, '''
import json
from unittest.mock import patch
from hermes_cli import plugins_cmd, plugins_activation, plugins_cmd_catalog
from hermes_cli.plugins_cmd_update import dashboard_update_user_plugin
def forbidden(*args, **kwargs):
    raise AssertionError('update attempted an install, re-pin or activation')
with patch.object(plugins_cmd, '_install_plugin_core', forbidden), patch.object(plugins_activation, 'activate_plugin_now', forbidden), patch.object(plugins_cmd_catalog, 'repin_catalog_plugin', forbidden):
    result = dashboard_update_user_plugin('feishu')
assert result['ok'] is False, result
assert 'not a git checkout' in result['error'], result
print(json.dumps(result))
''')
    assert outcome['ok'] is False
    assert _tree_digest(fixture_home / 'plugins/feishu') == before


def test_actual_default_install_and_migration_leave_existing_user_tree(fixture_home):
    # Let the real lazy-policy path run in this ONE fixture child. Installer
    # callbacks remain hard failures, and the audit fence still blocks network.
    (fixture_home / 'config.yaml').write_text(
        'security:\n  allow_lazy_installs: true\nplugins:\n  enabled: [feishu]\n'
        'platforms:\n  feishu:\n    enabled: true\n_config_version: 1\n')
    before = _tree_digest(fixture_home / 'plugins/feishu')
    outcome = _isolated_operation(fixture_home, '''
import json, sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from hermes_cli import default_plugins as defaults
from hermes_cli.left_core_migration import migrate, rows
home = Path(sys.argv[1])
def forbidden(*args, **kwargs):
    raise AssertionError('existing user tree must not be installed again')
entry = SimpleNamespace(name='feishu')
assert defaults.fetch_policy(home) == 'allowed'
with patch.object(migrate, '_install_into', return_value=forbidden):
    first = defaults.install_defaults(home, entries=[entry], say=lambda text: None)
assert first == {'installed': [], 'owed': []}, first
features = tuple(row for row in rows.LEFT_CORE if row.plugin == 'feishu')
assert features
with patch.object(rows, 'LEFT_CORE', features):
    second = migrate.migrate_home(home, install=forbidden, say=lambda text: None)
assert second == [], second
config = defaults._recorded(home)
assert 'feishu' in config
print(json.dumps({'defaults': first, 'migration': second, 'rows': len(features)}))
''')
    assert outcome['defaults']['installed'] == []
    assert _tree_digest(fixture_home / 'plugins/feishu') == before


def _controlled_tree_ready(target, expected, metadata, owed):
    """The frozen deployment checklist, not a change to upstream updater policy."""
    if not target.is_dir() or metadata or owed:
        return False
    return _tree_digest(target) == expected


@pytest.mark.parametrize('danger', ['catalog', 'owed', 'missing', 'drift'])
def test_deployment_checklist_stops_unsafe_inputs(fixture_home, danger):
    target = fixture_home / 'plugins/feishu'
    expected = _tree_digest(target)
    metadata = {'source': 'https://example.invalid/repo', 'catalog': {'name': 'feishu'}} if danger == 'catalog' else {}
    owed = danger == 'owed'
    if danger == 'missing':
        target = fixture_home / 'plugins/not-present'
    elif danger == 'drift':
        (target / 'adapter.py').write_text('# altered fixture\n')
    assert not _controlled_tree_ready(target, expected, metadata, owed)
