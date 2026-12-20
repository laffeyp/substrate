---
id: 126
status: pending
phase: 4
pass_kind: functional
---

# Sprint 126 — the prisoner's dilemma has a CI configuration and its record

## scope

`examples/prisoners_dilemma/ci_configuration.py` is created: the dilemma with two stand-ins that answer from a menu, and the place of its record. The record script writes `records/ci_mode.record` from it.

## prerequisites

- 014 (the record scripts find an example by its folder)
- 125 (creates `PrisonersDilemma`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What every `ci_configuration.py` offers" and "Writing a record"
- `src/substrate/examples/prisoners_dilemma.py`, `prisoners_dilemma_topology`
- `src/substrate/models/deterministic_responder.py`
- `examples/prisoners_dilemma/topology.py`, as card 125 creates it

## signal contract

### Emits

- none of its own; the record holds the dilemma's `Turn`s and `Decision`s

### Consumes

- the files under `context_files`

### Invariants

- A fresh run matches the committed record event for event.

## artifact contract

### Files created

- `examples/prisoners_dilemma/ci_configuration.py`
- `examples/prisoners_dilemma/records/ci_mode.record/`, written by `scripts/gen_topology_records.py`

### Files modified

- none

### Edits

**`examples/prisoners_dilemma/ci_configuration.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The prisoner's dilemma between two stand-ins that call no model, and the place of its record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from examples.prompts import prompt_environment
from substrate import RunResult
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.topology.runtime import RunOptions

from .topology import PrisonersDilemma

RECORDS = Path(__file__).parent / "records"
PROMPTS = prompt_environment("examples.prisoners_dilemma", "examples.conversation")
ANSWERS = ["STAY SILENT", "TALK"]
STAND_INS = (
    DeterministicResponder(seed=0, menu=ANSWERS),
    DeterministicResponder(seed=1, menu=ANSWERS),
)


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    dilemma = PrisonersDilemma(*STAND_INS, prompts=PROMPTS, deterministic=True)
    return await dilemma.run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
```

**`examples/prisoners_dilemma/records/ci_mode.record/`**: run these two from the root of the repository, in this order, before the assertions, which read the record. No line of the record is typed by hand.

```
uv run --locked --extra dev --python 3.12 python scripts/gen_topology_records.py examples.prisoners_dilemma
git add examples/prisoners_dilemma
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.prisoners_dilemma.ci_configuration import RECORDS, RUNS; assert list(RUNS) == ['ci_mode']"`
- `sh -c 'test "$(grep -c "\"kind\":\"Decision\"" examples/prisoners_dilemma/records/ci_mode.record/events-000001.open.jsonl)" -eq 2'`
- `sh -c '! find examples/prisoners_dilemma/records -name .lock | grep .'`

### Command exit codes

- `sh -c 'uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py --base "$(git write-tree)" examples.prisoners_dilemma'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/prisoners_dilemma` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/prisoners_dilemma` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/prisoners_dilemma` returns 0

## observation contract

### Input fixtures

- The two stand-ins, seeds 0 and 1, each answering from the same menu of two.

### Expected runtime signals

- Two `Turn` and two `Decision`, then `substrate.RunFinalised`. The second script finds no difference between a fresh run and the staged record.

## rules

- 12: the two record scripts write and prove the record.
- 16: the stand-ins and the prompts are stated once, and `command_line.py` takes them from here.
- 18: the choice of a stand-in and the reading of templates are in this module.

## done criteria

The dilemma has a committed CI record that a fresh run matches.

## notes

The record is new by design (C9), in the seven ways card 119 lists, and in the schema of `Decision`, whose `choice` is now an Enum of two words. The stand-in picks from the menu by the whole prompt, the system prompt included, so a prisoner's choice may differ from the old record's; every answer of the menu is a decision.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and the record it writes, one concept.
