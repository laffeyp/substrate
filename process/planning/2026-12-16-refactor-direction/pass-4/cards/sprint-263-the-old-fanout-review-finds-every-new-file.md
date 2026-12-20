---
id: 263
status: pending
phase: 4
pass_kind: functional
---

# Sprint 263 — the old fan-out review finds every new file

## scope

`changed_files` in the old module `src/substrate/examples/fanout_review.py` asks git for the names of the new files ended by NUL and splits them there. A new file whose name holds a space, or a character that git quotes, is no longer left out of a review, and a file that is not UTF-8 no longer ends one. A test of the old module shows both.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/DIRECTIONS-2026-12-16.md`, direction 29
- `src/substrate/examples/fanout_review.py`
- `../substrate-ui/tests/orchestration/applications/test_fanout_review.py`

## signal contract

### Emits

- no tag of the vocabulary; the events of the topology do not change

### Consumes

- the files under `context_files`

### Invariants

- The module keeps its path and its names.
- For a repository without such a name or such a file the output is what it was.

## artifact contract

### Files created

- `tests/examples/fanout_review/test_old_fanout_review_module.py`

### Files modified

- `src/substrate/examples/fanout_review.py`

### Edits

**`src/substrate/examples/fanout_review.py`**, lines 36–55 at `14874fa1`. Old:

```python
    tracked = subprocess.run(
        ["git", "-C", str(repo), "diff", ref],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    others = subprocess.run(
        ["git", "-C", str(repo), "ls-files", "--others", "--exclude-standard"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    new_blocks = []
    for f in others:
        block = subprocess.run(
            ["git", "-C", str(repo), "diff", "--no-index", "--", "/dev/null", f],
            capture_output=True,
            text=True,
            check=False,
        ).stdout
```

New:

```python
    tracked = subprocess.run(
        ["git", "-C", str(repo), "diff", ref],
        capture_output=True,
        text=True,
        errors="replace",
        check=True,
    ).stdout
    others = subprocess.run(
        ["git", "-C", str(repo), "ls-files", "--others", "--exclude-standard", "-z"],
        capture_output=True,
        check=True,
    ).stdout.split(b"\0")[:-1]
    new_blocks = []
    for f in map(os.fsdecode, others):
        block = subprocess.run(
            ["git", "-C", str(repo), "diff", "--no-index", "--", "/dev/null", f],
            capture_output=True,
            text=True,
            errors="replace",
            check=False,
        ).stdout
```

**`src/substrate/examples/fanout_review.py`**, line 7. Old:

```python
import subprocess
from collections.abc import AsyncIterator, Callable, Mapping
```

New:

```python
import os
import subprocess
from collections.abc import AsyncIterator, Callable, Mapping
```

**`tests/examples/fanout_review/test_old_fanout_review_module.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `substrate.examples.fanout_review` finds a new file whatever its name holds."""

import subprocess

import pytest

from substrate.examples.fanout_review import changed_files


def _git(repository, *arguments):
    subprocess.run(["git", "-C", str(repository), *arguments], check=True)


@pytest.fixture
def repository(tmp_path):
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "t@t")
    _git(tmp_path, "config", "user.name", "t")
    (tmp_path / "calc.py").write_text("def divide(a, b):\n    return a / b\n")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "init")
    return tmp_path


@pytest.mark.parametrize(
    "name", ["plain.py", "my notes.py", "deep/plain.py", "deep/my notes.py", "naïve.py"]
)
def test_the_old_module_finds_a_new_file_by_any_name(repository, name):
    (repository / name).parent.mkdir(exist_ok=True)
    (repository / name).write_text("print('new here')\n")

    assert "print('new here')" in changed_files(repository, ref="HEAD")


@pytest.mark.parametrize("name", ["calc.py", "new.py"], ids=["a changed file", "a new file"])
def test_the_old_module_reviews_a_file_that_is_not_utf_8(repository, name):
    (repository / name).write_bytes(b"def caf\xe9():\n    return 1\n")

    assert "def caf\N{REPLACEMENT CHARACTER}():" in changed_files(repository, ref="HEAD")


def test_the_old_module_still_says_that_nothing_changed(repository):
    assert "no changes between HEAD" in changed_files(repository, ref="HEAD")
```

### Content assertions

- `grep -q '"--exclude-standard", "-z"' src/substrate/examples/fanout_review.py`
- `sh -c 'test "$(git diff HEAD --numstat -- src/substrate/examples/fanout_review.py | cut -f1,2 | tr "\t" " ")" = "6 4"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/fanout_review.py tests/examples/fanout_review/test_old_fanout_review_module.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/fanout_review.py tests/examples/fanout_review/test_old_fanout_review_module.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/fanout_review.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/fanout_review/test_old_fanout_review_module.py` returns 0

## observation contract

### Input fixtures

- A git repository with one commit, and one new file: with a plain name, with a space, in a subfolder, in a subfolder with a space, and with a letter outside ASCII.

### Expected output

- The text of the new file is in what `changed_files` returns, for each of the five names.
- For a changed and for a new file in Latin-1, its text with a mark in the place of the letter that cannot be read.
- With no new file and no change, the line that says so.

## rules

- 10: the test is beside those of the new form, and its name says it covers the old module.
- 19: a file that was left out in silence is now in the review.
- 21: the test calls the function substrate-ui calls, on a real repository.

## done criteria

The eight cases pass, and nothing in the module but the three calls to git and one import has changed.

## notes

Direction 29 asks for the mend in the pass that finds the fault; substrate-ui uses this module until pass 5. Card 251 does the same in the new form.

There were two ways to lose a file. `split()` cut a name at its spaces. And without `-z` git puts a name with a letter outside ASCII, a tab, a newline or a quote mark between quotes, with escapes, so the next call asked for a file that does not exist. `-z` gives each name as it is, ended by NUL (git documentation, `git-ls-files`, "OUTPUT"). `[:-1]` drops the empty text after the last NUL, and gives an empty list when there is no new file.

The calls also decoded git's output strictly, so one file in another encoding ended the review with a `UnicodeDecodeError`. The two diffs are now decoded with `errors="replace"`, and the names with `os.fsdecode`, which gives git back the same bytes.

The call `git diff --no-index` finds every file it is given a true name for. A probe ran the old function and the new pair of calls from a folder outside the repository, over nine names: the old one found three, `plain.py`, `sub/deep.py` and `-dash.py`, and the new pair all nine. `-C` sets the folder for both calls, and the names are relative to it, also when the folder given lies inside a repository. For ordinary names both lists are the same, in the same order.

The old module and this test go in pass 5 together.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
