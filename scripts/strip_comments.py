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
from collections.abc import Iterator
from itertools import groupby
from pathlib import Path

DIRECTIVE = re.compile(r"#(!| *(noqa|type: ?ignore|fmt:|ruff:|mypy:|pyright:|pragma|nosec))")
LICENCE = re.compile(r"# *(SPDX-|Copyright)")
SCRIPT_READER = Path(__file__).with_name("strip_comments.cjs")
SCRIPT_SUFFIXES = {".ts", ".tsx", ".js", ".cjs", ".mjs", ".css"}
LEFT_ALONE = re.compile(
    r"(^|/)(_deprecated|process|docs|runs)/|^(harness|tests)/fixtures/|_gen\.py$|\.gen\.ts$"
)
DOCUMENTED = (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)


class Block:
    def __init__(self, owner: ast.AST, field: str, statements: list[ast.stmt]) -> None:
        self._owner = owner
        self._field = field
        self._statements = statements

    @property
    def owner(self) -> ast.AST:
        return self._owner

    @property
    def field(self) -> str:
        return self._field

    @property
    def statements(self) -> list[ast.stmt]:
        return self._statements


class RemovableText:
    def __init__(self, node: ast.stmt, *, fills_its_block: bool) -> None:
        self._node = node
        self._fills_its_block = fills_its_block

    @property
    def node(self) -> ast.stmt:
        return self._node

    @property
    def fills_its_block(self) -> bool:
        return self._fills_its_block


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


def blocks(tree: ast.Module) -> list[Block]:
    return [
        Block(owner, field, statements)
        for owner in ast.walk(tree)
        for field in ("body", "orelse", "finalbody")
        if isinstance(statements := getattr(owner, field, None), list) and statements
    ]


def opens_with_a_kept_text(block: Block) -> bool:
    return (
        block.field == "body"
        and is_text(block.statements[0])
        and isinstance(block.owner, DOCUMENTED)
        and (isinstance(block.owner, ast.Module) or is_program_text(block.owner))
    )


def removable_texts(tree: ast.Module) -> list[RemovableText]:
    found = []
    for block in blocks(tree):
        holds_code = not all(is_text(node) for node in block.statements)
        first_removable = 1 if opens_with_a_kept_text(block) else 0
        found += [
            RemovableText(node, fills_its_block=not holds_code and node is block.statements[0])
            for node in block.statements[first_removable:]
            if is_text(node)
        ]
    return found


def meaning(source: str) -> str:
    tree = ast.parse(source)
    texts = {id(text.node) for text in removable_texts(tree)}
    for block in blocks(tree):
        kept = [node for node in block.statements if id(node) not in texts]
        setattr(block.owner, block.field, kept or [ast.Pass()])
    return ast.dump(tree)


def is_licence(line: str) -> bool:
    return bool(LICENCE.match(line)) or line.startswith("#!")


def comment_runs(lines: list[str], before: int) -> list[list[int]]:
    numbers = range(1, before)
    grouped = groupby(numbers, key=lambda number: lines[number - 1].strip().startswith("#"))
    return [list(run) for are_comments, run in grouped if are_comments]


def opens_with_code(tree: ast.Module) -> bool:
    if not tree.body:
        return False
    first = tree.body[0]
    return not isinstance(first, (ast.Import, ast.ImportFrom)) and not is_text(first)


def top_comment_lines(lines: list[str], tree: ast.Module) -> set[int]:
    first = tree.body[0].lineno if tree.body else len(lines) + 1
    kept: set[int] = set()
    for run in comment_runs(lines, before=first):
        licence = [number for number in run if is_licence(lines[number - 1])]
        is_about_the_code = run[-1] == first - 1 and opens_with_code(tree)
        is_described = any(not LICENCE.match(lines[number - 1]) for number in kept)
        if licence == run or not (is_about_the_code or is_described):
            kept.update(run)
        elif run[0] == 1:
            kept.update(licence)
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


def removable_comments(source: str, kept: set[int]) -> Iterator[tokenize.TokenInfo]:
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type != tokenize.COMMENT or token.start[0] in kept:
            continue
        if not DIRECTIVE.match(token.string):
            yield token


def strip_python(source: str) -> str:
    tree = ast.parse(source)
    lines = source.split("\n")
    kept = top_comment_lines(lines, tree) | script_metadata_lines(lines) | note_lines(lines)
    gone: set[int] = set()
    passed: set[int] = set()
    for text in removable_texts(tree):
        node = text.node
        gone.update(range(node.lineno, (node.end_lineno or node.lineno) + 1))
        if text.fills_its_block:
            gone.discard(node.lineno)
            passed.add(node.lineno)
            lines[node.lineno - 1] = lines[node.lineno - 1][: node.col_offset] + "pass"
    for comment in removable_comments(source, kept):
        number, column = comment.start
        code = comment.line[:column].rstrip()
        if not code:
            gone.add(number)
        elif number not in gone | passed:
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


def chosen_files(names: list[str]) -> list[Path]:
    readable = SCRIPT_SUFFIXES | {".py"}
    return [
        Path(name)
        for name in names
        if not LEFT_ALONE.search(name) and Path(name).suffix in readable
    ]


def strip_each(texts: dict[Path, str]) -> dict[Path, str]:
    done = strip_scripts({p: text for p, text in texts.items() if p.suffix in SCRIPT_SUFFIXES})
    for path, text in texts.items():
        if path.suffix == ".py":
            try:
                done[path] = strip_python(text)
            except (ValueError, SyntaxError) as error:
                raise SystemExit(f"{path}: {error}") from error
    return done


def main(arguments: list[str]) -> int:
    is_checking = arguments[:1] == ["--check"]
    names = arguments[is_checking:] or (tracked_files() if is_checking else [])
    texts = {path: path.read_text(encoding="utf-8") for path in chosen_files(names)}
    done = strip_each(texts)
    changed = [path for path, text in done.items() if text != texts[path]]
    for path in changed:
        if is_checking:
            print(f"{path}: holds a comment below the top of the file")
        else:
            path.write_text(done[path], encoding="utf-8")
    return 1 if is_checking and changed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
