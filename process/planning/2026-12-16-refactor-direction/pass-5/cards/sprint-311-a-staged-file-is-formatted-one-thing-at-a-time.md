---
id: 311
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 311 — the formatting of a staged file is tested one thing at a time

## scope

`tests/scripts/test_format_staged.py` runs `scripts/format_staged.sh` once on a staged file and asks one question of the result in each test: the docstring, the comments, the strings, and what is staged.

## prerequisites

- 309, 310 (change the two scripts that `format_staged.sh` runs)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/scripts/test_format_staged.py`
- `scripts/format_staged.sh`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- No assertion goes.

## artifact contract

### Files created

- none

### Files modified

- `tests/scripts/test_format_staged.py`

### Edits

The whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what `scripts/format_staged.sh` does to the Python files staged for a commit."""

import ast
import os
import shutil
import subprocess
from pathlib import Path

import pytest

KERNEL = Path(__file__).parents[2]
WORDS = "word " * 30
COMMENT = f"""# {WORDS}
# and the paragraph goes on.
"""
SOURCE = f'''"""{WORDS}

- {WORDS}
"""

{COMMENT}MODEL_TEXT = "{WORDS}"
'''


def _run(root, *command):
    environment = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    return subprocess.run(
        command, cwd=root, env=environment, stdout=subprocess.PIPE, text=True, check=True
    ).stdout


def _stage(root):
    _run(root, "git", "init", "-q")
    shutil.copy(KERNEL / "pyproject.toml", root)
    file = root / "long.py"
    file.write_text(SOURCE)
    _run(root, "git", "add", ".")
    return file


def _format(root):
    _run(root, "bash", str(KERNEL / "scripts" / "format_staged.sh"))


def _staged(root):
    return _run(root, "git", "show", ":long.py")


@pytest.fixture(scope="module")
def formatted(tmp_path_factory):
    root = tmp_path_factory.mktemp("repository")
    _stage(root)
    _format(root)
    return root


def test_the_formatted_file_is_staged_again(formatted):
    assert _staged(formatted) == (formatted / "long.py").read_text() != SOURCE


def test_the_docstring_at_the_top_is_wrapped_and_keeps_its_words(formatted):
    docstring = ast.get_docstring(ast.parse(_staged(formatted)), clean=False)

    assert all(len(line) <= 100 for line in docstring.splitlines())
    assert "\n- word" in docstring
    assert "\n  word" in docstring
    assert docstring.split() == ast.get_docstring(ast.parse(SOURCE), clean=False).split()


def test_a_comment_below_the_top_goes_and_nothing_else_does(formatted):
    assert _staged(formatted).split() == SOURCE.replace(COMMENT, "").split()


def test_a_long_string_stays_as_it_is(formatted):
    over = [line for line in _staged(formatted).splitlines() if len(line) > 100]

    assert over == [f'MODEL_TEXT = "{WORDS}"']


def test_a_partly_staged_file_is_left_alone(tmp_path):
    file = _stage(tmp_path)
    file.write_text(SOURCE + "LATER = 1\n")

    _format(tmp_path)

    assert _staged(tmp_path) == SOURCE
    assert file.read_text() == SOURCE + "LATER = 1\n"
```

Last, the format: `uv run --locked --extra dev --python 3.12 ruff format tests/scripts/test_format_staged.py`.

### Content assertions

- `sh -c 'test "$(grep -c "^def test_" tests/scripts/test_format_staged.py)" -eq 5'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/scripts/test_format_staged.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/scripts/test_format_staged.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/scripts/test_format_staged.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 21: each test is named for one behavior. The first test of the old file held five, under a name with three of them in it.
- 12: one function runs a command without the `GIT_` variables, where two did.

## done criteria

A failing test says which of the five things went wrong.

## notes

Where the old assertions are: what is staged is the file in the folder, in the first test; the lines over 100 columns, in the fourth; the words that are left, in the third; `\n- word` and `\n  word`, in the second. The line `assert "and the paragraph goes on" in text` asked whether the test's own text held the comment; the third test takes the comment out of `SOURCE` by name and cannot pass if it is not in it, because the formatted file then holds fewer words.

The script runs twice for five tests, as often as before: the fixture is the module's.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
