---
id: 288
status: pending
phase: 4
pass_kind: observation
---

# Sprint 288 — the command of the Game of Life is tested

## scope

`tests/examples/game_of_life/test_command_line.py` is created. It checks that the command runs the game its flags name, that it runs the blinker without them, and that a negative number is a usage error.

## prerequisites

- 101 (creates `tests/support/recorded_events.py`)
- 287 (creates `examples/game_of_life/command_line.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/game_of_life/command_line.py`, as card 287 creates it
- `examples/game_of_life/grid.py`, as card 281 creates it
- `tests/support/recorded_events.py`, as card 101 creates it

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `GameOfLife`

### Consumes

- the files under `context_files`

### Invariants

- The test writes into `tmp_path` and nowhere else.

## artifact contract

### Files created

- `tests/examples/game_of_life/test_command_line.py`

### Files modified

- none

### Edits

**`tests/examples/game_of_life/test_command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of the Game of Life runs the game its flags name."""

import pytest

from examples.game_of_life import Generation
from examples.game_of_life.command_line import main
from examples.game_of_life.grid import BLINKER, GLIDER
from tests.support.recorded_events import recorded


def test_the_flags_name_the_pattern_and_the_generations(tmp_path):
    exit_code = main(["--pattern", "glider", "--generations", "1", "--root", str(tmp_path)])

    first, second = recorded(tmp_path, Generation)
    assert exit_code == 0
    assert (first.grid, second.tick) == (GLIDER, 1)


def test_without_flags_the_blinker_turns_and_turns_back(tmp_path):
    main(["--root", str(tmp_path)])

    first, _, last = recorded(tmp_path, Generation)
    assert first.grid == last.grid == BLINKER


def test_a_negative_number_of_generations_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit):
        main(["--generations", "-1", "--root", str(tmp_path)])

    assert "cannot be negative: -1" in capsys.readouterr().err
```

### Content assertions

- `sh -c 'test "$(grep -c "^def test_" tests/examples/game_of_life/test_command_line.py)" -eq 3'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/game_of_life/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/game_of_life/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/game_of_life/test_command_line.py` returns 0

## observation contract

### Input fixtures

- The command with both flags, with neither, and with `--generations -1`.

### Expected runtime signals

- Two `Generation` for the glider over one generation, the first of them the glider.
- Three for the command without flags, the first and the last of them the blinker.

### Expected log substrings

- `cannot be negative: -1` on standard error.

## rules

- 10: the test is named for the module it tests.
- 12: `recorded` is the shared reader of card 101.
- 21: each test calls `main` as the command does and reads the record.

## done criteria

The three tests pass.

## notes

argparse takes `-1` as the value of `--generations` and not as a flag, because the parser has no flag that looks like a negative number (Python documentation, `argparse`, "Arguments containing -").

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
