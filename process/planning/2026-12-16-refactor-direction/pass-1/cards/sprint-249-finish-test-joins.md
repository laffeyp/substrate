# Sprint 249 — finish `tests/library/test_joins.py`

---
id: 249
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/library/test_joins.py` imports `ViewName` from `substrate.view.definition` and opens with one sentence saying what it tests.

## prerequisites

- The `core` card that defines `ViewName` in `src/substrate/view/definition.py`.

## context_files

- `tests/library/test_joins.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/library/test_joins.py`

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/library/test_joins.py`

### Edits

Lines 3–7, old:

```python
"""Sprint 449 — `Join`, the named fan-in (stage 9, card 1).

Unit: `Join.ready` is false at count-1 and true at count, grouped by `key`, on both trigger APIs
(the raw `TriggerContext` and the typed `Ctx`); with no `key` the whole View is one group.
"""
```

New:

```python
"""Tests that `Join` groups the events of a View by key and is ready at its count."""
```

Lines 14–18, old:

```python
from substrate.topology.join import Join
from substrate._support.names import ViewName
from substrate.trigger import Ctx
from substrate.view.definition import View
from substrate.view.standard import KindBuffer
```

New:

```python
from substrate.topology.join import Join
from substrate.trigger import Ctx
from substrate.view.definition import View, ViewName
from substrate.view.standard import KindBuffer
```

### Content assertions

- `grep -qxF '"""Tests that `Join` groups the events of a View by key and is ready at its count."""' tests/library/test_joins.py` returns 0
- `sh -c '! grep -q "substrate\._support" tests/library/test_joins.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/library/test_joins.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/library/test_joins.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/library/test_joins.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/library/test_joins.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file names no `substrate._support` module, opens with its sentence, and its tests pass.

## notes

None.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
