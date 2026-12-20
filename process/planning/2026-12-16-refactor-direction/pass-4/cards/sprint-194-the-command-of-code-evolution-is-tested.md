---
id: 194
status: pending
phase: 4
pass_kind: observation
---

# Sprint 194 — the command of code evolution is tested

## scope

`tests/examples/code_evolution/test_command_line.py` is created. `tests/examples/test_code_evolution_declared.py`, which card 193 replaced, is removed.

## prerequisites

- 101 (creates `recorded`)
- 192 (creates the command)
- 193 (takes over the tests of the old file)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/code_evolution/command_line.py`, as card 192 creates it
- `tests/support/recorded_events.py`, as card 101 creates it
- `tests/examples/test_code_evolution_declared.py`
- `tests/examples/code_evolution/test_topology.py`, as card 193 creates it

## signal contract

### Emits

- none of its own; the events are the example's

### Consumes

- the files under `context_files`

### Invariants

- The kinds, ids, View names and the cost the old file checked are checked in `test_topology.py`.

## artifact contract

### Files created

- `tests/examples/code_evolution/test_command_line.py`

### Files modified

- `tests/examples/test_code_evolution_declared.py`, removed

### Edits

**`tests/examples/code_evolution/test_command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of code evolution runs the generations and candidates it is given."""

import pytest

from examples.code_evolution import Evolved, Genome
from examples.code_evolution.command_line import main
from tests.support.recorded_events import recorded


def test_the_command_runs_the_generations_and_candidates_it_is_given(tmp_path):
    exit_code = main(["--root", str(tmp_path), "--generations", "1", "--candidates", "2"])

    genomes = sorted((genome.gen, genome.slot) for genome in recorded(tmp_path, Genome))
    assert exit_code == 0
    assert genomes == [(1, 0), (1, 1)]
    assert recorded(tmp_path, Evolved)


@pytest.mark.parametrize(
    ("flag", "number", "message"),
    [
        ("--generations", "0", "max_generations must be >= 1, got 0"),
        ("--candidates", "0", "candidates must be >= 1, got 0"),
        ("--elite-size", "-1", "elite_size must be >= 0, got -1"),
        ("--patience", "0", "patience must be >= 1, got 0"),
    ],
)
def test_a_number_the_search_cannot_keep_to_is_a_usage_error(
    tmp_path, capsys, flag, number, message
):
    with pytest.raises(SystemExit):
        main(["--root", str(tmp_path), flag, number])

    assert message in capsys.readouterr().err
```

**`tests/examples/test_code_evolution_declared.py`**: `git rm tests/examples/test_code_evolution_declared.py`.

### Content assertions

- `sh -c 'test ! -e tests/examples/test_code_evolution_declared.py'`
- `grep -q "test_the_names_of_the_parts_are_fixed" tests/examples/code_evolution/test_topology.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/code_evolution/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/code_evolution/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/code_evolution/test_command_line.py` returns 0

## observation contract

### Input fixtures

- The command with one generation of two candidates, on the stand-in, and with four numbers that are refused.

### Expected runtime signals

- Two genomes of generation 1, and `Evolved`; a usage error for each refused number.

## rules

- 21: the test calls `main` as `__main__.py` does, and reads the record.

## done criteria

The two tests, five cases in all, pass, and the old file is gone.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
