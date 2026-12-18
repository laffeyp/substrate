# Sprint 214 — finish `tests/kernel/test_budget.py`

---
id: 214
status: pending
phase: 1
pass_kind: docs
---

## scope

`tests/kernel/test_budget.py` opens with one sentence saying what it tests, with no sprint number and no `substrate.api`, a module that does not exist.

## prerequisites

- none

## context_files

- `tests/kernel/test_budget.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_budget.py`

### Invariants

- No line below the module docstring changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_budget.py`

### Edits

Lines 3–21, old:

```python
"""Kernel `Budget` primitive — Sprint 164 (initial), amended Sprint 166 (fold external F6).

Additive kernel change: `producer_kind` accepts an optional `budget: Budget` kwarg.
Sprint 164 stored the budget on the `ProducerKindReg` and exported `Budget` from
`substrate.api`. Sprint 166 amends Budget to use a named `Cap` struct for its axes
so the enforcement site reads `cap.limit` / `cap.reason` at every call site instead
of positional-tuple access that hides which slot is which.

Enforcement is a follow-on runtime sprint (roadmap v2 S1b); this test file covers
registration only.

Tests pin the additive + typed contract:
- Existing producer_kind registrations (no budget) still work; ProducerKindReg.budget is
  None by default.
- A producer_kind with a Budget stores it verbatim on the ProducerKindReg.
- A Budget can carry wall_seconds only, event_counts only, both, or neither.
- Every Cap carries a named `limit` and a named `reason` — no positional tuples.
- Budget and Cap are re-exported from substrate.api.
"""
```

New:

```python
"""Tests that a Producer Budget and its Caps reach the registration unchanged and are frozen."""
```

### Content assertions

- `grep -qxF '"""Tests that a Producer Budget and its Caps reach the registration unchanged and are frozen."""' tests/kernel/test_budget.py` returns 0
- `sh -c '! grep -q "substrate.api" tests/kernel/test_budget.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_budget.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_budget.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_budget.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_budget.py` returns 0

## observation contract

Not required: `pass_kind: docs`.

## done criteria

The file opens with its sentence and its tests pass.

## notes

The history rule covers module docstrings. The test name on line 146 and the assertion message on line 156 stay as they are.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
