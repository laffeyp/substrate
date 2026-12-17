# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Remove every comment but the one at the top of a file, and check that the code is unchanged.

Kept: the licence lines and the description at the top, instructions to a tool (`noqa`,
`eslint-disable`, `type: ignore`), text the program reads (a click command's help), and a comment
block that opens with `NOTE:`, the Architect's direction for the refactor, kept until a card
removes it.

`strip_comments.py FILE...` rewrites the files. `strip_comments.py --check [FILE...]` names the
files that hold other comments and exits 1; with no file it reads every tracked one. Generated,
frozen and archived files are left alone. TypeScript, JavaScript and CSS files are read by
`strip_comments.cjs`, in a folder whose `node_modules` holds TypeScript and nowhere else.
"""

from __future__ import annotations

import ast
import io
import json
import re
import subprocess
import sys
import tokenize
from pathlib import Path

DIRECTIVE = re.compile(r"#(!| *(noqa|type: ?ignore|fmt:|ruff:|mypy:|pyright:|pragma|nosec))")
LICENCE = re.compile(r"# *(SPDX-|Copyright)")
SCRIPT_READER = Path(__file__).with_name("strip_comments.cjs")
SCRIPT_SUFFIXES = {".ts", ".tsx", ".js", ".cjs", ".mjs", ".css"}
LEFT_ALONE = re.compile(
    r"(^|/)(_deprecated|process|docs|runs)/|^(harness|tests)/fixtures/|_gen\.py$|\.gen\.ts$"
)
DOCUMENTED = (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)


def is_text(node: ast.stmt) -> bool:
    return (
        isinstance(node, ast.Expr)
        and isinstance(node.value, ast.Constant)
        and isinstance(node.value.value, str)
    )


def is_program_text(owner: ast.AST) -> bool:
    decorators = getattr(owner, "decorator_list", [])
    calls = [item.func if isinstance(item, ast.Call) else item for item in decorators]
    return any(
        isinstance(call, ast.Attribute) and call.attr in {"command", "group"} for call in calls
    )


def removable_texts(tree: ast.Module) -> list[tuple[ast.stmt, bool]]:
    found = []
    for owner in ast.walk(tree):
        for field in ("body", "orelse", "finalbody"):
            block = getattr(owner, field, None)
            if not isinstance(block, list):
                continue
            kept = [node for node in block if not is_text(node)]
            for position, node in enumerate(block):
                documents = position == 0 and field == "body" and isinstance(owner, DOCUMENTED)
                if not is_text(node) or (
                    documents and (isinstance(owner, ast.Module) or is_program_text(owner))
                ):
                    continue
                found.append((node, not kept and position == 0))
    return found


def meaning(source: str) -> str:
    tree = ast.parse(source)
    texts = {id(node) for node, _ in removable_texts(tree)}
    for owner in ast.walk(tree):
        for field in ("body", "orelse", "finalbody"):
            block = getattr(owner, field, None)
            if isinstance(block, list) and block:
                kept = [node for node in block if id(node) not in texts]
                setattr(owner, field, kept or [ast.Pass()])
    return ast.dump(tree)


def top_comment_lines(source: str, tree: ast.Module) -> set[int]:
    lines = source.split("\n")
    first = tree.body[0].lineno if tree.body else len(lines) + 1
    kept: set[int] = set()
    run: list[int] = []
    for number in range(1, first + 1):
        line = lines[number - 1].strip() if number <= len(lines) else ""
        if number < first and line.startswith("#"):
            run.append(number)
            continue
        attached = (
            number == first
            and bool(tree.body)
            and not isinstance(tree.body[0], (ast.Import, ast.ImportFrom))
            and not is_text(tree.body[0])
        )
        licence = all(
            LICENCE.match(lines[held - 1]) or lines[held - 1].startswith("#!") for held in run
        )
        described = any(not LICENCE.match(lines[held - 1]) for held in kept)
        if run and (licence or not (attached or described)):
            kept.update(run)
        elif run and 1 in run:
            kept.update(
                held
                for held in run
                if LICENCE.match(lines[held - 1]) or lines[held - 1].startswith("#!")
            )
        run = []
    return kept


def script_metadata_lines(lines: list[str]) -> set[int]:
    inside, found = False, set()
    for number, line in enumerate(lines, 1):
        if line.startswith("# ///"):
            found.add(number)
            inside = not inside
        elif inside:
            found.add(number)
    return found


def note_lines(lines: list[str]) -> set[int]:
    found: set[int] = set()
    inside = False
    for number, line in enumerate(lines, 1):
        text = line.strip()
        inside = text.startswith("# NOTE:") or (inside and text.startswith("#"))
        if inside:
            found.add(number)
    return found


def strip_python(source: str) -> str:
    tree = ast.parse(source)
    lines = source.split("\n")
    kept = top_comment_lines(source, tree) | script_metadata_lines(lines) | note_lines(lines)
    gone: set[int] = set()
    for node, alone in removable_texts(tree):
        last = node.end_lineno or node.lineno
        gone.update(range(node.lineno, last + 1))
        if alone:
            gone.discard(node.lineno)
            lines[node.lineno - 1] = lines[node.lineno - 1][: node.col_offset] + "pass"
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        number, column = token.start
        if token.type != tokenize.COMMENT or number in kept or DIRECTIVE.match(token.string):
            continue
        code = token.line[:column].rstrip()
        if not code.strip():
            gone.add(number)
        elif number not in gone and not lines[number - 1].strip() == "pass":
            lines[number - 1] = code
    stripped = "\n".join(line for number, line in enumerate(lines, 1) if number not in gone)
    if meaning(stripped) != meaning(source):
        raise ValueError("removing the comments would change the code")
    return stripped


def strip_scripts(texts: dict[Path, str]) -> dict[Path, str]:
    if not texts or not Path("node_modules/typescript").exists():
        return {}
    given = [{"name": str(path), "text": text} for path, text in texts.items()]
    result = subprocess.run(
        ["node", str(SCRIPT_READER)], input=json.dumps(given), capture_output=True, text=True
    )
    if result.returncode:
        raise SystemExit(result.stderr)
    return dict(zip(texts, json.loads(result.stdout), strict=True))


def tracked_files() -> list[str]:
    listed = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True)
    return listed.stdout.splitlines()


def main(arguments: list[str]) -> int:
    checking = arguments[:1] == ["--check"]
    names = arguments[checking:] or (tracked_files() if checking else [])
    paths = [
        Path(name)
        for name in names
        if not LEFT_ALONE.search(name) and Path(name).suffix in SCRIPT_SUFFIXES | {".py"}
    ]
    texts = {path: path.read_text(encoding="utf-8") for path in paths}
    done = strip_scripts({p: t for p, t in texts.items() if p.suffix in SCRIPT_SUFFIXES})
    for path, text in texts.items():
        if path.suffix == ".py":
            try:
                done[path] = strip_python(text)
            except (ValueError, SyntaxError) as error:
                raise SystemExit(f"{path}: {error}") from error
    changed = [path for path, text in done.items() if text != texts[path]]
    for path in changed:
        if checking:
            print(f"{path}: holds a comment below the top of the file")
        else:
            path.write_text(done[path], encoding="utf-8")
    return 1 if checking and changed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
