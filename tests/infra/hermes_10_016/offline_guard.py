"""Pre-collection fence for the fixed 10-016 offline tests; not an OS sandbox.

Install at import, including in reviewed fixture children. Nothing here grants
permission to repeat a runtime-denied operation.
"""
from __future__ import annotations

import contextlib
import os
from pathlib import Path
import sys

import pytest

PROJECT = Path('/home/pascal/workspace/yquant-investment')
_EVIDENCE = PROJECT / 'data/reports/2026-12-02-hermes-local-patch-merge-assessment/evidence'
CANDIDATE = _EVIDENCE / 'candidate'
CANDIDATE_CORE = CANDIDATE / 'core'
CANDIDATE_PLUGIN_REPO = CANDIDATE / 'feishu'
CANDIDATE_PLUGIN = CANDIDATE_PLUGIN_REPO / 'feishu'
CANDIDATE_VENV = CANDIDATE / 'test-venv'
PRODUCTION_CORE = Path('/home/pascal/workspace/hermes-agent')
REAL_CONSUMER_SOURCES = (
    Path('/home/pascal/.hermes/profiles/yinglong/scripts/jmap_card_action.sh'),
    Path('/home/pascal/workspace/yq-yinglong/skills/knowledge/scripts/wrapper/jmap_card_action.py'),
    Path('/home/pascal/workspace/yq-yinglong/skills/knowledge/scripts/wrapper/jmap_placement_bindings.py'),
    Path('/home/pascal/workspace/yq-yinglong/skills/knowledge/scripts/wrapper/jmap_weekly_review.py'),
)
REAL_STATE = Path('/home/pascal/.hermes')
SCRATCH = Path(os.environ['TMPDIR']).resolve()
INTERPRETER = Path(sys.base_prefix).resolve()
_APPROVED_CHILDREN: set[tuple[str, ...]] = set()
_READ_ONLY_GIT = {'rev-parse', 'rev-list', 'merge-base', 'cat-file', 'diff', 'ls-files', 'ls-tree', 'show-ref', 'status', 'describe', 'log'}


def _under(path: Path, root: Path) -> bool:
    return path == root or root in path.parents


def _check_path(raw, writing: bool = False) -> None:
    if isinstance(raw, int) or raw is None:
        return
    try:
        path = Path(os.fsdecode(raw)).resolve()
    except (TypeError, ValueError):
        return
    if path == Path('/dev/null'):
        return
    if path in REAL_CONSUMER_SOURCES and not writing:
        return
    if _under(path, PRODUCTION_CORE):
        raise PermissionError(f'offline_guard: production source I/O denied: {path}')
    if _under(path, REAL_STATE):
        if _under(path, SCRATCH):
            return
        if not writing and (_under(path, INTERPRETER) or _under(path, CANDIDATE_VENV.resolve())):
            return
        raise PermissionError(f'offline_guard: real profile/state I/O denied: {path}')
    if writing and not any(_under(path, root) for root in (SCRATCH, CANDIDATE / 'rebuild', _EVIDENCE / 'candidate-checks')):
        raise PermissionError(f'offline_guard: non-fixture write denied: {path}')


def _safe_git(argv: list[str]) -> bool:
    if not argv or Path(argv[0]).name != 'git':
        return False
    rest = argv[1:]
    repo = Path.cwd().resolve()
    if len(rest) >= 2 and rest[0] == '-C':
        repo = Path(rest[1]).resolve()
        rest = rest[2:]
    if not rest:
        return False
    if rest[0] == 'tag':
        return repo == CANDIDATE_CORE and rest[1:] in ([], ['--merged', 'HEAD', '--list', 'v[0-9]*'])
    if rest[0] not in _READ_ONLY_GIT:
        return False
    if repo == PRODUCTION_CORE:
        return rest in (['rev-parse', 'HEAD'], ['status', '--porcelain'], ['status', '--short'])
    return repo in (CANDIDATE_CORE, CANDIDATE_PLUGIN_REPO, PROJECT) or _under(repo, SCRATCH)


def _fixture_child(argv: list[str], env) -> bool:
    """Allow only the candidate Python plus one reviewed fixture in this scratch."""
    if len(argv) != 2 or Path(argv[0]).resolve() != Path(sys.executable).resolve():
        return False
    entry = Path(argv[1]).resolve()
    if not _under(entry, SCRATCH) or entry.name not in {'knowledge_handler.py', 'knowledge_handler.sh', 'native_launcher.py'}:
        return False
    child_env = env or {}
    home = Path(child_env.get('HERMES_HOME', '/non-fixture')).resolve()
    return _under(home, SCRATCH) and entry.is_file()


def _audit(event: str, args: tuple) -> None:
    if event == 'open':
        mode, flags = args[1] or '', args[2] or 0
        writing = any(letter in str(mode) for letter in 'wax+') or bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC))
        _check_path(args[0], writing)
    elif event in {'os.remove', 'os.rmdir', 'os.mkdir', 'os.chmod', 'os.rename', 'os.symlink', 'os.link'}:
        _check_path(args[0], True)
        if event in {'os.rename', 'os.symlink', 'os.link'}:
            _check_path(args[1], True)
    elif event in {'socket.getaddrinfo', 'socket.gethostbyname', 'socket.gethostbyaddr', 'socket.bind', 'socket.connect', 'socket.sendto'}:
        raise PermissionError(f'offline_guard: network operation denied: {event}')
    elif event == 'subprocess.Popen':
        argv = [os.fsdecode(item) for item in args[1]] if isinstance(args[1], (list, tuple)) else [str(args[1])]
        if tuple(argv) not in _APPROVED_CHILDREN and not _safe_git(argv) and not _fixture_child(argv, args[3]):
            raise PermissionError(f'offline_guard: unreviewed subprocess denied: {argv[0]}')
    elif event in {'os.system', 'os.exec', 'os.posix_spawn', 'os.spawn'}:
        raise PermissionError(f'offline_guard: unreviewed process entry denied: {event}')
    elif event == 'exec' and Path(args[0].co_filename) in REAL_CONSUMER_SOURCES:
        raise PermissionError('offline_guard: real consumer module execution denied')


@contextlib.contextmanager
def fixture_subprocess(argv):
    """Permit an exact reviewed fixture argv, without affecting child environments."""
    key = tuple(os.fsdecode(item) for item in argv)
    _APPROVED_CHILDREN.add(key)
    try:
        yield
    finally:
        _APPROVED_CHILDREN.discard(key)


# Python audit events cover pathlib/io.open too, before any conftest collection.
sys.addaudithook(_audit)


def pytest_pycollect_makemodule(module_path, parent):
    _check_path(module_path)


_CHECKED_MODULES: dict[str, object] = {}


@pytest.hookimpl(tryfirst=True)
def pytest_pyfunc_call(pyfuncitem):
    # Audit hooks already fence production opens before import. Check newly
    # installed/replaced module objects too, without resolving thousands of
    # unchanged third-party paths before every parameterized test.
    for name, module in tuple(sys.modules.items()):
        if _CHECKED_MODULES.get(name) is module:
            continue
        origin = getattr(module, '__file__', None)
        if origin:
            path = Path(origin).resolve()
            if _under(path, PRODUCTION_CORE) or path in REAL_CONSUMER_SOURCES:
                raise PermissionError(f'offline_guard: forbidden module loaded: {name}')
        _CHECKED_MODULES[name] = module
    return None
