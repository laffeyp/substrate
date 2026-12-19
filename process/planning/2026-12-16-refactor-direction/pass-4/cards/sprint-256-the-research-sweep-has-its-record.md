---
id: 256
status: pending
phase: 4
pass_kind: functional
---

# Sprint 256 — the research sweep has its CI configuration and its record

## scope

`examples/research_sweep/ci_configuration.py` is created with three stand-in Responders, three short documents and the run `ci_mode`. The record script writes `records/ci_mode.record` from it.

## prerequisites

- 014 (the record scripts find the examples by their folders)
- 255 (creates `ResearchSweep`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What every `ci_configuration.py` offers" and "Writing a record, and proving it, in a card"
- `examples/research_sweep/topology.py`, as card 255 creates it
- `../substrate-ui/tests/orchestration/applications/application_ci_topologies.py`, `research_sweep_ci`

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `ResearchSweep`

### Consumes

- the files under `context_files`

### Invariants

- The question, the documents and the seeds are those of `research_sweep_ci`.
- The record in substrate-ui does not change.

## artifact contract

### Files created

- `examples/research_sweep/ci_configuration.py`
- `examples/research_sweep/records/ci_mode.record/`, written by `scripts/gen_topology_records.py`

### Files modified

- none

### Edits

**`examples/research_sweep/ci_configuration.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The research sweep with stand-in Responders and three documents, and its record's folder."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from examples.prompts import prompt_environment
from substrate import RunResult
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.topology.runtime import RunOptions

from .topology import Document, ResearchSweep

RECORDS = Path(__file__).parent / "records"
QUESTION = "what is 40 plus 2?"
DOCUMENTS = (
    Document("doc_a", "The answer to 40 plus 2 is 42, per the arithmetic table."),
    Document("doc_b", "42 is the sum of 40 and 2."),
    Document("doc_c", "See doc_a for the sum of 40 and 2."),
)
STAND_IN_READER = DeterministicResponder(seed=21)
STAND_IN_CRITIC = DeterministicResponder(seed=22)
STAND_IN_SYNTHESIZER = DeterministicResponder(seed=23)


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    sweep = ResearchSweep(
        QUESTION,
        DOCUMENTS,
        reader=STAND_IN_READER,
        critic=STAND_IN_CRITIC,
        synthesizer=STAND_IN_SYNTHESIZER,
        prompts=prompt_environment("examples.research_sweep"),
        deterministic=True,
    )
    return await sweep.run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
```

**`examples/research_sweep/records/`**: run the first three commands below, in order. No line of a record is typed by hand.

### Content assertions

- `test -f examples/research_sweep/records/ci_mode.record/manifest.json`
- `sh -c 'test "$(grep -hc "\"kind\":\"Finding\"" examples/research_sweep/records/ci_mode.record/*.jsonl)" -eq 3'`
- `sh -c 'test "$(grep -hc "\"kind\":\"Synthesis\"" examples/research_sweep/records/ci_mode.record/*.jsonl)" -eq 1'`
- `sh -c '! grep -hE "\"kind\":\"substrate.(ProducerFailed|PredicateQuarantined|InputBuildFailed)\"" examples/research_sweep/records/ci_mode.record/*.jsonl'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 python scripts/gen_topology_records.py examples.research_sweep` returns 0
- `git add examples/research_sweep` returns 0
- `sh -c 'uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py --base "$(git write-tree)" examples.research_sweep'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/research_sweep/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/research_sweep/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/research_sweep/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/research_sweep` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

### Input fixtures

- Three documents of one sentence, and Responders with the seeds 21, 22 and 23.

### Expected runtime signals

- Three `Finding`, one `Gaps` and one `Synthesis`.

## rules

- 11: the scripts know `RECORDS` and `RUNS` of the example.
- 16: the question, the documents and the stand-ins are here once; the command line reads them from here.

## done criteria

The record is committed, and a fresh run matches it event for event.

## notes

C9: the example had no record in this repository; its old module has one in substrate-ui, which stays with it until pass 5. The new one differs in the names that card 255 lists and in the inputs, which are Structs.

A `DeterministicResponder` keeps nothing between calls, so the three can stand at module level.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file and the record it writes, one concept.
