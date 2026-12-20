---
id: 184
status: pending
phase: 4
pass_kind: observation
---

# Sprint 184 — recursive decomposition is tested with a real model

## scope

`tests/examples/recursive_decomposition/test_real_model.py` is created. It runs the command with `--model` on a live model and reads from the record that this model answered, and that the last depth was reached and solved.

## prerequisites

- 016 (creates `require_models`)
- 101 (creates `recorded`)
- 181 (creates the command)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/recursive_decomposition/topology.py` and `command_line.py`, as cards 177 and 181 create them
- `tests/support/ollama_models.py`, as card 016 creates it
- `tests/support/recorded_events.py`, as card 101 creates it
- `tests/examples/test_real_model_demos.py`, lines 160–174

## signal contract

### Emits

- none of its own; the events are the example's

### Consumes

- the files under `context_files`

### Invariants

- `tests/examples/test_real_model_demos.py` does not change; the closing group removes it.

## artifact contract

### Files created

- `tests/examples/recursive_decomposition/test_real_model.py`

### Files modified

- none

### Edits

**`tests/examples/recursive_decomposition/test_real_model.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a live model solves the subtasks of the last depth and no others."""

import pytest

from examples.recursive_decomposition import SolutionReached, SubtaskProposed
from examples.recursive_decomposition.command_line import main
from substrate.models.model_call import ModelUsage
from tests.support.ollama_models import require_models
from tests.support.recorded_events import recorded

pytestmark = pytest.mark.realmodel

_MODEL = "llama3.2:1b"


@pytest.mark.timeout(180)
def test_the_model_solves_the_subtasks_of_the_last_depth(tmp_path):
    require_models(_MODEL)

    exit_code = main(["--root", str(tmp_path), "--model", _MODEL, "--depth", "2", "--fanout", "2"])

    assert exit_code == 0
    assert {usage.model for usage in recorded(tmp_path, ModelUsage)} == {_MODEL}
    assert max(subtask.depth for subtask in recorded(tmp_path, SubtaskProposed)) == 2
    assert recorded(tmp_path, SolutionReached)
```

### Content assertions

- `grep -q "pytest.mark.realmodel" tests/examples/recursive_decomposition/test_real_model.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/recursive_decomposition/test_real_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/recursive_decomposition/test_real_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/recursive_decomposition/test_real_model.py` returns 0

## observation contract

### Input fixtures

- The model `llama3.2:1b` in Ollama.

### Expected runtime signals

- Subtasks down to depth 2, a `SolutionReached`, and no `ModelUsage` but the named model's.

## rules

- 21: the test replaces nothing of the project and reads the record.

## done criteria

The test passes where the model is present, and is skipped, with its reason, where it is not.

## notes

It is `test_recursion_reaches_depth_bound`, with its model and its numbers. It goes through the command, so that a `--model` that does nothing fails it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
