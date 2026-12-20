---
id: 143
status: pending
phase: 4
pass_kind: observation
---

# Sprint 143 — the flags of the natural conversation are tested

## scope

`tests/examples/natural_conversation/test_command_line.py` is created. It checks through `main()` that the instruments listen unless `--bare` is given, that the rounds and the topic reach the run, and that a run of no rounds is refused.

## prerequisites

- 101 (creates `tests/support/recorded_events.py`)
- 141 (creates the command line)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/natural_conversation/command_line.py`, as card 141 creates it

## signal contract

### Emits

- none; the events are those of the conversations the test runs

### Consumes

- the files under `context_files`

### Invariants

- The test calls no model.

## artifact contract

### Files created

- `tests/examples/natural_conversation/test_command_line.py`

### Files modified

- none

### Edits

**`tests/examples/natural_conversation/test_command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the flags of the natural conversation reach its run."""

import pytest

from examples.conversation import Turn
from examples.conversation.instruments import Grade
from examples.natural_conversation.command_line import main
from tests.support.recorded_events import recorded


def test_the_instruments_listen_unless_the_run_is_bare(tmp_path):
    assert main(["--root", str(tmp_path / "with"), "--rounds", "1"]) == 0
    assert main(["--root", str(tmp_path / "bare"), "--rounds", "1", "--bare"]) == 0

    assert len(recorded(tmp_path / "with", Grade)) == 2
    assert recorded(tmp_path / "bare", Grade) == []


def test_the_conversation_runs_for_the_rounds_it_is_given(tmp_path, capsys):
    root = tmp_path / "talk"

    main(["--root", str(root), "--rounds", "2"])

    assert capsys.readouterr().out == f"{root}\n"
    assert len(recorded(root, Turn)) == 4


def test_the_topic_flag_reaches_the_conversation(tmp_path):
    main(["--root", str(tmp_path / "default"), "--rounds", "1"])
    main(["--root", str(tmp_path / "tides"), "--rounds", "1", "--topic", "What moves the tides?"])

    assert recorded(tmp_path / "default", Turn) != recorded(tmp_path / "tides", Turn)


def test_a_conversation_of_no_rounds_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit) as refused:
        main(["--root", str(tmp_path / "talk"), "--rounds", "0"])

    assert refused.value.code == 2
    assert "at least 1 round" in capsys.readouterr().err
    assert not (tmp_path / "talk").exists()
```

### Content assertions

- `sh -c 'test "$(grep -c "^def test_" tests/examples/natural_conversation/test_command_line.py)" -eq 4'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/natural_conversation/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/natural_conversation/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/natural_conversation/test_command_line.py` returns 0

## observation contract

### Input fixtures

- The flags, with the stand-ins of the CI configuration.

### Expected runtime signals

- One `Grade` for each `Turn`, and none with `--bare`.
- `--rounds 0` ends with exit code 2 and the reason on standard error, and leaves no record.

## rules

- 21: each flag is tested by what it changes in the record.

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
