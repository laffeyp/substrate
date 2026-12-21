# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Wrap comments and docstrings at 100 columns, in place.

`ruff format` and Prettier wrap code and leave comments as they are. This wraps the long ones, in
Python (the lines ruff's W505 reports) and in TypeScript: the words past the limit move to the next
line of the same paragraph, or to a new line when the paragraph ends there. A long comment after
TypeScript code moves to the line above it. No word changes and no other line moves. Strings that
are not docstrings are data and are never touched.

Run by `scripts/format_staged.sh` from both repositories' commit hooks; by hand,
`uv run python scripts/wrap_comments.py <files or folders>`. TypeScript files are named one by one,
from the folder whose `node_modules` holds TypeScript.
"""

from __future__ import annotations

import ast
import io
import json
import re
import subprocess
import sys
import tokenize
import unicodedata
from collections.abc import Iterable
from pathlib import Path

from msgspec import Struct, convert, field

LIMIT = 100
LIST_MARKER = re.compile(r"([-*+•←→]|\d+[.)]|\([a-z0-9]{1,3}\)) +")
ALIGNED_COLUMN = re.compile(r"\S {2,}(?=\S)")
DIRECTIVE = re.compile(r"#(!| *(noqa|type:|fmt:|ruff:|mypy:|pragma|SPDX|Copyright|///))")
VERBATIM = re.compile(r"```|>>> |\.\.\. |\|")
PYTHON_LEAD = re.compile(r" *#:? *")
LINE_LEAD = re.compile(r" *///? *")
BLOCK_LEAD = re.compile(r" *(\{?/\*\*?|\*(?!/))? *")
SPACES = re.compile(r" *")
TYPESCRIPT_DIRECTIVE = re.compile(
    r"(//|/\*\*?) *(eslint-(disable|enable)|@ts-|@vite|prettier-|SPDX|Copyright|#region|#endregion|<reference|c8 |v8 )"
)
TYPESCRIPT_READER = Path(__file__).with_name("typescript_comments.cjs")


class Comment(Struct, frozen=True):
    first: int
    last: int
    column: int
    is_block: bool = field(name="block")
    before: str
    after: str

    @property
    def is_markup(self) -> bool:
        return self.is_block and self.before == "{" and self.after == "}"

    @property
    def follows_code(self) -> bool:
        return bool(self.before) and not self.is_markup


class CommentedCode(Struct, frozen=True):
    comments: list[Comment]
    code: str


class Change:
    def __init__(self, first: int, last: int, lines: list[str]) -> None:
        self._first = first
        self._last = last
        self._lines = lines

    @property
    def first(self) -> int:
        return self._first

    @property
    def last(self) -> int:
        return self._last

    @property
    def lines(self) -> list[str]:
        return self._lines


def width(text: str) -> int:
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)


def docstring_ranges(tree: ast.AST) -> list[range]:
    ranges = []
    for node in ast.walk(tree):
        if not isinstance(
            node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
        ) or not (node.body and ast.get_docstring(node, clean=False)):
            continue
        first = node.body[0]
        ranges.append(range(first.lineno, (first.end_lineno or first.lineno) + 1))
    return ranges


def comment_lines(source: str) -> set[int]:
    tokens = tokenize.generate_tokens(io.StringIO(source).readline)
    return {
        token.start[0]
        for token in tokens
        if token.type == tokenize.COMMENT
        and not token.line[: token.start[1]].strip()
        and not DIRECTIVE.match(token.string)
    }


def lead_of(line: str, pattern: re.Pattern[str]) -> str:
    match = pattern.match(line)
    return match.group() if match else ""


def hanging_lead(line: str, lead: str) -> str:
    text = line[len(lead) :]
    if marker := LIST_MARKER.match(text):
        return lead + " " * marker.end()
    if (column := ALIGNED_COLUMN.search(text)) and len(lead) + column.end() <= LIMIT // 2:
        return lead + " " * column.end()
    return lead


def break_at(line: str, lead: str) -> int | None:
    for at in range(len(line) - 1, len(lead), -1):
        if line[at] != " " or width(line[:at].rstrip()) > LIMIT:
            continue
        if line[len(lead) : at].strip() and not LIST_MARKER.match(line[at:].lstrip() + " "):
            return at
    return None


def continues(line: str, lead: str, pattern: re.Pattern[str]) -> bool:
    text = line[len(lead) :]
    return (
        lead_of(line, pattern) == lead
        and bool(text.strip('" '))
        and not LIST_MARKER.match(text)
        and not ALIGNED_COLUMN.search(text)
        and not VERBATIM.match(text)
        and not text.startswith("*/")
    )


def wrap_region(lines: list[str], pattern: re.Pattern[str]) -> list[str]:
    done: list[str] = []
    waiting = list(lines)
    fenced = False
    while waiting:
        line = waiting.pop(0)
        lead = lead_of(line, pattern)
        fence = line[len(lead) :].startswith("```")
        fenced = fenced != fence
        verbatim = fenced or fence or VERBATIM.match(line[len(lead) :]) or line.endswith("\\")
        at = None if verbatim or width(line) <= LIMIT else break_at(line, lead)
        if at is None:
            done.append(line)
            continue
        done.append(line[:at].rstrip())
        rest = line[at:].strip()
        following = hanging_lead(line, lead)
        if "/*" in lead:
            own = " " * (lead.index("/") + 1) + "* "
            inside = lead_of(waiting[0], pattern) if waiting else ""
            following = (inside or own) + following[len(lead) :]
        if rest in ("*/", "*/}"):
            waiting.insert(0, following.rstrip("* ") + f" {rest}")
        elif waiting and continues(waiting[0], following, pattern):
            waiting[0] = f"{following}{rest} {waiting[0][len(following) :]}"
        else:
            waiting.insert(0, following + rest)
    return done


def regions(source: str) -> list[tuple[range, re.Pattern[str]]]:
    found = [(lines, SPACES) for lines in docstring_ranges(ast.parse(source))]
    run: list[int] = []
    for number in sorted(comment_lines(source)):
        if run and number != run[-1] + 1:
            found.append((range(run[0], run[-1] + 1), PYTHON_LEAD))
            run = []
        run.append(number)
    if run:
        found.append((range(run[0], run[-1] + 1), PYTHON_LEAD))
    return sorted(found, key=lambda region: region[0].start, reverse=True)


def shape(source: str) -> tuple[str, str]:
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            text = ast.get_docstring(node, clean=False)
            if text:
                node.body[0] = ast.Expr(ast.Constant(" ".join(text.split())))
    tokens = tokenize.generate_tokens(io.StringIO(source).readline)
    comments = " ".join(t.string.lstrip("#: ") for t in tokens if t.type == tokenize.COMMENT)
    return ast.dump(tree), " ".join(comments.split())


def wrap_source(source: str) -> str:
    lines = source.split("\n")
    for numbers, pattern in regions(source):
        here = slice(numbers.start - 1, numbers.stop - 1)
        lines[here] = wrap_region(lines[here], pattern)
    wrapped = "\n".join(lines)
    if shape(wrapped) != shape(source):
        raise ValueError("wrapping would change more than spacing")
    return wrapped


def read_typescript(texts: dict[Path, str]) -> dict[Path, CommentedCode]:
    result = subprocess.run(
        ["node", str(TYPESCRIPT_READER)],
        input=json.dumps([{"name": path.name, "text": text} for path, text in texts.items()]),
        capture_output=True,
        text=True,
    )
    if result.returncode:
        raise SystemExit(result.stderr)
    found = convert(json.loads(result.stdout), list[CommentedCode])
    return dict(zip(texts, found, strict=True))


def typescript_words(text: str, comments: list[Comment]) -> list[str]:
    lines = text.split("\n")
    words: list[str] = []
    for comment in comments:
        rows = lines[comment.first - 1 : comment.last]
        rows[0] = rows[0][comment.column :]
        for row in rows:
            words += (
                re.sub(r"^ *(///?|/\*\*?|\*(?!/))", "", row)
                .replace("*/}", " ")
                .replace("*/", " ")
                .split()
            )
    return sorted(words)


def may_move(comment: Comment, lines: list[str]) -> bool:
    is_before_code = bool(comment.after) and not comment.is_markup
    said = lines[comment.first - 1][comment.column :]
    return not is_before_code and not TYPESCRIPT_DIRECTIVE.match(said)


def lifted_comments(lines: list[str], comments: list[Comment]) -> Iterable[Change]:
    for comment in comments:
        row = lines[comment.first - 1]
        if comment.first == comment.last and width(row) > LIMIT:
            indent = " " * len(lead_of(row, SPACES))
            pattern = BLOCK_LEAD if comment.is_block else LINE_LEAD
            wrapped = wrap_region([indent + row[comment.column :]], pattern)
            yield Change(comment.first, comment.last, [*wrapped, row[: comment.column].rstrip()])


def wrapped_blocks(lines: list[str], comments: list[Comment]) -> Iterable[Change]:
    for comment in comments:
        rows = lines[comment.first - 1 : comment.last]
        yield Change(comment.first, comment.last, wrap_region(rows, BLOCK_LEAD))


def wrapped_runs(lines: list[str], comments: list[Comment]) -> Iterable[Change]:
    runs: list[list[int]] = []
    for comment in comments:
        if runs and runs[-1][-1] == comment.first - 1:
            runs[-1].append(comment.first)
        else:
            runs.append([comment.first])
    for run in runs:
        rows = lines[run[0] - 1 : run[-1]]
        yield Change(run[0], run[-1], wrap_region(rows, LINE_LEAD))


def wrap_typescript(text: str, comments: list[Comment]) -> str:
    lines = text.split("\n")
    in_order = sorted(comments, key=lambda comment: (comment.first, comment.column))
    movable = [comment for comment in in_order if may_move(comment, lines)]
    own_line = own_line_comments(movable)
    changes = [
        *lifted_comments(lines, [comment for comment in movable if comment.follows_code]),
        *wrapped_blocks(lines, [comment for comment in own_line if comment.is_block]),
        *wrapped_runs(lines, [comment for comment in own_line if not comment.is_block]),
    ]
    for change in sorted(changes, key=lambda change: change.first, reverse=True):
        lines[change.first - 1 : change.last] = change.lines
    return "\n".join(lines)


def own_line_comments(comments: list[Comment]) -> list[Comment]:
    return [comment for comment in comments if not comment.follows_code]


def says_the_same(before: CommentedCode, text: str, after: CommentedCode, wrapped: str) -> bool:
    return after.code == before.code and typescript_words(
        wrapped, after.comments
    ) == typescript_words(text, before.comments)


def wrap_typescript_files(paths: list[Path]) -> None:
    texts = {path: path.read_text(encoding="utf-8") for path in paths}
    long = {
        path: text
        for path, text in texts.items()
        if any(width(row) > LIMIT for row in text.split("\n"))
    }
    if not long:
        return
    before = read_typescript(long)
    waiting = list(long)
    for chosen in (list, own_line_comments):
        wrapped = {
            path: wrap_typescript(long[path], chosen(before[path].comments)) for path in waiting
        }
        after = read_typescript(wrapped)
        waiting = []
        for path, text in wrapped.items():
            if not says_the_same(before[path], long[path], after[path], text):
                waiting.append(path)
            elif text != long[path]:
                path.write_text(text, encoding="utf-8")
    for path in waiting:
        print(f"wrap_comments: {path}: left as it is", file=sys.stderr)


def files_with_long_lines(paths: list[str]) -> list[Path]:
    command = [sys.executable, "-m", "ruff", "check", "--select", "W505", "--force-exclude"]
    result = subprocess.run(
        [*command, "--output-format", "json", *paths], capture_output=True, text=True
    )
    if result.returncode not in (0, 1):
        raise SystemExit(result.stderr)
    return sorted({Path(finding["filename"]) for finding in json.loads(result.stdout)})


def main(paths: list[str]) -> int:
    failed = 0
    typescript = [Path(path) for path in paths if path.endswith((".ts", ".tsx"))]
    wrap_typescript_files(typescript)
    python = [path for path in paths if not path.endswith((".ts", ".tsx"))]
    for path in files_with_long_lines(python) if python else []:
        try:
            path.write_text(wrap_source(path.read_text(encoding="utf-8")), encoding="utf-8")
        except (ValueError, SyntaxError) as error:
            print(f"wrap_comments: {path}: {error}", file=sys.stderr)
            failed = 1
    return failed


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
