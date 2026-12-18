# Sprint 244 — finish `tests/kernel/test_to_registration.py`

---
id: 244
status: pending
phase: 1
pass_kind: docs
---

## scope

`tests/kernel/test_to_registration.py` opens with one sentence saying what it tests, with no sprint number.

## prerequisites

- none

## context_files

- `tests/kernel/test_to_registration.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_to_registration.py`

### Invariants

- No line below the module docstring changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_to_registration.py`

### Edits

Lines 3–8, old:

```python
"""Sprint 464 — `Topology.to_registration()` is what the Runtime drives from.

Declaration checks that outlive the one-time equivalence proof: a Producer with `state=` hands back
one body per run from its `Registration`, and an `Embedded` Producer's export map reaches the
`Registration` in wire form.
"""
```

New:

```python
"""Tests that `Topology.to_registration()` carries per-run Producer bodies and an export map."""
```

### Content assertions

- `grep -qxF '"""Tests that `Topology.to_registration()` carries per-run Producer bodies and an export map."""' tests/kernel/test_to_registration.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_to_registration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_to_registration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_to_registration.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_to_registration.py` returns 0

## observation contract

Not required: `pass_kind: docs`.

## done criteria

The file opens with its sentence and its tests pass.

## notes

The file imports nothing from `substrate._support`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
