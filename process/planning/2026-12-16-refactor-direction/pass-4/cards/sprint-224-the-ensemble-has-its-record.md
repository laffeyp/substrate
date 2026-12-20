---
id: 224
status: pending
phase: 4
pass_kind: functional
---

# Sprint 224 — the ensemble has its CI configuration and its record

## scope

`examples/ensemble/ci_configuration.py` is created with the stand-in Responders and the run `ci_mode`: five members, a quorum of three. The record script writes `records/ci_mode.record` from it. This record takes the place of `docs/walkthroughs/records/r1`.

## prerequisites

- 014 (the record scripts find the examples by their folders)
- 223 (creates `Ensemble`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What every `ci_configuration.py` offers" and "Writing a record, and proving it, in a card"
- `examples/ensemble/topology.py`, as card 223 creates it
- `scripts/gen_walkthrough_records.py`, `_gen_r1`

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `Ensemble`

### Consumes

- the files under `context_files`

### Invariants

- The question, the members, their seeds and the quorum are those of `_gen_r1`.
- `docs/walkthroughs/records/` does not change.

## artifact contract

### Files created

- `examples/ensemble/ci_configuration.py`
- `examples/ensemble/records/ci_mode.record/`, written by `scripts/gen_topology_records.py`

### Files modified

- none

### Edits

**`examples/ensemble/ci_configuration.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The ensemble with stand-in Responders, and the folder of its record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from examples.prompts import prompt_environment
from substrate import RunResult
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.model_call import Responder
from substrate.topology.runtime import RunOptions

from .topology import Ensemble

RECORDS = Path(__file__).parent / "records"
QUESTION = "Capital of France?"


def stand_in_members() -> dict[str, Responder]:
    return {
        f"m{seed}": DeterministicResponder(seed=seed, menu=["Paris", "Lyon", "Nice"])
        for seed in range(5)
    }


def stand_in_adjudicator() -> Responder:
    return DeterministicResponder(seed=99, menu=["m0", "m1", "m2"])


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    ensemble = Ensemble(
        QUESTION,
        members=stand_in_members(),
        adjudicator=stand_in_adjudicator(),
        prompts=prompt_environment("examples.ensemble"),
        deterministic=True,
    )
    return await ensemble.run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
```

**`examples/ensemble/records/`**: run the first three commands below, in order. No line of a record is typed by hand.

### Content assertions

- `test -f examples/ensemble/records/ci_mode.record/manifest.json`
- `sh -c 'test "$(grep -hc "\"kind\":\"Verdict\"" examples/ensemble/records/ci_mode.record/*.jsonl)" -eq 1'`
- `sh -c '! grep -hE "ProducerFailed|PredicateQuarantined|InputBuildFailed" examples/ensemble/records/ci_mode.record/*.jsonl'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 python scripts/gen_topology_records.py examples.ensemble` returns 0
- `git add examples/ensemble` returns 0
- `sh -c 'uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py --base "$(git write-tree)" examples.ensemble'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/ensemble/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/ensemble/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/ensemble/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/ensemble` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

### Input fixtures

- Five members with the seeds 0 to 4 and a menu of three cities, and an adjudicator with the seed 99.

### Expected runtime signals

- One `Verdict`, no failed Producer, no quarantined Predicate and no input that could not be built.

## rules

- 11: the scripts know `RECORDS` and `RUNS` of the example.
- 16: the question and the stand-ins are here once; the command line reads them from here.
- 18: the place of the record is named at the edge.

## done criteria

The record is committed, and a fresh run matches it event for event.

## notes

C9: the record is new by design. Against `r1` the kinds of the Producers are `answer-m0` and not `member-m0`, the adjudicator's input is a Struct, the id of the Trigger is `adjudicate-ready-on-candidate`, each answer is preceded by its `ModelUsage`, and the order differs: the five members start, and then their answers come, where in `r1` each member ran to its end before the next started. `r1` was written under an older vocabulary, 0.2, and the old code no longer writes it.

A probe ran the old ensemble six times on this configuration: the six records did not diverge.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file and the record it writes, one concept.
