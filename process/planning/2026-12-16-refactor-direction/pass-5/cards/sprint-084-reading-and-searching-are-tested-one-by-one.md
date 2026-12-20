---
id: 084
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 084 — reading and searching files are tested one behavior at a time

## scope

`tests/substrate_tools/test_file_tools.py` and `tests/substrate_tools/test_walking_tools_bounded.py` call the file tools directly, each test checks one behavior, and every import stands at the top.

## prerequisites

- 067 (the module under test)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_tools/test_file_tools.py`
- `tests/substrate_tools/test_walking_tools_bounded.py`
- `src/substrate_tools/file_tools.py`, as card 067 leaves it
- `src/substrate/testing_support/tool_arguments.py`, `cancel_ctx`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of both files stays.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_tools/test_file_tools.py`
- `tests/substrate_tools/test_walking_tools_bounded.py`

### Edits

**`test_file_tools.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the read_file, grep and glob tools: line numbers, offsets, regexes and sorted matches."""

import pytest

from substrate_tools.file_tools import Glob, Grep, ReadFile, glob, grep, read_file


@pytest.fixture
def five_lines(tmp_path):
    file = tmp_path / "f.txt"
    file.write_text("".join(f"line{i}\n" for i in range(1, 6)), encoding="utf-8")
    return file


def test_each_line_is_read_with_its_number(tmp_path, five_lines):
    text = read_file(tmp_path, ReadFile("f.txt"))

    assert text == "1\tline1\n2\tline2\n3\tline3\n4\tline4\n5\tline5"


def test_a_read_begins_at_its_offset(tmp_path, five_lines):
    assert read_file(tmp_path, ReadFile("f.txt", offset=4)) == "4\tline4\n5\tline5"


@pytest.mark.parametrize(
    ("offset", "text"),
    [
        (1, "1\tline1\n2\tline2\n… 3 more line(s); read_file(path, 3) for the rest"),
        (2, "2\tline2\n3\tline3\n… 2 more line(s); read_file(path, 4) for the rest"),
    ],
)
def test_a_read_that_stops_early_says_where_to_go_on(tmp_path, five_lines, offset, text):
    assert read_file(tmp_path, ReadFile("f.txt", offset=offset, limit=2)) == text


def test_an_empty_file_is_said_to_be_empty(tmp_path):
    (tmp_path / "empty.txt").write_text("", encoding="utf-8")

    assert read_file(tmp_path, ReadFile("empty.txt")) == "(file is empty)"


def test_a_read_past_the_end_says_how_long_the_file_is(tmp_path, five_lines):
    text = read_file(tmp_path, ReadFile("f.txt", offset=10))

    assert text == "(no lines at offset 10; the file has 5 line(s))"


def test_a_read_of_no_lines_is_refused(tmp_path, five_lines):
    with pytest.raises(ValueError, match="limit must be >= 1"):
        read_file(tmp_path, ReadFile("f.txt", offset=2, limit=0))


def test_a_very_long_line_is_cut_and_says_how_long_it_is(tmp_path):
    (tmp_path / "wide.txt").write_text("x" * 2001, encoding="utf-8")

    text = read_file(tmp_path, ReadFile("wide.txt"))

    assert text == f"1\t{'x' * 2000}… [line 2001 chars; first 2000 shown]"


@pytest.mark.parametrize(
    ("regex", "lines"),
    [(r"= \d\d$", ["2: bar = 22"]), (r"^foo(_bar)? =", ["1: foo = 1", "3: foo_bar = 3"])],
)
def test_a_grep_reads_its_pattern_as_a_regex(tmp_path, regex, lines):
    file = tmp_path / "code.py"
    file.write_text("foo = 1\nbar = 22\nfoo_bar = 3\n", encoding="utf-8")

    assert grep(tmp_path, Grep(regex)) == [f"{file}:{line}" for line in lines]


def test_a_broken_regex_is_refused(tmp_path):
    with pytest.raises(ValueError, match="invalid regex"):
        grep(tmp_path, Grep("(unclosed"))


def test_a_glob_gives_the_matching_files_sorted(tmp_path):
    (tmp_path / "pkg").mkdir()
    for name in ("b.py", "a.py", "c.txt"):
        (tmp_path / "pkg" / name).write_text("", encoding="utf-8")

    hits = glob(tmp_path, Glob("**/*.py"))

    assert hits == [str(tmp_path / "pkg" / "a.py"), str(tmp_path / "pkg" / "b.py")]
```

**`test_walking_tools_bounded.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that glob and grep stop at their hit caps and that a cancel stops the file walk."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

from substrate.testing_support.tool_arguments import cancel_ctx
from substrate_tools.exceptions import ToolCancelledError
from substrate_tools.file_tools import (
    MAX_GLOB_HITS,
    MAX_GREP_HITS,
    Glob,
    Grep,
    glob,
    grep,
    walk_files,
)


def _write_files(root: Path, count: int, text: str) -> None:
    for i in range(count):
        folder = root / f"d{i // 40:02}"
        folder.mkdir(exist_ok=True)
        (folder / f"f{i:04}.txt").write_text(text)


def test_a_glob_over_more_files_than_the_cap_stops_at_the_cap(tmp_path: Path) -> None:
    _write_files(tmp_path, MAX_GLOB_HITS * 2, "x")

    *hits, marker = glob(tmp_path, Glob("**/*"))

    assert len(hits) == MAX_GLOB_HITS
    assert all(Path(hit).is_relative_to(tmp_path) for hit in hits)
    assert marker == f"… (more than {MAX_GLOB_HITS} files; narrow the pattern or root)"


def test_a_glob_of_exactly_the_cap_has_no_marker(tmp_path: Path) -> None:
    _write_files(tmp_path, MAX_GLOB_HITS, "x")

    hits = glob(tmp_path, Glob("**/*"))

    assert len(hits) == MAX_GLOB_HITS
    assert not hits[-1].startswith("…")


def test_a_grep_stops_at_the_cap(tmp_path: Path) -> None:
    _write_files(tmp_path, 30, "needle\n" * 10)

    *hits, marker = grep(tmp_path, Grep("needle"))

    assert len(hits) == MAX_GREP_HITS
    assert marker == f"… (capped at {MAX_GREP_HITS} matches; narrow the pattern or path)"


def test_a_cancel_stops_the_walk_between_directories(tmp_path: Path) -> None:
    (tmp_path / "first.txt").write_text("x")
    _write_files(tmp_path, 80, "x")
    hooks: list[Callable[[], None]] = []
    walk = walk_files(tmp_path, cancel_ctx(hooks))
    assert next(walk).name == "first.txt"

    (stop,) = hooks
    stop()

    with pytest.raises(ToolCancelledError):
        next(walk)
```

### Content assertions

- `sh -c '! grep -nE "^    (from|import) |_pytest" tests/substrate_tools/test_file_tools.py tests/substrate_tools/test_walking_tools_bounded.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_tools/test_file_tools.py tests/substrate_tools/test_walking_tools_bounded.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_tools/test_file_tools.py tests/substrate_tools/test_walking_tools_bounded.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_tools/test_file_tools.py tests/substrate_tools/test_walking_tools_bounded.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools/test_file_tools.py tests/substrate_tools/test_walking_tools_bounded.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 9: seven imports inside tests are gone.
- 21: the first test held six behaviors. Each has its own name now, and compares the whole text.

## done criteria

Both files import at their top, and no test checks two behaviors.

## notes

Two texts that had no test have one: a line longer than 2,000 characters, and a glob of exactly the cap.

The decoding of an argument list into each Struct is in `test_argument_decode.py` and `test_read_tool_arguments.py`, so these tests build the Structs.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
