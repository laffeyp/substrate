# Sprint 024 — `producer/definition.py` holds `ProducerKind`

---
id: 024
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `ProducerKind` from `src/substrate/_support/names.py` to `src/substrate/producer/definition.py`, and take `kebab` from `utils.py`. `_support/names.py` re-exports `ProducerKind`. The checkable property: `ProducerKind` is defined once, in `producer/definition.py`, and that module imports nothing from `_support`.

## prerequisites

- 023

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/producer/definition.py`
- `src/substrate/_support/names.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `Producer.kind` derives the same names
- of `substrate`, `producer/definition.py` imports only `utils` at run time, and `producer/__init__.py` imports only `definition`; `_support.names` → `producer.definition` closes no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/definition.py`
- `src/substrate/_support/names.py`

### Edits

`src/substrate/producer/definition.py`, lines 11–19, old:

```python
from typing import Any, Protocol, TYPE_CHECKING

from .._support.names import ProducerKind, kebab

if TYPE_CHECKING:
    from ..topology.registration import Budget


class Body[In, Out](Protocol):
```

New:

```python
from typing import Any, NewType, Protocol, TYPE_CHECKING

from ..utils import kebab

if TYPE_CHECKING:
    from ..topology.registration import Budget

ProducerKind = NewType("ProducerKind", str)


class Body[In, Out](Protocol):
```

`src/substrate/_support/names.py`, line 5 as card 023 leaves it, old:

```python
from ..route.route import RouteId
```

New:

```python
from ..producer.definition import ProducerKind
from ..route.route import RouteId
```

`src/substrate/_support/names.py`, lines 18–19 as card 023 leaves them, old:

```python
ProducerKind = _NewType("ProducerKind", str)
TriggerId = _NewType("TriggerId", str)
```

New:

```python
TriggerId = _NewType("TriggerId", str)
```

### Content assertions

- `grep -q '^ProducerKind = NewType("ProducerKind", str)$' src/substrate/producer/definition.py` returns 0
- `sh -c '! grep -q "_support" src/substrate/producer/definition.py'` returns 0
- `sh -c '! grep -q "^ProducerKind = " src/substrate/_support/names.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/definition.py src/substrate/_support/names.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/definition.py src/substrate/_support/names.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/producer/definition.py src/substrate/_support/names.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_producer_runs_from_declaration.py tests/kernel/test_declaration_state_shared.py tests/kernel/test_typed_topology.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`ProducerKind` lives in `producer/definition.py`, the old path gives the same type, and the checks return 0.

## notes

Card 025 adds the shapes and finishes the module.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
