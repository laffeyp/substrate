# Sprint 227 — finish `tests/kernel/test_input_isolation.py`

---
id: 227
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/test_input_isolation.py` imports `ViewName` from `substrate.view.definition` and opens with one sentence saying what it tests.

## prerequisites

- The `core` card that defines `ViewName` in `src/substrate/view/definition.py`.

## context_files

- `tests/kernel/test_input_isolation.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_input_isolation.py`

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_input_isolation.py`

### Edits

Lines 3–9, old:

```python
"""K267: a Producer's input is its own copy of the recorded input.

Before: the kernel recorded and hashed the input's canonical form but handed the Producer
`seal(input)` (read-only MappingProxyType, tuples), a second form. Now the Producer gets a fresh
decode of the same canonical bytes the record holds: equal to the record by construction, and
private, so a Producer that changes it touches nothing else.
"""
```

New:

```python
"""Tests that each Producer gets a private copy of its recorded input, and bad input starts none."""
```

Lines 25–26, old:

```python
from substrate.view.definition import View
from substrate._support.names import ViewName
```

New:

```python
from substrate.view.definition import View, ViewName
```

### Content assertions

- `grep -qxF '"""Tests that each Producer gets a private copy of its recorded input, and bad input starts none."""' tests/kernel/test_input_isolation.py` returns 0
- `sh -c '! grep -q "substrate\._support" tests/kernel/test_input_isolation.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_input_isolation.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_input_isolation.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_input_isolation.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_input_isolation.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file names no `substrate._support` module, opens with its sentence, and its tests pass.

## notes

"Bad input" is a value with no canonical form; the last test in the file covers it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
