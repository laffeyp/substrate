---
id: 184
status: pending
phase: 4
pass_kind: observation
---

# Sprint 184 — recursive decomposition is tested with a real model

## scope

`tests/examples/recursive_decomposition/test_real_model.py` is created. It runs the decomposition on a live model and reads from the record that the last depth was reached and solved.

## prerequisites

- 010 (creates `model_responder`)
- 016 (creates `require_models`)
- 101 (creates `recorded`)
- 177, 178 (the class and its template)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/recursive_decomposition/topology.py`, as card 177 creates it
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

from examples.prompts import prompt_environment
from examples.recursive_decomposition import (
    RecursiveDecomposition,
    SolutionReached,
    SubtaskProposed,
)
from examples.responders import model_responder
from tests.support.ollama_models import require_models
from tests.support.recorded_events import recorded

pytestmark = pytest.mark.realmodel

_MODEL = "llama3.2:1b"


@pytest.mark.timeout(180)
async def test_the_model_solves_the_subtasks_of_the_last_depth(tmp_path):
    require_models(_MODEL)
    decomposition = RecursiveDecomposition(
        "build an auth feature",
        solver=model_responder(_MODEL),
        prompts=prompt_environment("examples.recursive_decomposition"),
        depth=2,
        fanout=2,
    )

    await decomposition.run(tmp_path)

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

- Subtasks down to depth 2, and a `SolutionReached` from the model.

## rules

- 21: the test replaces nothing of the project and reads the record.

## done criteria

The test passes where the model is present, and is skipped, with its reason, where it is not.

## notes

It is `test_recursion_reaches_depth_bound`, with its model and its numbers.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
