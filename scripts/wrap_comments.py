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
from pathlib import Path
from typing import Any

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


def lead_of(line: str, pattern: re.Pattern[str]) -> str:
    match = pattern.match(line)
    return match.group() if match else ""


def hanging_lead(line: str, lead: str) -> str:
    """What a continuation of `line` starts with: its own lead, past a list marker or a name
    column."""
    text = line[len(lead) :]
    if marker := LIST_MARKER.match(text):
        return lead + " " * marker.end()
    if (column := ALIGNED_COLUMN.search(text)) and len(lead) + column.end() <= LIMIT // 2:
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


def continues(line: str, lead: str, pattern: re.Pattern[str]) -> bool:
    """True when `line` carries on the paragraph whose continuation lines start with `lead`."""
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
    """One docstring, or one run of comment lines, with its long lines wrapped."""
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
    for numbers, pattern in regions(source):
        here = slice(numbers.start - 1, numbers.stop - 1)
        lines[here] = wrap_region(lines[here], pattern)
    wrapped = "\n".join(lines)
    if shape(wrapped) != shape(source):
        raise ValueError("wrapping would change more than spacing")
    return wrapped


def read_typescript(texts: dict[Path, str]) -> list[dict[str, Any]]:
    """Each text's comments, and its code compiled without them (`typescript_comments.cjs`)."""
    result = subprocess.run(
        ["node", str(TYPESCRIPT_READER)],
        input=json.dumps([{"name": path.name, "text": text} for path, text in texts.items()]),
        capture_output=True,
        text=True,
    )
    if result.returncode:
        raise SystemExit(result.stderr)
    found: list[dict[str, Any]] = json.loads(result.stdout)
    return found


def typescript_words(text: str, comments: list[dict[str, Any]]) -> list[str]:
    """The comments' words in order of their letters, without the marks that open a line."""
    lines = text.split("\n")
    words: list[str] = []
    for comment in comments:
        rows = lines[comment["first"] - 1 : comment["last"]]
        rows[0] = rows[0][comment["column"] :]
        for row in rows:
            words += (
                re.sub(r"^ *(///?|/\*\*?|\*(?!/))", "", row)
                .replace("*/}", " ")
                .replace("*/", " ")
                .split()
            )
    return sorted(words)


def wrap_typescript(text: str, comments: list[dict[str, Any]], lift: bool) -> str:
    lines = text.split("\n")
    line_runs: list[list[int]] = []
    changes: list[tuple[int, int, list[str]]] = []
    for comment in sorted(comments, key=lambda found: (found["first"], found["column"])):
        first, last = comment["first"], comment["last"]
        row = lines[first - 1]
        said = row[comment["column"] :]
        in_markup = comment["block"] and comment["before"] == "{" and comment["after"] == "}"
        if (comment["after"] and not in_markup) or TYPESCRIPT_DIRECTIVE.match(said):
            continue
        if comment["before"] and not in_markup:
            if lift and first == last and width(row) > LIMIT:
                indent = " " * len(lead_of(row, SPACES))
                code = row[: comment["column"]].rstrip()
                pattern = BLOCK_LEAD if comment["block"] else LINE_LEAD
                changes.append((first, last, [*wrap_region([indent + said], pattern), code]))
        elif comment["block"]:
            changes.append((first, last, wrap_region(lines[first - 1 : last], BLOCK_LEAD)))
        elif line_runs and line_runs[-1][-1] == first - 1:
            line_runs[-1].append(first)
        else:
            line_runs.append([first])
    for run in line_runs:
        changes.append((run[0], run[-1], wrap_region(lines[run[0] - 1 : run[-1]], LINE_LEAD)))
    for first, last, replacement in sorted(changes, reverse=True, key=lambda change: change[0]):
        lines[first - 1 : last] = replacement
    return "\n".join(lines)


def wrap_typescript_files(paths: list[Path]) -> None:
    """Wrap each file's long comments; a file whose code or words would change is left as it is."""
    texts = {path: path.read_text(encoding="utf-8") for path in paths}
    long = [path for path in paths if any(width(row) > LIMIT for row in texts[path].split("\n"))]
    if not long:
        return
    before = dict(zip(long, read_typescript({path: texts[path] for path in long}), strict=True))
    waiting = long
    for lift in (True, False):
        wrapped = {
            path: wrap_typescript(texts[path], before[path]["comments"], lift) for path in waiting
        }
        refused = []
        for (path, text), after in zip(wrapped.items(), read_typescript(wrapped), strict=True):
            same_words = typescript_words(text, after["comments"]) == typescript_words(
                texts[path], before[path]["comments"]
            )
            if after["code"] != before[path]["code"] or not same_words:
                refused.append(path)
            elif text != texts[path]:
                path.write_text(text, encoding="utf-8")
        waiting = refused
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
