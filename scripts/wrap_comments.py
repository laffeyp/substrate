# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Wrap comments and docstrings at 100 columns, in place.

`ruff format` wraps code and leaves comments and docstrings as they are. This wraps the lines ruff's
W505 reports: the words past the limit move to the next line of the same paragraph, or to a new line
when the paragraph ends there. No word changes and no other line moves. Strings that are not
docstrings are data and are never touched.

Run by `scripts/format_staged.sh` from both repositories' commit hooks; by hand,
`uv run python scripts/wrap_comments.py <files or folders>`.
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
from pathlib import Path

LIMIT = 100
LIST_MARKER = re.compile(r"([-*+•←→]|\d+[.)]|\([a-z0-9]{1,3}\)) +")
ALIGNED_COLUMN = re.compile(r"\S {2,}(?=\S)")
DIRECTIVE = re.compile(r"#(!| *(noqa|type:|fmt:|ruff:|mypy:|pragma|SPDX|Copyright|///))")
VERBATIM = re.compile(r"```|>>> |\.\.\. |\|")
COMMENT_LEAD = re.compile(r" *#:? *")
SPACES = re.compile(r" *")


def width(text: str) -> int:
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)


def docstring_ranges(tree: ast.AST) -> list[range]:
    """The line ranges, from 1, of every docstring."""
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
    """The lines, from 1, that hold only a comment."""
    tokens = tokenize.generate_tokens(io.StringIO(source).readline)
    return {
        token.start[0]
        for token in tokens
        if token.type == tokenize.COMMENT
        and not token.line[: token.start[1]].strip()
        and not DIRECTIVE.match(token.string)
    }


def lead_of(line: str, comment: bool) -> str:
    match = (COMMENT_LEAD if comment else SPACES).match(line)
    return match.group() if match else ""


def hanging_lead(line: str, lead: str) -> str:
    """What a continuation of `line` starts with: its own lead, past a list marker or a name
    column."""
    text = line[len(lead) :]
    if marker := LIST_MARKER.match(text):
        return lead + " " * marker.end()
    if column := ALIGNED_COLUMN.search(text):
        return lead + " " * column.end()
    return lead


def break_at(line: str, lead: str) -> int | None:
    """The last space that leaves at most LIMIT columns before it and no list marker after it."""
    for at in range(len(line) - 1, len(lead), -1):
        if line[at] != " " or width(line[:at].rstrip()) > LIMIT:
            continue
        if line[len(lead) : at].strip() and not LIST_MARKER.match(line[at:].lstrip() + " "):
            return at
    return None


def continues(line: str, lead: str, comment: bool) -> bool:
    """True when `line` carries on the paragraph whose continuation lines start with `lead`."""
    text = line[len(lead) :]
    return (
        lead_of(line, comment) == lead
        and bool(text.strip('" '))
        and not LIST_MARKER.match(text)
        and not ALIGNED_COLUMN.search(text)
        and not VERBATIM.match(text)
    )


def wrap_region(lines: list[str], comment: bool) -> list[str]:
    """One docstring, or one run of comment lines, with its long lines wrapped."""
    done: list[str] = []
    waiting = list(lines)
    fenced = False
    while waiting:
        line = waiting.pop(0)
        lead = lead_of(line, comment)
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
        if waiting and continues(waiting[0], following, comment):
            waiting[0] = f"{following}{rest} {waiting[0][len(following) :]}"
        else:
            waiting.insert(0, following + rest)
    return done


def regions(source: str) -> list[tuple[range, bool]]:
    found = [(lines, False) for lines in docstring_ranges(ast.parse(source))]
    run: list[int] = []
    for number in sorted(comment_lines(source)):
        if run and number != run[-1] + 1:
            found.append((range(run[0], run[-1] + 1), True))
            run = []
        run.append(number)
    if run:
        found.append((range(run[0], run[-1] + 1), True))
    return sorted(found, key=lambda region: region[0].start, reverse=True)


def shape(source: str) -> tuple[str, str]:
    """The code with every docstring's spacing folded, and the comments' words: what must not
    change."""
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
    for numbers, comment in regions(source):
        here = slice(numbers.start - 1, numbers.stop - 1)
        lines[here] = wrap_region(lines[here], comment)
    wrapped = "\n".join(lines)
    if shape(wrapped) != shape(source):
        raise ValueError("wrapping would change more than spacing")
    return wrapped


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
    for path in files_with_long_lines(paths) if paths else []:
        try:
            path.write_text(wrap_source(path.read_text(encoding="utf-8")), encoding="utf-8")
        except (ValueError, SyntaxError) as error:
            print(f"wrap_comments: {path}: {error}", file=sys.stderr)
            failed = 1
    return failed


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
