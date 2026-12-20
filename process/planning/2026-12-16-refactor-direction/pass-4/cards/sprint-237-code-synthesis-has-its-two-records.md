---
id: 237
status: pending
phase: 4
pass_kind: functional
---

# Sprint 237 — code synthesis has its CI configuration and its two records

## scope

`examples/code_synthesis/ci_configuration.py` is created with a stand-in writer of two functions and the run `ci_mode`. The record script writes `records/ci_mode.record` and, from the run inside it, `records/ci_mode_inner.record`. They take the place of `docs/walkthroughs/records/r3` and `r3-inner`.

## prerequisites

- 014 (the record scripts write a run that holds another's record)
- 236 (creates `CodeSynthesis`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What every `ci_configuration.py` offers" and "Writing a record, and proving it, in a card"
- `examples/code_synthesis/topology.py` and `examples/code_synthesis/writing.py`, as cards 236 and 235 create them
- `scripts/gen_walkthrough_records.py`, `_gen_r3`

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `CodeSynthesis` and `CheckedWriting`

### Consumes

- the files under `context_files`

### Invariants

- The code that is written is that of `_gen_r3`, character for character.
- `docs/walkthroughs/records/` does not change.

## artifact contract

### Files created

- `examples/code_synthesis/ci_configuration.py`
- `examples/code_synthesis/records/ci_mode.record/` and `examples/code_synthesis/records/ci_mode_inner.record/`, written by `scripts/gen_topology_records.py`

### Files modified

- none

### Edits

**`examples/code_synthesis/ci_configuration.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Code synthesis with a stand-in writer, and the folder of its two records."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from examples.prompts import prompt_environment
from substrate import RunResult
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.model_call import Responder
from substrate.topology.runtime import RunOptions

from .topology import CodeSynthesis

RECORDS = Path(__file__).parent / "records"
TASK = "two functions: add(a,b) returning a+b, and mul(a,b) returning a*b"
CODE = "def add(a, b):\n    return a + b\ndef mul(a, b):\n    return a * b\n"


def stand_in_writer() -> Responder:
    return DeterministicResponder(menu=[CODE])


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    synthesis = CodeSynthesis(
        TASK,
        writer=stand_in_writer(),
        prompts=prompt_environment("examples.code_synthesis"),
        inner_record=record_root.with_name("ci_mode_inner.record"),
        deterministic=True,
    )
    return await synthesis.run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
```

**`examples/code_synthesis/records/`**: run the first three commands below, in order. No line of a record is typed by hand.

### Content assertions

- A function is checked before the last chunk is written:

```
uv run --locked --extra dev --python 3.12 python -c '
from substrate import read_record
record = "examples/code_synthesis/records/ci_mode_inner.record"
kinds = [event["kind"] for event in read_record(record)]
last_chunk = max(place for place, kind in enumerate(kinds) if kind == "CodeChunk")
assert kinds.index("DeclarationChecked") < last_chunk
'
```

- `sh -c 'test "$(grep -hc "\"kind\":\"OuterArtifact\"" examples/code_synthesis/records/ci_mode.record/*.jsonl)" -eq 1'`
- `sh -c 'test "$(grep -hc "\"kind\":\"DeclarationChecked\"" examples/code_synthesis/records/ci_mode_inner.record/*.jsonl)" -eq 2'`
- `grep -q '"declarations":2' examples/code_synthesis/records/ci_mode.record/events-000001.open.jsonl`
- `sh -c '! grep -hE "\"kind\":\"substrate.(ProducerFailed|PredicateQuarantined|InputBuildFailed)\"" examples/code_synthesis/records/*/*.jsonl'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 python scripts/gen_topology_records.py examples.code_synthesis` returns 0
- `git add examples/code_synthesis` returns 0
- `sh -c 'uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py --base "$(git write-tree)" examples.code_synthesis'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/code_synthesis/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/code_synthesis/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/code_synthesis/ci_configuration.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/code_synthesis` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

### Input fixtures

- The 64 characters of `add` and `mul`, streamed in seven chunks of ten characters at most, whose ends fall inside the functions.

### Expected runtime signals

- In the inner record seven `CodeChunk`, two `Declaration`, two `DeclarationChecked`, the first of them before the last `CodeChunk`, one `ModelUsage` and one `ArtifactReady`; in the outer one `OuterArtifact` with two declarations.

## rules

- 11: the scripts find the inner record in the folder; `RUNS` does not list it.
- 16: the task and the code are here once.

## done criteria

Both records are committed, and a fresh run matches them event for event.

## notes

C9: the records are new by design. Against `r3` and `r3-inner` the chunks have an equal length and say which is last, a function is checked while the next is still being written, the writer's `ModelUsage` comes first, `DeclarationChecked` takes the place of `TypecheckOk`, the artifact counts two declarations and not one, and the outer input is the name of the inner record and not its path.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file and the records it writes, one concept.
