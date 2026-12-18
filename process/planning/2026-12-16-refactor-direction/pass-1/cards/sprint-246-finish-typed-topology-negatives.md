# Sprint 246 — finish `tests/kernel/typed_topology_negatives.py`

---
id: 246
status: pending
phase: 1
pass_kind: docs
---

## scope

`tests/kernel/typed_topology_negatives.py` opens with one sentence saying what it holds, with no sprint or review round number.

## prerequisites

- none

## context_files

- `tests/kernel/typed_topology_negatives.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/typed_topology_negatives.py`

### Invariants

- The four deliberate type errors, `n1`, `n2`, `n3` and `n5`, stay as they are.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/typed_topology_negatives.py`

### Edits

Lines 3–13, old:

```python
"""Four wiring mistakes the typed declaration turns into mypy --strict errors (sprint 365,
the observation contract's second leg). This module is NOT collected by pytest (its name
does not start with test_) and NOT part of the mypy gate (the gate checks src/substrate only); it
holds deliberate type errors, run through mypy by tests/kernel/test_typed_topology.py, which asserts
each mistake is flagged on its line. Adapted from the prototype's negative.py.

The four are, from the design review r3 "Test rewrite of the ensemble topology": an input
mapping returning the wrong type for the started Producer; a predicate reading a misspelled
event field; a View value used as the wrong type; a Trigger starting a Producer with a
different input type.
"""
```

New:

```python
"""Holds four Trigger wiring mistakes for a test to check that `mypy --strict` rejects each."""
```

### Content assertions

- `grep -qxF '"""Holds four Trigger wiring mistakes for a test to check that `mypy --strict` rejects each."""' tests/kernel/typed_topology_negatives.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/typed_topology_negatives.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/typed_topology_negatives.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/typed_topology_negatives.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_typed_topology.py::test_four_wiring_mistakes_rejected_by_mypy` returns 0

## observation contract

Not required: `pass_kind: docs`.

## done criteria

The file opens with its sentence and the test that runs mypy over it passes.

## notes

The test matches mypy's messages, not line numbers, so the shorter docstring does not affect it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
