"""The real consumers' boundary, extracted from their SOURCES (Design §3.6).

The three §3.6 sources are READ-ONLY and are never imported: their module level
must not run, so every symbol used here is extracted by AST into a minimal
namespace and executed in isolation.

What is proven here is a *boundary*, not a business E2E: the flat callback field
vocabulary, the closed action map, the native router's argv protocol and the
candidate's own ``_launchers.runtime_command`` compatibility with that protocol.
"""

from __future__ import annotations

import ast
import hashlib
import json
import subprocess
import sys
import types
from pathlib import Path
from typing import Any, Mapping, Optional

import pytest

from offline_guard import CANDIDATE_CORE, CANDIDATE_VENV, REAL_CONSUMER_SOURCES, fixture_subprocess

SHIM = Path("/home/pascal/.hermes/profiles/yinglong/scripts/jmap_card_action.sh")
WRAPPER_DIR = Path("/home/pascal/workspace/yq-yinglong/skills/knowledge/scripts/wrapper")
CARD_ACTION_PY = WRAPPER_DIR / "jmap_card_action.py"
PLACEMENT_PY = WRAPPER_DIR / "jmap_placement_bindings.py"
WEEKLY_REVIEW_PY = WRAPPER_DIR / "jmap_weekly_review.py"

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _parse(path: Path) -> ast.Module:
    return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def _module_constants(tree: ast.Module, names: set[str]) -> dict[str, Any]:
    """The module-level constants named *names*, evaluated in isolation.

    Only literal values are accepted; a ``frozenset({...})`` call is unwrapped
    to its set literal, and anything else is a refusal rather than an ``eval``.
    """
    found: dict[str, Any] = {}
    for node in tree.body:
        if not isinstance(node, (ast.Assign, ast.AnnAssign)):
            continue
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        for target in targets:
            if isinstance(target, ast.Name) and target.id in names:
                found[target.id] = _literal(node.value)
    return found


def _literal(node: ast.expr) -> Any:
    """A literal value, unwrapping a ``frozenset``/``set`` of literals."""
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in {"frozenset", "set"}
        and not node.keywords
        and len(node.args) == 1
    ):
        return frozenset(_literal(arg) for arg in node.args[0].elts)
    return ast.literal_eval(node)


def _module_functions(tree: ast.Module, names: set[str]) -> dict[str, ast.FunctionDef]:
    found: dict[str, ast.FunctionDef] = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            found[node.name] = node
    return found


def _compile_functions(source: Path, names: set[str], namespace: dict[str, Any]) -> dict[str, Any]:
    """Compile the named module-level functions into *namespace* and return them."""
    tree = _parse(source)
    functions = _module_functions(tree, names)
    missing = names - set(functions)
    assert not missing, f"{source.name} does not define {sorted(missing)}"
    module = ast.Module(body=list(functions.values()), type_ignores=[])
    code = compile(module, filename=f"<restricted-consumer:{source.name}:{','.join(sorted(names))}>", mode="exec")
    exec(code, namespace)
    return namespace


# --- The shim is a Python shim, not a shell script -----------------------------


def test_the_consumer_entry_point_is_a_python_shim_not_a_shell_script():
    """The real entry point keeps the file as Python; the adapter dispatches by content."""
    text = SHIM.read_text(encoding="utf-8")
    first_line = text.splitlines()[0]
    assert first_line.startswith("#!"), "the shim carries no interpreter line"
    assert "python" in first_line, f"the shim is not a Python entry point: {first_line}"
    assert not first_line.endswith(("bash", "sh")), f"the shim is a shell script: {first_line}"
    assert "runpy.run_path" in text
    assert "import runpy" in text
    # The venv re-exec keeps the file Python.
    assert "os.execvp(" in text


def test_the_consumer_sources_are_present_and_recorded():
    for source in REAL_CONSUMER_SOURCES:
        assert source.is_file(), source


# --- The flat callback vocabulary ----------------------------------------------


@pytest.fixture(scope="module")
def wrapper_namespace():
    """The weekly-review wrapper's closed vocabulary, extracted from its source."""
    tree = _parse(WEEKLY_REVIEW_PY)
    constants = _module_constants(tree, {"_ACTION_MAP", "_CALLBACK_VALUE_FIELDS"})
    assert "_ACTION_MAP" in constants
    namespace: dict[str, Any] = {
        "Mapping": Mapping,
        "Any": Any,
        "Optional": Optional,
        "frozenset": frozenset,
    }
    namespace.update(constants)
    _compile_functions(WEEKLY_REVIEW_PY, {"map_action_name", "extract_v2_callback_payload"}, namespace)
    return namespace


def test_the_closed_action_map_is_the_four_action_vocabulary(wrapper_namespace):
    assert wrapper_namespace["_ACTION_MAP"] == {
        "detail": "detail",
        "defer": "next",
        "suggest_placement": "promote_and_merge",
        "reject": "reject",
    }


def test_the_callback_value_fields_are_the_closed_three_key_set(wrapper_namespace):
    assert wrapper_namespace["_CALLBACK_VALUE_FIELDS"] == frozenset(
        {"knowledge_action", "action", "card_id"}
    )


@pytest.mark.parametrize(
    "knowledge_action,action,expected",
    [
        ("detail", "detail", {"action": "detail", "card_id": "c1"}),
        ("defer", "next", {"action": "next", "card_id": "c1"}),
        ("suggest_placement", "promote_and_merge", {"action": "promote_and_merge", "card_id": "c1"}),
        ("reject", "reject", {"action": "reject", "card_id": "c1"}),
    ],
)
def test_a_well_formed_callback_projects_to_the_closed_pair(
    wrapper_namespace, knowledge_action, action, expected
):
    projected = wrapper_namespace["extract_v2_callback_payload"](
        {"knowledge_action": knowledge_action, "action": action, "card_id": "c1"}
    )
    assert projected == expected


@pytest.mark.parametrize(
    "value",
    [
        {"knowledge_action": "detail", "action": "detail"},  # missing card_id
        {"knowledge_action": "detail", "action": "detail", "card_id": ""},  # blank card_id
        {"knowledge_action": "detail", "action": "next", "card_id": "c1"},  # mismatched action
        {"knowledge_action": "unknown", "action": "unknown", "card_id": "c1"},  # unknown action
        {"knowledge_action": "", "action": "detail", "card_id": "c1"},  # empty action
        {"knowledge_action": "detail", "action": "detail", "card_id": "c1", "extra": "x"},  # extra key
    ],
)
def test_a_malformed_callback_fails_closed(wrapper_namespace, value):
    with pytest.raises(ValueError):
        wrapper_namespace["extract_v2_callback_payload"](value)


# --- The adapter's flat projection ---------------------------------------------



@pytest.fixture(scope="module")
def flat_projector(wrapper_namespace):
    """``_project_flat_callback`` from the card-action wrapper, extracted from source.

    The wrapper's own module-level code is not executed: only the named function
    is compiled, with the real ``map_action_name`` semantics supplied as a
    dependency.
    """
    tree = _parse(CARD_ACTION_PY)
    constants = _module_constants(tree, {"_FLAT_CALLBACK_FIELDS", "_FLAT_TRANSPORT_FIELDS"})
    wrapper_module = types.SimpleNamespace(map_action_name=wrapper_namespace['map_action_name'])
    namespace: dict[str, Any] = {
        "Mapping": Mapping,
        "Any": Any,
        "Optional": Optional,
        "_wrapper_module": lambda: wrapper_module,
    }
    namespace.update(constants)
    _compile_functions(CARD_ACTION_PY, {"_project_flat_callback"}, namespace)
    return namespace["_project_flat_callback"]



def test_the_adapter_flat_callback_projects_to_the_closed_pair(flat_projector):
    projected = flat_projector(
        {"knowledge_action": "detail", "action": "detail", "card_id": "c1",
         "actor": "ou_1", "chat_id": "oc_1", "message_id": "om_1"}
    )
    assert projected == {"action": "detail", "card_id": "c1"}


def test_the_transport_keys_never_enter_the_closed_pair(flat_projector):
    """The transport keys are metadata; they never satisfy a missing core key."""
    assert flat_projector(
        {"knowledge_action": "detail", "action": "detail", "card_id": "c1", "actor": "ou_1"}
    ) == {"action": "detail", "card_id": "c1"}
    # Without the core keys the transport keys alone are not a callback.
    assert flat_projector({"actor": "ou_1", "chat_id": "oc_1"}) is None


@pytest.mark.parametrize(
    "payload",
    [
        {"knowledge_action": "detail", "action": "detail"},  # no card_id
        {"knowledge_action": "detail", "action": "next", "card_id": "c1"},  # mismatch
        {"knowledge_action": "bogus", "action": "bogus", "card_id": "c1"},  # unknown action
        {"knowledge_action": "detail", "action": "detail", "card_id": "c1", "user_id": "u"},  # extra key
        {"knowledge_action": "detail", "action": "detail", "card_id": "c1", "owner": "x"},  # extra key
    ],
)
def test_a_malformed_flat_callback_fails_closed(flat_projector, payload):
    assert flat_projector(payload) is None


# --- The native router's argv protocol -----------------------------------------


@pytest.fixture(scope="module")
def native_router():
    """``_native_host_router`` from the placement bindings, extracted from source."""
    tree = _parse(PLACEMENT_PY)
    constants = _module_constants(tree, {"_NATIVE_ROUTER_CODE", "_ROUTER_CALL_TIMEOUT_SECONDS"})
    namespace: dict[str, Any] = {
        "Any": Any,
        "os": __import__("os"),
        "json": json,
        "shutil": __import__("shutil"),
        "subprocess": subprocess,
        "Path": Path,
        "SimpleNamespace": types.SimpleNamespace,
        "_CARRIER_STATE_ROOT": "/nonexistent/carrier/state",
    }
    namespace.update(constants)
    _compile_functions(PLACEMENT_PY, {"_native_host_router", "_extract_content"}, namespace)
    return namespace


def test_the_native_router_code_keeps_the_model_call_shape(native_router):
    code = native_router["_NATIVE_ROUTER_CODE"]
    assert "from agent.auxiliary_client import call_llm" in code
    assert "json.load(sys.stdin)" in code


def test_the_native_router_refuses_a_missing_launcher(native_router, monkeypatch):
    monkeypatch.setattr(native_router["shutil"], "which", lambda name: None)
    with pytest.raises(RuntimeError, match="native_router_unavailable"):
        native_router["_native_host_router"]([{"role": "user", "content": "hi"}])


def test_the_native_router_refuses_a_launcher_without_the_bootstrap_marker(native_router, monkeypatch, tmp_path):
    """A launcher that returns an argv without the marker is a refusal, not a call."""
    launcher = tmp_path / "hermes"
    launcher.write_text("#!/bin/sh\nprintf '[]\\n'\n", encoding="utf-8")
    launcher.chmod(0o755)
    monkeypatch.setattr(native_router["shutil"], "which", lambda name: str(launcher))
    monkeypatch.setattr(native_router['subprocess'], 'run', lambda *args, **kwargs:
                        types.SimpleNamespace(stdout='[]', stderr='', returncode=0))
    with pytest.raises(RuntimeError, match="native_router_bootstrap_invalid"):
        native_router["_native_host_router"]([{"role": "user", "content": "hi"}])


def test_the_native_router_refuses_a_launcher_without_the_c_flag(native_router, monkeypatch, tmp_path):
    launcher = tmp_path / "hermes"
    launcher.write_text("#!/bin/sh\nprintf '[\"python\"]\\n'\n", encoding="utf-8")
    launcher.chmod(0o755)
    monkeypatch.setattr(native_router["shutil"], "which", lambda name: str(launcher))
    monkeypatch.setattr(native_router['subprocess'], 'run', lambda *args, **kwargs:
                        types.SimpleNamespace(stdout='["python"]', stderr='', returncode=0))
    with pytest.raises(RuntimeError, match="native_router_bootstrap_invalid"):
        native_router["_native_host_router"]([{"role": "user", "content": "hi"}])


def test_the_native_router_rewrites_the_entry_point_and_keeps_the_prefix(
    native_router, monkeypatch, tmp_path
):
    """The router replaces only the entry point; the prefix and marker stay."""
    fake_root = tmp_path / "install"
    fake_root.mkdir()
    recorded = {}

    def _fake_run(argv, **kwargs):
        if argv[0].endswith("hermes"):
            # The launcher resolution step: the candidate's argv shape.
            bootstrap = (
                "import os, sys, runpy; "
                "os.environ.pop('PYTHONHOME', None); os.environ.pop('PYTHONPATH', None); "
                f"sys.path.insert(0, {json.dumps(str(fake_root))}); "
                "import hermes_bootstrap; "
                "runpy.run_module('agent.auxiliary_client', run_name='__main__', alter_sys=True)"
            )
            recorded["launcher_argv"] = list(argv)
            return types.SimpleNamespace(stdout=json.dumps([sys.executable, "-I", "-c", bootstrap]),
                                         stderr="", returncode=0)
        recorded["argv"] = list(argv)
        recorded["env"] = kwargs.get("env")
        return types.SimpleNamespace(stdout=json.dumps({"content": "answer"}), stderr="", returncode=0)

    launcher = tmp_path / "hermes"
    launcher.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    launcher.chmod(0o755)
    monkeypatch.setattr(native_router["shutil"], "which", lambda name: str(launcher))
    monkeypatch.setattr(native_router["subprocess"], "run", _fake_run)

    answer = native_router["_native_host_router"]([{"role": "user", "content": "hi"}])
    assert answer == "answer"

    # The launcher is asked for the runtime command, not run as a model call.
    assert recorded["launcher_argv"] == [
        str(launcher), "--print-runtime-command", "--module", "agent.auxiliary_client",
    ]

    argv = recorded["argv"]
    assert "-B" in argv
    code_index = argv.index("-c") + 1
    code = argv[code_index]
    assert "import hermes_bootstrap; " in code
    assert native_router["_NATIVE_ROUTER_CODE"] in code
    # The parent environment is copied, and the carrier's home is bound for the child.
    assert recorded["env"]["HERMES_HOME"]


# --- The candidate's own launcher must satisfy that protocol --------------------


def test_the_candidate_launcher_generates_the_protocol_the_consumer_needs(tmp_path):
    """The candidate's real ``runtime_command`` output parses in the consumer's shape."""
    from hermes_cli._launchers import runtime_command

    fake_root = tmp_path / "install"
    fake_root.mkdir()
    argv = runtime_command(fake_root, module="agent.auxiliary_client", python=sys.executable)
    assert argv[1] == "-I"
    assert "-c" in argv
    code = argv[argv.index("-c") + 1]
    prefix, marker, _entry = code.partition("import hermes_bootstrap; ")
    assert marker, "the candidate's bootstrap marker is missing"
    assert prefix


def test_the_candidate_launcher_clears_the_ambient_python_environment(tmp_path):
    from hermes_cli._launchers import runtime_command

    fake_root = tmp_path / "install"
    fake_root.mkdir()
    argv = runtime_command(fake_root, python=sys.executable)
    code = argv[argv.index("-c") + 1]
    assert "os.environ.pop('PYTHONPATH', None)" in code
    assert "os.environ.pop('PYTHONHOME', None)" in code
    assert "os.environ.pop('VIRTUAL_ENV', None)" in code


def test_the_candidate_launcher_argv_runs_the_stub_bootstrap_and_model(tmp_path):
    """The generated argv really starts the stub modules from the FAKE install root.

    The fake root carries only stub ``hermes_bootstrap`` and
    ``agent.auxiliary_client`` modules, so the real PM, bootstrap and model are
    never loaded. The candidate's own launcher produces the argv.
    """
    from hermes_cli._launchers import runtime_command

    fake_root = tmp_path / "install"
    (fake_root / "agent").mkdir(parents=True)
    (fake_root / "hermes_bootstrap.py").write_text(
        "import os, sys\n"
        "sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\n",
        encoding="utf-8",
    )
    (fake_root / "agent" / "__init__.py").write_text("", encoding="utf-8")
    (fake_root / "agent" / "auxiliary_client.py").write_text(
        "import json, sys\n"
        "def call_llm(messages=None, timeout=None):\n"

        "    class _Message:\n"
        "        content = 'stub:' + str(len(messages or []))\n"
        "    class _Choice:\n"
        "        message = _Message()\n"
        "    class _Response:\n"
        "        choices = [_Choice()]\n"
        "    return _Response()\n",
        encoding="utf-8",
    )

    argv = runtime_command(fake_root, module="agent.auxiliary_client", python=sys.executable)
    code = argv[argv.index("-c") + 1]
    # Replace the entry point with the consumer's own fixed router source.
    prefix, marker, _entry = code.partition("import hermes_bootstrap; ")
    router = (
        "import json; import sys; "
        "request = json.load(sys.stdin); "
        "from agent.auxiliary_client import call_llm; "
        "response = call_llm(messages=request['messages'], timeout=request['timeout']); "
        "print(json.dumps({'content': response.choices[0].message.content}, ensure_ascii=False))"
    )
    argv[argv.index("-c") + 1] = prefix + marker + router
    argv.insert(1, "-B")

    with fixture_subprocess(argv):
        completed = subprocess.run(
            argv,
            input=json.dumps({"messages": [{"role": "user", "content": "hi"}], "timeout": 5}),
            capture_output=True, text=True, timeout=30,
            env={"PATH": f"{CANDIDATE_VENV / 'bin'}:/usr/bin:/bin", "HOME": str(tmp_path),
                 "LANG": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1"},
        )
    assert completed.returncode == 0, completed.stderr
    payload = json.loads(completed.stdout.strip().splitlines()[-1])
    assert payload["content"].startswith("stub:")


def test_the_fixture_launcher_emits_the_same_argv_shape(tmp_path):
    """The fixture launcher used by the boundary test matches the protocol."""
    launcher = FIXTURES / "native_launcher.py"
    argv = [str(CANDIDATE_VENV / 'bin/python'), str(launcher),
            '--python', sys.executable, '--repo-root', str(tmp_path)]
    with fixture_subprocess(argv):
        completed = subprocess.run(argv, capture_output=True, text=True, check=True)
    argv = json.loads(completed.stdout.strip().splitlines()[-1])
    assert isinstance(argv, list) and argv
    assert "-c" in argv
    code = argv[argv.index("-c") + 1]
    assert "import hermes_bootstrap; " in code


# --- The consumer-boundary record ----------------------------------------------


def test_the_consumer_boundary_record_pins_the_source_hashes():
    """The boundary record names the exact sources this test read."""
    record = Path(
        "/home/pascal/workspace/yquant-investment/data/reports/2026-12-02-hermes-local-patch-merge-assessment"
        "/evidence/candidate-consumer-boundary.json"
    )
    assert record.is_file(), "the consumer boundary record is missing"
    import json as _json

    data = _json.loads(record.read_text(encoding="utf-8"))
    hashes = {entry["path"]: entry["sha256"] for entry in data["sources"]}
    for source in REAL_CONSUMER_SOURCES:
        assert str(source) in hashes, source
        assert hashes[str(source)] == _sha256(source), source


def test_native_router_a_b_a_uses_real_generated_argv_and_stub_model(native_router, tmp_path, monkeypatch):
    """Real consumer parser/router -> U launcher argv -> only fake bootstrap/model.

    Each call resolves the fake launcher anew; the real router is not mocked.
    This is a boundary fixture, never the real project handler or model.
    """
    from hermes_cli._launchers import runtime_command
    import os
    real_run = subprocess.run
    installations = {}
    for owner in ('A', 'B'):
        root = tmp_path / owner / 'install'
        (root / 'agent').mkdir(parents=True)
        (root / 'hermes_bootstrap.py').write_text('')
        (root / 'agent/__init__.py').write_text('')
        (root / 'agent/auxiliary_client.py').write_text(
            'import json, os\n'
            'from types import SimpleNamespace as N\n'
            'def call_llm(messages=None, timeout=None):\n'
            "    value = json.dumps({'owner': os.environ['HERMES_HOME'], 'model_file': __file__, 'messages': messages})\n"
            '    return N(choices=[N(message=N(content=value))])\n')
        installations[owner] = root
    active = {}
    resolutions = []
    monkeypatch.setattr(native_router['shutil'], 'which', lambda name: str(tmp_path / 'hermes'))

    def transport(argv, **kwargs):
        if argv[0] == str(tmp_path / 'hermes'):
            resolutions.append(tuple(argv))
            generated = runtime_command(installations[active['owner']], module='agent.auxiliary_client', python=sys.executable)
            return types.SimpleNamespace(stdout=json.dumps(generated), stderr='', returncode=0)
        with fixture_subprocess(argv):
            return real_run(argv, **kwargs)

    monkeypatch.setattr(native_router['subprocess'], 'run', transport)
    before = dict(os.environ)
    for owner in ('A', 'B', 'A'):
        active['owner'] = owner
        home = tmp_path / owner
        native_router['_CARRIER_STATE_ROOT'] = home / 'state/carrier'
        result = json.loads(native_router['_native_host_router']([{'role': 'user', 'content': owner}]))
        assert result['owner'] == str(home)
        assert Path(result['model_file']).is_relative_to(installations[owner])
        assert result['messages'] == [{'role': 'user', 'content': owner}]
    assert len(resolutions) == 3
    assert dict(os.environ) == before


@pytest.mark.parametrize('failure', ['bad-json', 'timeout', 'bad-list', 'missing-marker'])
def test_native_launcher_resolution_failures_do_not_call_model(native_router, monkeypatch, tmp_path, failure):
    launcher = str(tmp_path / 'hermes')
    monkeypatch.setattr(native_router['shutil'], 'which', lambda name: launcher)
    calls = []

    def transport(argv, **kwargs):
        calls.append(argv)
        assert argv[0] == launcher, 'invalid launcher input reached model execution'
        if failure == 'timeout':
            raise subprocess.TimeoutExpired(argv, 3)
        value = {'bad-json': '{', 'bad-list': '{}', 'missing-marker': '["python", "-c", "pass"]'}[failure]
        return types.SimpleNamespace(stdout=value, stderr='', returncode=0)

    monkeypatch.setattr(native_router['subprocess'], 'run', transport)
    expected = TimeoutError if failure == 'timeout' else (json.JSONDecodeError if failure == 'bad-json' else RuntimeError)
    with pytest.raises(expected):
        native_router['_native_host_router']([{'role': 'user', 'content': 'fixture'}])
    assert len(calls) == 1
