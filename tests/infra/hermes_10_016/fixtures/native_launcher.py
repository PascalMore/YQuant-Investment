"""A fake native launcher fixture.

The real consumer resolves its model call through the installed Hermes
bootstrap: it runs ``hermes --print-runtime-command`` and parses the JSON argv.
This fixture stands in for that launcher and emits the same JSON argv shape,
so the boundary test can exercise the CONSUMER's parsing and argv rewriting
without the production launcher, PM store, bootstrap or model.
"""

from __future__ import annotations

import argparse
import json
import sys

# The bootstrap prefix the consumer partitions on. Mirrors the candidate's
# ``hermes_cli/_launchers.py`` shape: ``<prefix>import hermes_bootstrap; <entry>``.
_PREFIX = "import os, sys, runpy; "
_MARKER = "import hermes_bootstrap; "


def build_argv(python: str, repo_root: str, module: str) -> list[str]:
    """The argv shape the consumer expects: a JSON list with a ``-c`` entry."""
    bootstrap = (
        f"{_PREFIX}os.environ.pop('PYTHONHOME', None); os.environ.pop('PYTHONPATH', None); "
        f"sys.path.insert(0, {json.dumps(repo_root)}); {_MARKER}"
        f"runpy.run_module({json.dumps(module)}, run_name='__main__', alter_sys=True)"
    )
    return [python, "-I", "-c", bootstrap]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Print the fake runtime command as JSON argv.")
    parser.add_argument("--python", default=sys.executable)
    parser.add_argument("--repo-root", default="/fake/install/root")
    parser.add_argument("--module", default="agent.auxiliary_client")
    args = parser.parse_args(argv)
    print(json.dumps(build_argv(args.python, args.repo_root, args.module)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
