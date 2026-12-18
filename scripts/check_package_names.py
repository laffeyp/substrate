"""Checks that nothing in src/substrate imports a name containing daemon, pane or substrate-ui.

Usage:
    uv run python scripts/check_package_names.py

It takes no arguments. It reads every .py file tracked under src/substrate as the git index holds
it, not as the working tree does, prints the file and line of each such import that `BASELINE` does
not list and each `BASELINE` entry that matches no import, and exits 1 when it prints any.
"""

from __future__ import annotations

import ast
import subprocess
import sys
from pathlib import Path

PACKAGE_DIR = "src/substrate"
FORBIDDEN_IN_NAME = ("daemon", "pane", "substrate_ui", "substrate-ui")
BASELINE: frozenset[tuple[str, str]] = frozenset()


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
