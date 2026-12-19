---
id: 195
status: pending
phase: 4
pass_kind: observation
---

# Sprint 195 — code evolution is tested with a real model

## scope

`tests/examples/code_evolution/test_real_model.py` is created. It runs two generations on a live model and reads from the record that a program of the model passed the gate and was bred from. `test_code_evolution_join.py`, which card 193 replaced, is removed.

## prerequisites

- 010 (creates `model_responder`)
- 016 (creates `require_models`)
- 193 (takes over the test of the old file)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/code_evolution/topology.py`, as card 188 creates it
- `tests/support/ollama_models.py`, as card 016 creates it
- `tests/examples/code_evolution/test_code_evolution_join.py`
- `tests/examples/code_evolution/test_topology.py`, as card 193 creates it

## signal contract

### Emits

- none of its own; the events are the example's

### Consumes

- the files under `context_files`

### Invariants

- That the breeder fires once for each generation, after its last `Fitness`, is checked in `test_topology.py`.

## artifact contract

### Files created

- `tests/examples/code_evolution/test_real_model.py`

### Files modified

- `tests/examples/code_evolution/test_code_evolution_join.py`, removed

### Edits

**`tests/examples/code_evolution/test_real_model.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a live model writes a program that passes the gate and breeds the next ones."""

import pytest

from examples.code_evolution import CodeEvolution
from examples.code_evolution.selection import Selection
from examples.prompts import prompt_environment
from examples.responders import model_responder
from substrate import read_record
from substrate.topologies.coding_flow.task import CodingTask
from tests.support.ollama_models import require_models

pytestmark = pytest.mark.realmodel

_MODEL = "qwen2.5:7b-instruct"
_TASK = CodingTask(
    name="inc",
    spec=(
        "Write `def f(x: int) -> int`, which returns x + 1, in inc.py.\n"
        "Output only the file: a line `# path: inc.py`, then a fenced ```python block."
    ),
    gate="ruff check . && mypy --strict . && python -m pytest -c /dev/null -q",
    fixtures={
        "test_dev.py": "from inc import f\n\n\ndef test_inc() -> None:\n    assert f(1) == 2\n"
    },
    ci_good="",
    ci_bad="",
)


def _payloads(events, kind):
    return [event["payload"] for event in events if event["kind"] == kind]


@pytest.mark.timeout(300)
async def test_a_program_of_the_model_passes_the_gate_and_breeds(tmp_path):
    require_models(_MODEL)
    evolution = CodeEvolution(
        _TASK,
        responders=[model_responder(_MODEL, temperature=0.8, max_tokens=4096)],
        prompts=prompt_environment("examples.code_evolution"),
        selection=Selection(max_generations=2),
        candidates=2,
    )

    await evolution.run(tmp_path)

    events = list(read_record(tmp_path))
    second = [genome for genome in _payloads(events, "Genome") if genome["gen"] == 2]
    assert len(_payloads(events, "Evolved")) == 1
    assert second
    assert all(genome["parent_ids"] for genome in second)
```

**`tests/examples/code_evolution/test_code_evolution_join.py`**: `git rm tests/examples/code_evolution/test_code_evolution_join.py`.

### Content assertions

- `grep -q "pytest.mark.realmodel" tests/examples/code_evolution/test_real_model.py`
- `grep -q "test_a_generation_breeds_once_after_its_last_fitness" tests/examples/code_evolution/test_topology.py`
- `sh -c 'test ! -e tests/examples/code_evolution/test_code_evolution_join.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/code_evolution/test_real_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/code_evolution/test_real_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/code_evolution/test_real_model.py` returns 0

## observation contract

### Input fixtures

- The model `qwen2.5:7b-instruct` in Ollama, and a task of one function.

### Expected runtime signals

- `Evolved`, and a second generation whose programs name parents of the first.

## rules

- 21: the test replaces nothing of the project and reads the record.

## done criteria

The test passes where the model is present, and is skipped, with its reason, where it is not.

## notes

The old example had no test with a real model, and the plan's gate asks for one. A probe of the old topology on this model, with this task, two candidates and two generations, gave four programs that passed and an `Evolved` at cost 14.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
