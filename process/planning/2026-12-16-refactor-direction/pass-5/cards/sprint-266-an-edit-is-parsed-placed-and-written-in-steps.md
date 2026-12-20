---
id: 266
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 266 — an edit is parsed, placed and written in steps

## scope

`applier.py` parses the blocks of a reply, finds each in its file, and writes the files, each in functions that do one of these. What applies, what is refused and the words of each refusal stay.

## prerequisites

- 261 (changes `errors.py`)
- 262 (writes the fixture `git_repository`)
- 264 (writes `staged_diff`)

## context_files

- `../standards/python-form.md`, rules 12, 14, 18 and 21
- `../sdd-kit-3/AGENTS.md`
- `research/swebench/solver/applier.py`
- `research/swebench/workspace.py`, as card 264 leaves it
- `research/tests/swebench/solver/test_swebench_applier.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `parse_candidate(text)` and `apply_candidate(text, repo_dir, base_ref=…)` keep their parameters and what they give. `ApplyResult` keeps its four fields.
- Nothing is written unless every block of every file is found, and no path outside the checkout is read.
- The text of every error is the same.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/solver/applier.py`
- `research/tests/swebench/solver/test_swebench_applier.py`
- `research/swebench/errors.py`, the error the applier raises

### Edits

0. **`research/swebench/errors.py`**, as card 261 leaves it. Old:

```python
__all__ = [
    "ContainerCrashedError",
    "DockerDaemonError",
    "GitOperationFailedError",
    "HarnessError",
    "HarnessTimeoutError",
    "SwebenchRunnerError",
]
```

New:

```python
class RefusedEditError(Exception):
    pass


__all__ = [
    "ContainerCrashedError",
    "DockerDaemonError",
    "GitOperationFailedError",
    "HarnessError",
    "HarnessTimeoutError",
    "RefusedEditError",
    "SwebenchRunnerError",
]
```

1. **`research/swebench/solver/applier.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Applies SEARCH/REPLACE edit blocks to a git checkout, all or nothing, and returns the diff."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path
from typing import NamedTuple

from research.swebench.errors import RefusedEditError
from research.swebench.workspace import staged_diff

_PATH = "# path:"
_SEARCH = "<<<<<<< SEARCH"
_DIVIDER = "======="
_REPLACE = ">>>>>>> REPLACE"
_LINE_ENDING_SAMPLE = 4096


@dataclass(frozen=True)
class ApplyResult:
    applied: bool
    model_patch: str = ""
    creates_file: bool = False
    error: str | None = None


@dataclass(frozen=True)
class _Block:
    search: str
    replace: str


class _Place(NamedTuple):
    start: int
    end: int
    is_exact: bool


class _NewFile(NamedTuple):
    path: Path
    content: str
    is_created: bool
    uses_crlf: bool


def parse_candidate(text: str) -> dict[str, list[_Block]]:
    files: dict[str, list[_Block]] = {}
    path: str | None = None
    lines = iter(text.splitlines())
    for line in lines:
        marker = line.strip()
        if marker.startswith(_PATH):
            path = marker[len(_PATH) :].strip()
            files.setdefault(path, [])
        elif marker == _SEARCH:
            if path is None:
                raise ValueError("SEARCH block with no preceding `# path:` header")
            files[path].append(_read_block(lines, path))
    return {path: blocks for path, blocks in files.items() if blocks}


def _read_block(lines: Iterator[str], path: str) -> _Block:
    search = _read_until(
        _DIVIDER,
        lines,
        nested=f"unterminated SEARCH block for {path!r} (nested marker)",
        missing=f"SEARCH block for {path!r} missing `=======` divider",
    )
    replace = _read_until(
        _REPLACE,
        lines,
        nested=f"malformed REPLACE block for {path!r} (extra marker)",
        missing=f"REPLACE block for {path!r} missing `>>>>>>> REPLACE` close",
    )
    return _Block(search=search, replace=replace)


def _read_until(end: str, lines: Iterator[str], *, nested: str, missing: str) -> str:
    read: list[str] = []
    for line in lines:
        marker = line.strip()
        if marker == end:
            return "\n".join(read)
        if marker in (_SEARCH, _DIVIDER, _REPLACE):
            raise ValueError(nested)
        read.append(line)
    raise ValueError(missing)


def apply_candidate(text: str, repo_dir: str, *, base_ref: str = "HEAD") -> ApplyResult:
    try:
        files = parse_candidate(text)
    except ValueError as error:
        return ApplyResult(applied=False, error=f"parse failed: {error}")
    if not files:
        return ApplyResult(applied=False, error="no SEARCH/REPLACE blocks found")
    try:
        new_files = _edited_files(files, Path(repo_dir))
    except RefusedEditError as refusal:
        return ApplyResult(applied=False, error=str(refusal))
    for new_file in new_files:
        _write(new_file)
    model_patch = staged_diff(repo_dir, base_reference=base_ref)
    if not model_patch.strip():
        return ApplyResult(applied=False, error="no-op: candidate produced an empty diff")
    return ApplyResult(
        applied=True,
        model_patch=model_patch,
        creates_file=any(new_file.is_created for new_file in new_files),
    )


def _edited_files(files: dict[str, list[_Block]], repository: Path) -> list[_NewFile]:
    for relative in files:
        if Path(relative).is_absolute() or not (repository / relative).resolve().is_relative_to(
            repository.resolve()
        ):
            raise RefusedEditError(f"path escapes the repo: {relative!r}")
    return [
        _edited_file(repository / relative, blocks, relative) for relative, blocks in files.items()
    ]


def _edited_file(path: Path, blocks: list[_Block], relative: str) -> _NewFile:
    if not path.exists():
        return _NewFile(path, _created_content(blocks, relative), is_created=True, uses_crlf=False)
    raw = path.read_bytes()
    uses_crlf = b"\r\n" in raw[:_LINE_ENDING_SAMPLE]
    text = raw.decode("utf-8", errors="replace")
    original = text.replace("\r\n", "\n") if uses_crlf else text
    content = _edited_content(original, blocks, relative)
    return _NewFile(path, content, is_created=False, uses_crlf=uses_crlf)


def _write(new_file: _NewFile) -> None:
    content = new_file.content.replace("\n", "\r\n") if new_file.uses_crlf else new_file.content
    new_file.path.parent.mkdir(parents=True, exist_ok=True)
    new_file.path.write_bytes(content.encode("utf-8"))


def _created_content(blocks: list[_Block], relative: str) -> str:
    if len(blocks) == 1 and blocks[0].search == "":
        return blocks[0].replace
    raise RefusedEditError(
        f"{relative}: file does not exist (use a single empty-SEARCH block to create it)"
    )


def _edited_content(original: str, blocks: list[_Block], relative: str) -> str:
    if any(block.search == "" for block in blocks):
        raise RefusedEditError(f"{relative}: empty-SEARCH (create) block targets an existing file")
    placed = [
        (_placed(original, block, f"{relative} block {number}"), block)
        for number, block in enumerate(blocks, 1)
    ]
    edits = sorted(placed, key=lambda edit: edit[0].start)
    if any(first.end > second.start for (first, _), (second, _) in pairwise(edits)):
        raise RefusedEditError(f"{relative}: two SEARCH blocks overlap; split into disjoint edits")
    parts: list[str] = []
    cursor = 0
    for place, block in edits:
        parts += [original[cursor : place.start], _replacement(original, place, block)]
        cursor = place.end
    return "".join([*parts, original[cursor:]])


def _placed(original: str, block: _Block, name: str) -> _Place:
    lines = original.split("\n")
    searched = block.search.split("\n")
    exact = _windows_equal_to(searched, lines)
    stripped = _windows_equal_to([s.strip() for s in searched], [line.strip() for line in lines])
    found = exact or stripped
    if len(found) != 1:
        reason = (
            "SEARCH text matches multiple locations (ambiguous)"
            if found
            else "SEARCH text not found"
        )
        raise RefusedEditError(f"{name}: {reason}; add surrounding context to make it unique")
    first = found[0]
    start = sum(len(line) + 1 for line in lines[:first])
    length = len("\n".join(lines[first : first + len(searched)]))
    return _Place(start, start + length, is_exact=bool(exact))


def _windows_equal_to(searched: list[str], lines: list[str]) -> list[int]:
    size = len(searched)
    return [
        first for first in range(len(lines) - size + 1) if lines[first : first + size] == searched
    ]


def _replacement(original: str, place: _Place, block: _Block) -> str:
    if place.is_exact:
        return block.replace
    return _reindented(
        block.replace,
        written=_indent_of(block.search),
        wanted=_indent_of(original[place.start : place.end]),
    )


def _indent_of(text: str) -> str:
    line = next((line for line in text.split("\n") if line.strip()), "")
    return line[: len(line) - len(line.lstrip())]


def _reindented(text: str, *, written: str, wanted: str) -> str:
    if written == wanted:
        return text
    return "\n".join(
        _reindented_line(line, written=written, wanted=wanted) for line in text.split("\n")
    )


def _reindented_line(line: str, *, written: str, wanted: str) -> str:
    if not line.strip():
        return line
    if wanted.startswith(written):
        return wanted[len(written) :] + line
    if written.startswith(wanted) and line.startswith(written[len(wanted) :]):
        return line[len(written) - len(wanted) :]
    return line
```

2. **`research/tests/swebench/solver/test_swebench_applier.py`**. Its head, down to the function `_block`. Old:

```python
from __future__ import annotations

import subprocess
from pathlib import Path

from research.swebench.solver.applier import apply_candidate, parse_candidate


def _repo(tmp_path: Path, files: dict[str, bytes]) -> str:
    d = str(tmp_path / "repo")
    Path(d).mkdir()
    for rel, data in files.items():
        p = Path(d) / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    for args in (
        ["git", "-C", d, "init", "-q"],
        ["git", "-C", d, "config", "user.email", "t@t"],
        ["git", "-C", d, "config", "user.name", "t"],
        ["git", "-C", d, "add", "-A"],
        ["git", "-C", d, "commit", "-qm", "base"],
    ):
        subprocess.run(args, capture_output=True, check=True)
    return d
```

New:

```python
from __future__ import annotations

from pathlib import Path

import pytest

from research.swebench.solver.applier import apply_candidate, parse_candidate
```

Its sixteen tests that make a repository take it from the fixture:

```
perl -pi -e 's/\(tmp_path\):$/(git_repository):/; s/_repo\(tmp_path, (.*)\)$/str(git_repository($1))/' research/tests/swebench/solver/test_swebench_applier.py
```

The last test. Old:

```python
def test_parse_rejects_unterminated_block():
    import pytest

    with pytest.raises(ValueError):
        parse_candidate("# path: m.py\n<<<<<<< SEARCH\nfoo\n=======\nbar\n")
```

New:

```python
@pytest.mark.parametrize(
    ("text", "refusal"),
    [
        ("<<<<<<< SEARCH\na\n=======\nb\n>>>>>>> REPLACE\n", "no preceding `# path:` header"),
        ("# path: m.py\n<<<<<<< SEARCH\nfoo\n", "missing `=======` divider"),
        ("# path: m.py\n<<<<<<< SEARCH\nfoo\n>>>>>>> REPLACE\n", "nested marker"),
        ("# path: m.py\n<<<<<<< SEARCH\nfoo\n=======\nbar\n", "missing `>>>>>>> REPLACE` close"),
        ("# path: m.py\n<<<<<<< SEARCH\nfoo\n=======\nbar\n=======\n", "extra marker"),
    ],
)
def test_parse_rejects_a_block_that_is_not_whole(text, refusal):
    with pytest.raises(ValueError, match=refusal):
        parse_candidate(text)
```

### Content assertions

- `sh -c '! grep -nE "subprocess|import os" research/swebench/solver/applier.py'`
- `sh -c '! grep -nE "_repo\(|tmp_path" research/tests/swebench/solver/test_swebench_applier.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/errors.py research/swebench/solver/applier.py research/tests/swebench/solver/test_swebench_applier.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/errors.py research/swebench/solver/applier.py research/tests/swebench/solver/test_swebench_applier.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/swebench/errors.py research/swebench/solver/applier.py research/tests/swebench/solver/test_swebench_applier.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench` returns 0

## observation contract

The tests apply edits to real git checkouts and read the files and the diff.

## rules

- 12: the diff of a checkout is `staged_diff`. The test of an unterminated block is joined by the four other refusals of the parser, which no test read.
- 14: the blocks are read by one function for both halves, where one loop of 40 lines counted its place by hand.
- 18: what a file becomes is worked out from its text; `_edited_file` and `_write` alone touch the disk.
- 19: a refused edit is an error inside the module, caught where it becomes an `ApplyResult`.

## done criteria

Every test of the applier passes on the new steps.

## notes

The two `@dataclass` types stand as they are: they come out after pass 6, with every other.

`RefusedEditError` stands with the package's other errors (rule 6). It never leaves `apply_candidate`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module with its error and its test, one concept.
