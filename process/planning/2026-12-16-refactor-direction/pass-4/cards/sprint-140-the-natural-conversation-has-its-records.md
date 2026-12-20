---
id: 140
status: pending
phase: 4
pass_kind: functional
---

# Sprint 140 — the natural conversation has two CI configurations and their records

## scope

`examples/natural_conversation/ci_configuration.py` is created with two runs of the same two stand-ins: `ci_mode`, with the instruments, and `bare`, without. The record script writes `records/ci_mode.record` and `records/bare.record` from them.

## prerequisites

- 014 (the record scripts find an example by its folder)
- 139 (creates `NaturalConversation`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What every `ci_configuration.py` offers" and "Writing a record"
- `src/substrate/examples/ci_configurations.py`
- `examples/natural_conversation/topology.py`, as card 139 creates it

## signal contract

### Emits

- none of its own; the records hold the conversation's events

### Consumes

- the files under `context_files`

### Invariants

- A fresh run of each configuration matches its committed record event for event.

## artifact contract

### Files created

- `examples/natural_conversation/ci_configuration.py`
- `examples/natural_conversation/records/`, its two records written by `scripts/gen_topology_records.py`

### Files modified

- none

### Edits

**`examples/natural_conversation/ci_configuration.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The natural conversation of two stand-ins, with its instruments and bare, and its records."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from examples.prompts import prompt_environment
from substrate import RunResult
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.topology.runtime import RunOptions

from .topology import INSTRUMENTS, NaturalConversation

RECORDS = Path(__file__).parent / "records"
PROMPTS = prompt_environment("examples.natural_conversation", "examples.conversation")
STAND_INS = (DeterministicResponder(seed=0), DeterministicResponder(seed=1))


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    conversation = NaturalConversation(
        *STAND_INS, prompts=PROMPTS, deterministic=True, instruments=INSTRUMENTS
    )
    return await conversation.run(record_root, **options)


async def bare(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    conversation = NaturalConversation(*STAND_INS, prompts=PROMPTS, deterministic=True)
    return await conversation.run(record_root, **options)


RUNS = {"ci_mode": ci_mode, "bare": bare}
```

**`examples/natural_conversation/records/`**: run these two from the root of the repository, in this order, before the assertions, which read the records. No line of a record is typed by hand.

```
uv run --locked --extra dev --python 3.12 python scripts/gen_topology_records.py examples.natural_conversation
git add examples/natural_conversation
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.natural_conversation.ci_configuration import RECORDS, RUNS; assert list(RUNS) == ['ci_mode', 'bare']"`
- `sh -c 'test "$(grep -c "\"kind\":\"Grade\"" examples/natural_conversation/records/ci_mode.record/events-000001.open.jsonl)" -eq 8'`
- `sh -c 'test "$(grep -c "\"kind\":\"Turn\"" examples/natural_conversation/records/bare.record/events-000001.open.jsonl)" -eq 8'`
- `sh -c '! grep -E "\"kind\":\"(CommonGround|Repair|Grade)\"" examples/natural_conversation/records/bare.record/events-000001.open.jsonl'`
- `sh -c '! find examples/natural_conversation/records -name .lock | grep .'`

### Command exit codes

- `sh -c 'uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py --base "$(git write-tree)" examples.natural_conversation'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/natural_conversation` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/natural_conversation` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/natural_conversation` returns 0

## observation contract

### Input fixtures

- The two stand-ins, seeds 0 and 1, over four rounds.

### Expected runtime signals

- `ci_mode`: eight `Turn`, and eight each of `CommonGround`, `Repair` and `Grade`.
- `bare`: eight `Turn` and none of the others.
- The second script finds no difference between two fresh runs and the staged records.

## rules

- 12: the two record scripts write and prove the records.
- 14: each configuration is its own function, and no flag chooses between them.
- 18: the choice of a stand-in and the reading of templates are in this module.

## done criteria

The natural conversation has both committed records, and fresh runs match them.

## notes

Both records are new by design (C9), in the seven ways card 119 lists, and `ci_mode` also because the instruments' Producers are renamed, their inputs are Structs, a Slot holds the event itself, the status of a `Repair` is an Enum, and a `Grade` names its speaker (cards 105 to 107). The form names both records; `bare` takes the place of the folder `natural_conversation_bare/`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and the records it writes, one concept.
