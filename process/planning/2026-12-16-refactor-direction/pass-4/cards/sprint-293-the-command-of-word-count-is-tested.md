---
id: 293
status: pending
phase: 4
pass_kind: observation
---

# Sprint 293 — the command of the word count is tested

## scope

`tests/examples/word_count/test_command_line.py` is created. It checks that the command counts the files it is given in the partitions it is told, that it counts the example's own documents when no file is named, and that a file it cannot read is a usage error.

## prerequisites

- 101 (creates `tests/support/recorded_events.py`)
- 292 (creates `examples/word_count/command_line.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/word_count/command_line.py`, as card 292 creates it
- `examples/word_count/ci_configuration.py`, as card 291 creates it
- `tests/support/recorded_events.py`, as card 101 creates it

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `WordCount`

### Consumes

- the files under `context_files`

### Invariants

- The test writes into `tmp_path` and nowhere else.

## artifact contract

### Files created

- `tests/examples/word_count/test_command_line.py`

### Files modified

- none

### Edits

**`tests/examples/word_count/test_command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of the word count counts the files it is given."""

import pytest

from examples.word_count import Mapped, Reduced
from examples.word_count.ci_configuration import DOCUMENTS
from examples.word_count.command_line import main
from tests.support.recorded_events import recorded


def test_the_files_are_counted_in_the_partitions_named(tmp_path):
    first, second = tmp_path / "first.txt", tmp_path / "second.txt"
    first.write_text("to be or not")
    second.write_text("to be")

    exit_code = main(
        [str(first), str(second), "--partitions", "1", "--root", str(tmp_path / "record")]
    )

    assert exit_code == 0
    assert recorded(tmp_path / "record", Reduced) == [
        Reduced(partition=0, totals={"be": 2, "not": 1, "or": 1, "to": 2})
    ]


def test_without_a_file_the_examples_own_documents_are_counted(tmp_path):
    main(["--root", str(tmp_path)])

    mapped = {event.document for event in recorded(tmp_path, Mapped)}
    assert mapped == {document.name for document in DOCUMENTS}


def test_a_file_that_is_not_there_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit):
        main([str(tmp_path / "missing.txt"), "--root", str(tmp_path / "record")])

    assert "missing.txt" in capsys.readouterr().err


def test_a_file_that_is_not_text_is_a_usage_error(tmp_path, capsys):
    (tmp_path / "image.png").write_bytes(b"\x89PNG")

    with pytest.raises(SystemExit):
        main([str(tmp_path / "image.png"), "--root", str(tmp_path / "record")])

    assert "can't decode byte 0x89" in capsys.readouterr().err
```

### Content assertions

- `sh -c 'test "$(grep -c "^def test_" tests/examples/word_count/test_command_line.py)" -eq 4'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/word_count/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/word_count/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/word_count/test_command_line.py` returns 0

## observation contract

### Input fixtures

- Two text files, no file, a path with no file, and a file that begins as a PNG does.

### Expected runtime signals

- One `Reduced` with the totals of both files.
- One `Mapped` for each of the example's own documents.

### Expected log substrings

- `missing.txt` and `can't decode byte 0x89` on standard error.

## rules

- 10: the test is named for the module it tests.
- 12: `recorded` is the shared reader of card 101.
- 21: each test calls `main` as the command does and reads the record or the message.

## done criteria

The four tests pass.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
