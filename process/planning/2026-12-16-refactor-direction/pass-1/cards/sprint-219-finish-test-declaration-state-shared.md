# Sprint 219 — finish `tests/kernel/test_declaration_state_shared.py`

---
id: 219
status: pending
phase: 1
pass_kind: docs
---

## scope

`tests/kernel/test_declaration_state_shared.py` opens with one sentence saying what it tests, with no card number.

## prerequisites

- none

## context_files

- `tests/kernel/test_declaration_state_shared.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_declaration_state_shared.py`

### Invariants

- No line below the module docstring changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_declaration_state_shared.py`

### Edits

Lines 3–13, old:

```python
"""Card 388 — a declaration.Producer with ``state=`` keeps state across firings within a run,
fresh per run.

``Producer.state`` is documented as "a factory called once per run for a body that keeps state
across firings (``prev_write`` in tool_loop)". The body a ``state=`` Producer registers must be
the SAME object across the Producer's firings within one run (so the body's closed-over state
is shared — the anti-spin guard works), and a FRESH object on the next run (no leak between
runs). Card 365's ``Topology.__call__`` built a factory that called the state factory on every
invocation, so the kernel (which calls the registered factory once per instance / per firing)
got a fresh body each firing — the shared state was dead. tool_loop is the first ``state=`` user.
"""
```

New:

```python
"""Tests that a Producer state factory gives one body per run, shared across its firings."""
```

### Content assertions

- `grep -qxF '"""Tests that a Producer state factory gives one body per run, shared across its firings."""' tests/kernel/test_declaration_state_shared.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_declaration_state_shared.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_declaration_state_shared.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_declaration_state_shared.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_declaration_state_shared.py` returns 0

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
