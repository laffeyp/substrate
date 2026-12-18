# Sprint 042 — finish `termination/__init__.py` and `predicate/__init__.py`

---
id: 042
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/termination/__init__.py` and `src/substrate/predicate/__init__.py`, which already state their names, each gain a one-sentence docstring. The checkable property: both pass the form checks.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Package faces" and "Docstrings"
- `src/substrate/termination/__init__.py`
- `src/substrate/predicate/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- both faces export the names they export today, which cover every name code outside the two packages imports

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/termination/__init__.py`
- `src/substrate/predicate/__init__.py`

### Edits

`src/substrate/termination/__init__.py`, lines 2–4, old:

```python
# Copyright (C) 2026 Peter Laffey

from .policy import Decision, TermContext, TerminationPolicy, quiescence
```

New:

```python
# Copyright (C) 2026 Peter Laffey
"""The TerminationPolicy part: the policy and the standard recipes built on it."""

from .policy import Decision, TermContext, TerminationPolicy, quiescence
```

`src/substrate/predicate/__init__.py`, lines 2–4, old:

```python
# Copyright (C) 2026 Peter Laffey

from .definition import Predicate, completed
```

New:

```python
# Copyright (C) 2026 Peter Laffey
"""The Predicate part: the Predicate type and the `completed` combinator."""

from .definition import Predicate, completed
```

### Content assertions

- `grep -q '^"""The TerminationPolicy part' src/substrate/termination/__init__.py` returns 0
- `grep -q '^"""The Predicate part' src/substrate/predicate/__init__.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/termination/__init__.py src/substrate/predicate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/termination/__init__.py src/substrate/predicate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/termination/__init__.py src/substrate/predicate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/termination/__init__.py src/substrate/predicate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "termination/__init__.py or predicate/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_cancel_others.py tests/test_public_api.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both faces meet the form, and the checks return 0.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
