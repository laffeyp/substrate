---
id: 119
status: pending
phase: 4
pass_kind: functional
---

# Sprint 119 — the debate has a CI configuration and its record

## scope

`examples/debate/ci_configuration.py` is created: the debate with two stand-ins, and the place of its record. The record script writes `records/ci_mode.record` from it.

## prerequisites

- 014 (the record scripts find an example by its folder)
- 118 (creates `Debate`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What every `ci_configuration.py` offers" and "Writing a record"
- `src/substrate/examples/conversation/engine.py`, `speakers`
- `examples/debate/topology.py`, as card 118 creates it

## signal contract

### Emits

- none of its own; the record holds the debate's `Turn`s

### Consumes

- the files under `context_files`

### Invariants

- A fresh run matches the committed record event for event.

## artifact contract

### Files created

- `examples/debate/ci_configuration.py`
- `examples/debate/records/ci_mode.record/`, written by `scripts/gen_topology_records.py`

### Files modified

- none

### Edits

**`examples/debate/ci_configuration.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The debate between two stand-ins that call no model, and the place of its record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from examples.prompts import prompt_environment
from substrate import RunResult
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.topology.runtime import RunOptions

from .topology import Debate

RECORDS = Path(__file__).parent / "records"
PROMPTS = prompt_environment("examples.debate", "examples.conversation")
STAND_INS = (DeterministicResponder(seed=0), DeterministicResponder(seed=1))


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    debate = Debate(*STAND_INS, prompts=PROMPTS, deterministic=True)
    return await debate.run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
```

**`examples/debate/records/ci_mode.record/`**: run these two from the root of the repository, in this order, before the assertions, which read the record. No line of the record is typed by hand.

```
uv run --locked --extra dev --python 3.12 python scripts/gen_topology_records.py examples.debate
git add examples/debate
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.debate.ci_configuration import RECORDS, RUNS; assert list(RUNS) == ['ci_mode']"`
- `sh -c 'test "$(grep -c "\"kind\":\"Turn\"" examples/debate/records/ci_mode.record/events-000001.open.jsonl)" -eq 6'`
- `sh -c '! find examples/debate/records -name .lock | grep .'`

### Command exit codes

- `sh -c 'uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py --base "$(git write-tree)" examples.debate'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/debate` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/debate` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/debate` returns 0

## observation contract

### Input fixtures

- The two stand-ins, seeds 0 and 1.

### Expected runtime signals

- Six `Turn`, then `substrate.RunFinalised`. The second script finds no difference between a fresh run and the staged record.

## rules

- 12: the two record scripts write and prove the record; nothing here does it again.
- 16: the stand-ins and the prompts are stated once, and `command_line.py` takes them from here.
- 18: the choice of a stand-in and the reading of templates are in this module.

## done criteria

The debate has a committed CI record that a fresh run matches.

## notes

The record is new by design (C9). It differs from the old one in seven ways:

- The input of a speaker is `TurnRequest`.
- The View has its standard name.
- The Triggers stand in the order of the speakers.
- The stand-ins' texts are drawn from the system prompt as well as the turn.
- A speaker declares no `Converged`.
- The termination is `quiescence` alone.
- The body's recorded name is `_turn_body.<locals>.speaker`, where it was `_speaker_factory.<locals>.speaker`.

The old record stays in `src/substrate/examples/debate/` until the closing group.

A `DeterministicResponder` keeps nothing between calls, so one pair serves every run.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and the record it writes, one concept.
