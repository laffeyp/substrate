# Sprint 226 — finish `tests/kernel/test_input_check.py`

---
id: 226
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/test_input_check.py` imports `InputTypeError` from `substrate.exceptions` and opens with one sentence saying what it tests.

## prerequisites

- 004 (defines `InputTypeError` in `src/substrate/exceptions.py`)

## context_files

- `tests/kernel/test_input_check.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_input_check.py`

### Invariants

- No test case or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_input_check.py`

### Edits

Lines 3–8, old:

```python
"""The accepted Producer input types (technical §8.3 / F-PROD-3, amended K267).

Replaces test_sealing.py: the kernel no longer seals inputs (read-only mappings, tuples); it
validates them here and hands each Producer a fresh decode of the recorded bytes
(test_input_isolation.py). The rejections are unchanged.
"""
```

New:

```python
"""Tests which Producer input values `check_input` accepts, and that a rejection names its path."""
```

Line 15, old:

```python
from substrate._support.errors import InputTypeError
```

New:

```python
from substrate.exceptions import InputTypeError
```

### Content assertions

- `grep -qxF '"""Tests which Producer input values `check_input` accepts, and that a rejection names its path."""' tests/kernel/test_input_check.py` returns 0
- `sh -c '! grep -q "substrate\._support" tests/kernel/test_input_check.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_input_check.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_input_check.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_input_check.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_input_check.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file names no `substrate._support` module, opens with its sentence, and its tests pass.

## notes

`tests/kernel/test_sealing.py`, named in the old docstring, does not exist.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
