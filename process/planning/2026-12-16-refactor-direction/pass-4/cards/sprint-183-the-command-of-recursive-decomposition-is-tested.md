---
id: 183
status: pending
phase: 4
pass_kind: observation
---

# Sprint 183 — the command of recursive decomposition is tested

## scope

`tests/examples/recursive_decomposition/test_command_line.py` is created. `tests/examples/test_recursive_decomposition_declared.py`, which card 182 replaced, is removed.

## prerequisites

- 101 (creates `recorded`)
- 181 (creates the command)
- 182 (takes over the test of the names)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/recursive_decomposition/command_line.py`, as card 181 creates it
- `tests/support/recorded_events.py`, as card 101 creates it
- `tests/examples/test_recursive_decomposition_declared.py`
- `tests/examples/recursive_decomposition/test_topology.py`, as card 182 creates it

## signal contract

### Emits

- none of its own; the events are the example's

### Consumes

- the files under `context_files`

### Invariants

- The kinds and ids the old file checked are checked by `test_the_names_of_producers_and_triggers_are_fixed`.

## artifact contract

### Files created

- `tests/examples/recursive_decomposition/test_command_line.py`

### Files modified

- `tests/examples/test_recursive_decomposition_declared.py`, removed

### Edits

**`tests/examples/recursive_decomposition/test_command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of recursive decomposition runs with the numbers it is given."""

import pytest

from examples.recursive_decomposition import DepthBudgetExceeded, SolutionReached
from examples.recursive_decomposition.command_line import main
from tests.support.recorded_events import recorded


def test_the_command_cuts_the_task_to_the_depth_and_fanout_it_is_given(tmp_path):
    exit_code = main(["--root", str(tmp_path), "--depth", "2", "--fanout", "3"])

    assert exit_code == 0
    assert len(recorded(tmp_path, SolutionReached)) == 9


@pytest.mark.parametrize(("budget", "stopped"), [("0", 2), ("1", 4)])
def test_the_command_stops_at_the_depth_budget_it_is_given(tmp_path, budget, stopped):
    exit_code = main(["--root", str(tmp_path), "--depth", "5", "--depth-budget", budget])

    assert exit_code == 0
    assert recorded(tmp_path, SolutionReached) == []
    assert len(recorded(tmp_path, DepthBudgetExceeded)) == stopped


@pytest.mark.parametrize(
    ("flag", "number", "message"),
    [
        ("--depth", "0", "depth must be >= 1, got 0"),
        ("--fanout", "0", "fanout must be >= 1, got 0"),
        ("--depth-budget", "-1", "depth_budget must be >= 0, got -1"),
    ],
)
def test_a_number_the_example_cannot_keep_to_is_a_usage_error(
    tmp_path, capsys, flag, number, message
):
    with pytest.raises(SystemExit):
        main(["--root", str(tmp_path), flag, number])

    assert message in capsys.readouterr().err
```

**`tests/examples/test_recursive_decomposition_declared.py`**: `git rm tests/examples/test_recursive_decomposition_declared.py`.

### Content assertions

- `sh -c 'test ! -e tests/examples/test_recursive_decomposition_declared.py'`
- `grep -q "test_the_names_of_producers_and_triggers_are_fixed" tests/examples/recursive_decomposition/test_topology.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/recursive_decomposition/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/recursive_decomposition/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/recursive_decomposition/test_command_line.py` returns 0

## observation contract

### Input fixtures

- The command with a depth of 2 and a fan-out of 3, with a depth of 5 over budgets of 0 and 1, and with three numbers that are refused.

### Expected runtime signals

- Nine solutions in the first run; over the budgets none, and two and four `DepthBudgetExceeded`; a usage error for each refused number.

## rules

- 21: the test calls `main` as `__main__.py` does, and reads the record.

## done criteria

The three tests, six cases in all, pass, and the old file is gone.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
