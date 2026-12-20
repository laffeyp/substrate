---
id: 195
status: pending
phase: 4
pass_kind: observation
---

# Sprint 195 — code evolution is tested with a real model

## scope

`tests/examples/code_evolution/test_real_model.py` is created. It runs two generations on a live model and reads from the record that a program of the model passed the gate and was bred from. It also runs the command with `--model` and reads that this model answered. `test_code_evolution_join.py`, which card 193 replaced, is removed.

## prerequisites

- 008, 010 (create `prompt_environment` and `model_responder`)
- 016 (creates `require_models`)
- 101 (creates `recorded`)
- 192 (creates the command)
- 193 (takes over the test of the old file)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/code_evolution/topology.py` and `command_line.py`, as cards 188 and 192 create them
- `tests/support/ollama_models.py`, as card 016 creates it
- `tests/support/recorded_events.py`, as card 101 creates it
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

from examples.code_evolution import CodeEvolution, Evolved, Genome
from examples.code_evolution.command_line import main
from examples.code_evolution.selection import Selection
from examples.prompts import prompt_environment
from examples.responders import model_responder
from substrate.models.model_call import ModelUsage
from substrate.topologies.coding_flow.task import CodingTask
from tests.support.ollama_models import require_models
from tests.support.recorded_events import recorded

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

    second = [genome for genome in recorded(tmp_path, Genome) if genome.gen == 2]
    assert len(recorded(tmp_path, Evolved)) == 1
    assert second
    assert all(genome.parent_ids for genome in second)


@pytest.mark.timeout(300)
def test_the_command_asks_the_model_it_is_given(tmp_path):
    require_models(_MODEL)
    size = ["--generations", "1", "--candidates", "1"]

    exit_code = main(["--root", str(tmp_path), "--model", _MODEL, *size])

    assert exit_code == 0
    assert [usage.model for usage in recorded(tmp_path, ModelUsage)] == [_MODEL]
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
- From the command, one `ModelUsage`, which names the model.

## rules

- 21: the test replaces nothing of the project and reads the record.

## done criteria

Both tests pass where the model is present, and are skipped, with the reason, where it is not.

## notes

The old example had no test with a real model, and the plan's gate asks for one. A probe of the old topology on this model, with this task, two candidates and two generations, gave four programs that passed and an `Evolved` at cost 14.

The first test hands the class a task of one function, which the model solves; the command has no flag for a task. The second goes through the command, so that a `--model` that does nothing fails it. It does not ask that the model's key-value store pass its gate.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
