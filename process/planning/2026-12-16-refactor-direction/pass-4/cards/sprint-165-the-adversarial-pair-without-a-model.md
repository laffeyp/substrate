---
id: 165
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 165 — the adversarial pair runs without a model

## scope

`examples/adversarial_pair/ci_configuration.py` is created. It holds the two stand-ins for the models, the place of the records and the run `ci_mode`.

## prerequisites

- 161, 162, 163 (the class and the templates it renders)
- 008 (creates `examples/prompts.py`)
- 014 (the record scripts read `RECORDS` and `RUNS`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What every `ci_configuration.py` offers"
- `examples/adversarial_pair/topology.py`, as card 161 creates it

## signal contract

### Emits

- `Artifact`, `Challenge`, `ModelUsage`, when `ci_mode` is run

### Consumes

- the files under `context_files`

### Invariants

- The seeds and the number of attempts are those of the old configuration: 1, 2 and 3.

## artifact contract

### Files created

- `examples/adversarial_pair/ci_configuration.py`

### Files modified

- none

### Edits

**`examples/adversarial_pair/ci_configuration.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The adversarial pair with stand-ins for its two models, and the place of its record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from examples.prompts import prompt_environment
from substrate import RunResult
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.topology.runtime import RunOptions

from .topology import AdversarialPair

RECORDS = Path(__file__).parent / "records"

WRITER = DeterministicResponder(seed=1)
FINDER = DeterministicResponder(seed=2)


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    pair = AdversarialPair(
        writer=WRITER,
        finder=FINDER,
        prompts=prompt_environment("examples.adversarial_pair"),
        deterministic=True,
    )
    return await pair.run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
```

### Content assertions

- `sh -c 'd="$(mktemp -d)" && uv run --locked --extra dev --python 3.12 python -c "import asyncio, sys; from pathlib import Path; from examples.adversarial_pair.ci_configuration import ci_mode; assert asyncio.run(ci_mode(Path(sys.argv[1]))).status.value == \"finalised\"" "$d"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/adversarial_pair/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/adversarial_pair/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/adversarial_pair/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/adversarial_pair` returns 0

## observation contract

Card 166 writes and compares the record.

## rules

- 12: `DeterministicResponder` is the stand-in the project has.
- 18: the choice of the Responders and the reading of the templates are here, at the edge.

## done criteria

`ci_mode` runs the pair to its end with no model.

## notes

The stand-ins have names because the command line also uses them when no model is given.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names the example's own events.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in the next card.
- [x] One file, one concept.
