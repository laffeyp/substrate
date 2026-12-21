"""Checks that nothing in src imports a name containing daemon, pane or substrate-ui.

Usage:
    uv run python scripts/check_package_names.py

It takes no arguments. It reads every .py file tracked under src as the git index holds it, not as
the working tree does, prints the file and line of each such import that `BASELINE` does not list
and each `BASELINE` entry that matches no import, and exits 1 when it prints any.
"""

from __future__ import annotations

import ast
import subprocess
import sys
from pathlib import Path

PACKAGE_DIR = "src"
FORBIDDEN_IN_NAME = ("daemon", "pane", "substrate_ui", "substrate-ui")
BASELINE: frozenset[tuple[str, str]] = frozenset()


class ForbiddenImport:
    def __init__(self, path: str, line: int, module: str) -> None:
        self._path = path
        self._line = line
        self._module = module

    @property
    def path(self) -> str:
        return self._path

    @property
    def line(self) -> int:
        return self._line

    @property
    def module(self) -> str:
        return self._module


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


def _tracked_modules(root: str) -> list[str]:
    listed = _run_git("-C", root, "ls-files", "-z", "--", PACKAGE_DIR)
    return [path for path in listed.split("\0") if path.endswith(".py")]


def _forbidden_imports(root: str, paths: list[str]) -> list[ForbiddenImport]:
    known = frozenset(_module_name(path) for path in paths)
    return [
        ForbiddenImport(path, line, module)
        for path in paths
        for line, module in _imported_modules(
            ast.parse(_indexed_source(root, path), path), path, known
        )
        if _has_forbidden_part(module)
    ]


def _problems(found: list[ForbiddenImport]) -> list[str]:
    seen = {(each.path, each.module) for each in found}
    return [
        *(
            f"{each.path}:{each.line}: imports {each.module}"
            for each in found
            if (each.path, each.module) not in BASELINE
        ),
        *(
            f"BASELINE entry matches no import: {path} -> {module}"
            for path, module in sorted(BASELINE - seen)
        ),
    ]


def main() -> int:
    root = _run_git("rev-parse", "--show-toplevel").strip()
    paths = _tracked_modules(root)
    if not paths:
        print(f"check_package_names: no tracked .py file under {PACKAGE_DIR}")
        return 1
    problems = _problems(_forbidden_imports(root, paths))
    if not problems:
        return 0
    for problem in problems:
        print(problem)
    print("  ^^ nothing in src imports a name containing daemon, pane or substrate-ui.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
