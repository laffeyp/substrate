"""Plan section 7: nothing in src/substrate imports a name containing daemon, pane or substrate-ui.

import-linter cannot say this: its wildcards replace a whole module name, and `foo*` is not a
valid expression (import-linter 2.11, docs/contract_types/index.md, "Wildcards"). So the rule is
this script, which parses every tracked .py file under src/substrate (listed by `git ls-files`,
read from the index with `git show :<path>`, never from the working tree) and reports each import
whose dotted name has a part containing one of the names.
`from pkg import name` counts as an import of `pkg.name` when `pkg.name` is a tracked module.

BASELINE holds the imports that exist today, each by file and imported module: the CLI's
daemon client, `cli/_daemon.py`, and the four files that reach it, plus `cli/chat.py` and
`cli/__init__.py` (its command-module import list) reaching `cli/daemon.py`. The baseline
empties when B17 moves the program's verbs out. An entry that no longer matches an import fails
the check, so the baseline can only shrink.

Usage: check_package_names.py   (exit 1 and print file:line for each import not in the baseline)
"""

from __future__ import annotations

import ast
import subprocess
import sys
from pathlib import Path

PACKAGE_DIR = "src/substrate"
FORBIDDEN_IN_NAME = ("daemon", "pane", "substrate_ui", "substrate-ui")
BASELINE = frozenset(
    {
        ("src/substrate/cli/builder.py", "substrate.cli._daemon"),
        ("src/substrate/cli/chat.py", "substrate.cli._daemon"),
        ("src/substrate/cli/__init__.py", "substrate.cli.daemon"),
        ("src/substrate/cli/chat.py", "substrate.cli.daemon"),
        ("src/substrate/cli/daemon.py", "substrate.cli._daemon"),
        ("src/substrate/cli/session.py", "substrate.cli._daemon"),
    }
)


def _run_git(*arguments: str) -> str:
    return subprocess.run(
        ["git", *arguments], check=True, capture_output=True, encoding="utf-8"
    ).stdout


def _indexed_source(root: str, name: str) -> str:
    return _run_git("-C", root, "show", f":{name}")


def _module_name(path: str) -> str:
    parts = Path(path).with_suffix("").parts[1:]
    return ".".join(parts[:-1] if parts[-1] == "__init__" else parts)


def _imported_modules(tree: ast.AST, path: str, known: frozenset[str]) -> list[tuple[int, str]]:
    own = _module_name(path)
    package = own.split(".") if path.endswith("__init__.py") else own.split(".")[:-1]
    found: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.extend((node.lineno, alias.name) for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            anchor = package[: len(package) - (node.level - 1)] if node.level else []
            base = ".".join([*anchor, *(node.module.split(".") if node.module else [])])
            found.append((node.lineno, base))
            for alias in node.names:
                if f"{base}.{alias.name}" in known:
                    found.append((node.lineno, f"{base}.{alias.name}"))
    return found


def _has_forbidden_part(dotted: str) -> bool:
    return any(bad in part.lower() for part in dotted.split(".") for bad in FORBIDDEN_IN_NAME)


def main() -> int:
    root = _run_git("rev-parse", "--show-toplevel").strip()
    tracked = [
        name
        for name in _run_git("-C", root, "ls-files", "-z", "--", PACKAGE_DIR).split("\0")
        if name.endswith(".py")
    ]
    if not tracked:
        print(f"check_package_names: no tracked .py file under {PACKAGE_DIR}")
        return 1
    known = frozenset(_module_name(name) for name in tracked)
    seen: set[tuple[str, str]] = set()
    failures: list[str] = []
    for name in tracked:
        source = _indexed_source(root, name)
        for lineno, dotted in _imported_modules(ast.parse(source, name), name, known):
            if not _has_forbidden_part(dotted):
                continue
            seen.add((name, dotted))
            if (name, dotted) not in BASELINE:
                failures.append(f"{name}:{lineno}: imports {dotted}")
    failures.extend(
        f"BASELINE entry matches no import: {name} -> {dotted}"
        for name, dotted in sorted(BASELINE - seen)
    )
    for line in failures:
        print(line)
    if failures:
        print(
            "  ^^ nothing in src/substrate imports a name containing daemon, pane or substrate-ui."
        )
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
