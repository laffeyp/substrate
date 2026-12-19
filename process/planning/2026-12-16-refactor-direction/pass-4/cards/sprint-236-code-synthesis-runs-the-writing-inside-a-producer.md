---
id: 236
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 236 — code synthesis runs the writing inside a Producer

## scope

`examples/code_synthesis/topology.py` is created with `class CodeSynthesis(Topology)`. Its one Producer runs `CheckedWriting` into a record of its own and lets one event out, the finished artifact. `examples/code_synthesis/__init__.py` names the class and that event.

## prerequisites

- 235 (creates `CheckedWriting` and the package's face)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What every `ci_configuration.py` offers", the run that holds another's record
- `src/substrate/examples/spec_references/codesynth.py`, lines 155–169
- `src/substrate/producer/topology_producer.py`
- `examples/code_synthesis/writing.py` and `examples/code_synthesis/__init__.py`, as card 235 creates them

## signal contract

### Emits

- no tag of the vocabulary; the Topology's own event is `OuterArtifact`, with the field it has today

### Consumes

- the files under `context_files`

### Invariants

- No inner event but the exported one reaches the outer record.
- The outer record holds the name of the inner one and not its path.

## artifact contract

### Files created

- `examples/code_synthesis/topology.py`

### Files modified

- `examples/code_synthesis/__init__.py`

### Edits

**`examples/code_synthesis/topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A Topology that runs the writing of code inside a Producer and lets the artifact out."""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path

from jinja2 import Environment
from msgspec import Struct

from substrate import Export, Initial, Topology, topology_producer
from substrate.models.model_call import Responder

from .writing import ArtifactReady, CheckedWriting


class OuterArtifact(Struct, frozen=True):
    declarations: int


class ProducerName(StrEnum):
    CHECKED_WRITING = "checked-writing"


class CodeSynthesis(Topology):
    def __init__(
        self,
        task: str,
        *,
        writer: Responder,
        prompts: Environment,
        inner_record: Path,
        deterministic: bool = False,
    ) -> None:
        artifact = Export(
            ArtifactReady,
            OuterArtifact,
            lambda ready: OuterArtifact(declarations=ready.declarations),
        )
        writing = topology_producer(
            CheckedWriting(task, writer=writer, prompts=prompts, deterministic=deterministic),
            (artifact,),
            record_root=inner_record.with_name,
            name=ProducerName.CHECKED_WRITING,
            deterministic=deterministic,
        )
        super().__init__(producers=(writing,), initial=(Initial(writing, inner_record.name),))
```

**`examples/code_synthesis/__init__.py`**, from the first import to the end of the file, as card 235 leaves it. Old:

```python
from .writing import ArtifactReady, CheckedWriting, CodeChunk, Declaration, DeclarationChecked

__all__ = [
    "ArtifactReady",
    "CheckedWriting",
    "CodeChunk",
    "Declaration",
    "DeclarationChecked",
]
```

New:

```python
from .topology import CodeSynthesis, OuterArtifact
from .writing import ArtifactReady, CheckedWriting, CodeChunk, Declaration, DeclarationChecked

__all__ = [
    "ArtifactReady",
    "CheckedWriting",
    "CodeChunk",
    "CodeSynthesis",
    "Declaration",
    "DeclarationChecked",
    "OuterArtifact",
]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.code_synthesis import CodeSynthesis, OuterArtifact"`
- `sh -c '! grep -nE "Embedded|dataclass|\bAny\b" examples/code_synthesis/topology.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/code_synthesis` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/code_synthesis` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/code_synthesis` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/code_synthesis` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 238 observes the two records: what crosses, and what stays.

## rules

- 11: the outer run knows the inner one by its class and one event.
- 12: `topology_producer` and `Export` take the place of the deprecated `Embedded`.
- 16: the place of the inner record is one value, from which its name is read.
- 18: the place is handed in; the module opens no file.

## done criteria

`CodeSynthesis(...)` builds around `CheckedWriting`, and the face names both.

## notes

`DECK-shared.md` hands the class `record_root.with_name` and leaves the parameter to this group. Here the class is handed the inner record's whole path, `inner_record`, and takes `with_name` and the name from it, so a caller gives one value and not two. The input of the Producer is still the name `"ci_mode_inner.record"`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 238.
- [x] Two files, one concept.
