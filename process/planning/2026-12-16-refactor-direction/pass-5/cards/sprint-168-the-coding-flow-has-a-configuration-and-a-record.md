---
id: 168
status: pending
phase: 5
pass_kind: functional
---

# Sprint 168 — the coding flow has a CI configuration and a record

## scope

`example_topologies/coding_flow/ci_configuration.py` holds `ci_responders` and `walkthrough_responders`, which leave `topology.py`, and offers `RUNS` and `RECORDS` as every example topology does. The first record of the flow is committed beside it.

## prerequisites

- 166 (writes the class)
- 167 (writes the gate whose summary the record holds)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The example topologies"
- `example_topologies/coding_flow/topology.py` and `__init__.py`, as card 166 leaves them
- `example_topologies/debate/ci_configuration.py`, the pattern
- `example_topologies/responders.py`
- `scripts/gen_topology_records.py`

## signal contract

### Emits

- `Draft`, `ModelUsage`, `Candidate`, `Verdict` and `Solved`, in the new record. They are the flow's own events, and the card declares none.

### Consumes

- the files under `context_files`

### Invariants

- `ci_responders` takes `task` and `n`, and `walkthrough_responders` takes `models`, `temperature` and `max_tokens`, with the same defaults, and each gives the same Responders: `ci_responders` gives none for an `n` below 1.
- `walkthrough_responders` is still found on the face of the package.
- The record is the same on each run.

## artifact contract

### Files created

- `example_topologies/coding_flow/ci_configuration.py`
- `example_topologies/coding_flow/records/ci_mode.record`, by the script of step 4

### Files modified

- `example_topologies/coding_flow/topology.py`, `example_topologies/coding_flow/__init__.py`
- `tests/example_topologies/coding_flow/test_coding_flow.py` and `test_coding_flow_declared.py`, one import each
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, two lines of a tree (checklist F4)

### Edits

1. **`ci_configuration.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The models of the coding flow, stand-ins or live ones, and the place of its record."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Unpack

from example_topologies.responders import model_responder
from substrate import RunResult
from substrate.topology.runtime import RunOptions
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import Responder

from .task import CodingTask, kvstore_task
from .topology import CodingFlow

RECORDS = Path(__file__).parent / "records"
TASK = kvstore_task()


def ci_responders(task: CodingTask, n: int = 3) -> list[Responder]:
    return [
        DeterministicResponder(seed=slot, menu=[task.ci_good if slot == n - 1 else task.ci_bad])
        for slot in range(n)
    ]


def walkthrough_responders(
    models: list[str] | str, *, temperature: float = 0.6, max_tokens: int = 4096
) -> list[Responder]:
    names = [models] if isinstance(models, str) else models
    return [model_responder(name, temperature=temperature, max_tokens=max_tokens) for name in names]


def ci_mode_topology() -> CodingFlow:
    return CodingFlow(
        TASK,
        responders=ci_responders(TASK, n=1),
        n=1,
        environment={**os.environ, "COLUMNS": "80"},
        deterministic=True,
    )


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await ci_mode_topology().run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
```

2. **`topology.py`**. The two functions at its end go, `ci_responders` and `walkthrough_responders`, and so do two imports. Old:

```python
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import ModelRequest, ModelUsage, Responder
from substrate_language_models.ollama.responder import OllamaResponder
```

New:

```python
from substrate_language_models.model_call import ModelRequest, ModelUsage, Responder
```

3. **`__init__.py`**. Old:

```python
from .gate import GateResult, parse_artifacts, run_gate, sanitize_candidate_artifacts
from .task import CodingTask, kvstore_task
from .topology import CodingFlow, walkthrough_responders
```

New:

```python
from .ci_configuration import walkthrough_responders
from .gate import GateResult, parse_artifacts, run_gate, sanitize_candidate_artifacts
from .task import CodingTask, kvstore_task
from .topology import CodingFlow
```

**`test_coding_flow.py`** and **`test_coding_flow_declared.py`**. Old, once in each:

```python
from example_topologies.coding_flow.topology import ci_responders
```

New, in both:

```python
from example_topologies.coding_flow.ci_configuration import ci_responders
```

**`FORM-substrate.md`**, in the tree of "The examples", under `coding_flow/`. Old:

```
    __init__.py
    gate.py
    task.py
    topology.py
```

New:

```
    __init__.py
    ci_configuration.py
    gate.py
    task.py
    topology.py
    records/
```

4. The record:

```
uv run --locked --extra dev --python 3.12 python scripts/gen_topology_records.py example_topologies.coding_flow
git add example_topologies/coding_flow
```

### Content assertions

- `grep -q "def ci_responders" example_topologies/coding_flow/ci_configuration.py`
- `sh -c '! grep -nE "OllamaResponder|DeterministicResponder" example_topologies/coding_flow/topology.py'`
- The record says that the one draft passed, and names no place of this machine:

```
uv run --locked --extra dev --python 3.12 python -c '
from example_topologies.best_of_n import Solved, Verdict
from example_topologies.coding_flow.ci_configuration import RECORDS
from example_topologies.recorded_events import recorded
record = RECORDS / "ci_mode.record"
(verdict,) = recorded(record, Verdict)
assert verdict.passed and "4 passed in <t>s" in verdict.summary and "/" not in verdict.summary
assert recorded(record, Solved) == [Solved(round=1, slot=0)]
'
```

- A fresh run writes the same events: `sh -c 'uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py --base "$(git write-tree)" example_topologies.coding_flow'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check example_topologies/coding_flow tests/example_topologies/coding_flow` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check example_topologies/coding_flow tests/example_topologies/coding_flow` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel" tests/example_topologies/coding_flow tests/test_structure.py research/tests/assay/test_assay_coding.py` returns 0

## observation contract

The script runs the flow with its real gate, ruff, mypy and pytest, and writes what they said. The comparison runs it again.

## rules

- 12: `model_responder` makes the Responder of a named model for every example topology.
- 18: the choice of a model, and the environment of this process, are read in the configuration and not in the topology.

## done criteria

`gen_topology_records.py` finds the flow by its folder.

## notes

The record is new, so no record changes by design (C9). One draft is made, as in `code_evolution/`: three gates side by side end in an order that differs from run to run, and the record would differ with them. The correction of a failed round is shown by the tests and by the command.

pytest fits its line of dots to the width of the terminal, which it reads from `COLUMNS`, so the configuration gives it one. A probe ran today's gate on the good draft: its summary is four lines, and holds no path and no version.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One new module, what leaves another for it, and its record, one concept.
