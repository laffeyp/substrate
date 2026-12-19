---
id: 291
status: pending
phase: 4
pass_kind: functional
---

# Sprint 291 — word count has its record

## scope

`examples/word_count/ci_configuration.py` is created with three short documents and the run that counts them in two partitions. The record script writes `records/ci_mode.record` from it.

## prerequisites

- 014 (the record scripts find the examples by their folders)
- 289 (creates `examples/word_count/topology.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What every `ci_configuration.py` offers" and "Writing a record, and proving it, in a card"
- `examples/word_count/topology.py`, as card 289 creates it

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `WordCount`

### Consumes

- the files under `context_files`

### Invariants

- The run reads no file, so its record is the same on every machine.

## artifact contract

### Files created

- `examples/word_count/ci_configuration.py`
- `examples/word_count/records/ci_mode.record/`, written by `scripts/gen_topology_records.py`

### Files modified

- none

### Edits

**`examples/word_count/ci_configuration.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The run of the word count that has a committed record, and the folder of the record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from substrate import RunResult
from substrate.topology.runtime import RunOptions

from .topology import Document, WordCount

RECORDS = Path(__file__).parent / "records"

DOCUMENTS = (
    Document(name="jump", text="The quick brown fox jumps over the lazy dog."),
    Document(name="wake", text="The dog wakes. The fox is quick, and the dog is not."),
    Document(name="rest", text="A fox rests, a dog rests."),
)


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await WordCount(DOCUMENTS, partitions=2).run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
```

**`examples/word_count/records/`**: run the first three commands below, in order. No line of a record is typed by hand.

### Content assertions

- `test -f examples/word_count/records/ci_mode.record/manifest.json`
- `sh -c 'test "$(grep -hc "\"kind\":\"Mapped\"" examples/word_count/records/ci_mode.record/*.jsonl)" -eq 3'`
- `sh -c 'test "$(grep -hc "\"kind\":\"Reduced\"" examples/word_count/records/ci_mode.record/*.jsonl)" -eq 2'`
- `sh -c '! grep -hE "ProducerFailed|PredicateQuarantined|InputBuildFailed" examples/word_count/records/*/*.jsonl'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 python scripts/gen_topology_records.py examples.word_count` returns 0
- `git add examples/word_count` returns 0
- `sh -c 'uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py --base "$(git write-tree)" examples.word_count'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/word_count/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/word_count/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/word_count/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/word_count` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

### Input fixtures

- `DOCUMENTS`, three texts of one to two sentences.

### Expected runtime signals

- Three `Mapped`, two `Shuffled` and two `Reduced`.
- No failed Producer, no quarantined Predicate and no input that could not be built.

## rules

- 11: the scripts know `RECORDS` and `RUNS` and nothing else of the example.
- 18: the place of the record is named here, at the edge.

## done criteria

The record is committed, and a fresh run matches it event for event.

## notes

C9: the record is new, because the example is new.

The mappers run at once and in one event loop, and none waits for anything outside it, so they take their turns in the same order each time.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file and the record it writes, one concept.
