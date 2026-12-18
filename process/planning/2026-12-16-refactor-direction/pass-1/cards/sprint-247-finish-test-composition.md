# Sprint 247 — finish `tests/library/test_composition.py`

---
id: 247
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/library/test_composition.py` imports `ViewName` from `substrate.view.definition` and `InnerRootRequired` from `substrate.producer.exceptions`, and opens with one sentence saying what it tests.

## prerequisites

- The `core` cards that define `ViewName` in `src/substrate/view/definition.py` and create `src/substrate/producer/exceptions.py`.

## context_files

- `tests/library/test_composition.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/library/test_composition.py`

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/library/test_composition.py`

### Edits

Lines 3–7, old:

```python
"""Composition tests — substrate as a Producer (technical §20; conformance check 7).

Check 7: an embedded substrate exports ONLY mapped kinds; inner control-plane (substrate.*)
events do NOT cross; outer congestion blocks at the boundary. Plus inner-failure surfacing
and a nested-depth smoke test."""
```

New:

```python
"""Tests a Topology embedded as a Producer: exported kinds, inner records and inner failures."""
```

Lines 21–22, old:

```python
from substrate.view.definition import View
from substrate._support.names import ViewName
```

New:

```python
from substrate.view.definition import View, ViewName
```

Lines 383–387, old:

```python
    from substrate.producer.embedded import (
        EmbeddedInput,
        InnerRootRequired,
        _inner_root_from_input,
    )
```

New:

```python
    from substrate.producer.embedded import EmbeddedInput, _inner_root_from_input
    from substrate.producer.exceptions import InnerRootRequired
```

### Content assertions

- `grep -qxF '    from substrate.producer.exceptions import InnerRootRequired' tests/library/test_composition.py` returns 0
- `grep -qxF '"""Tests a Topology embedded as a Producer: exported kinds, inner records and inner failures."""' tests/library/test_composition.py` returns 0
- `sh -c '! grep -q "substrate\._support" tests/library/test_composition.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/library/test_composition.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/library/test_composition.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/library/test_composition.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/library/test_composition.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file names no `substrate._support` module, opens with its sentence, and its tests pass.

## notes

The last edit is inside `test_inner_root_from_input_reads_the_typed_field_and_refuses_when_absent`; its imports stay inside the test, where `ruff-form.toml` does not apply `PLC0415`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
