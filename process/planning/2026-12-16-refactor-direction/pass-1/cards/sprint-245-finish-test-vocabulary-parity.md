# Sprint 245 — finish `tests/kernel/test_vocabulary_parity.py`

---
id: 245
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/test_vocabulary_parity.py` imports `RESERVED_PREFIX` from `substrate.event.kinds` and opens with one sentence saying what it tests.

## prerequisites

- 012 (defines `RESERVED_PREFIX` in `src/substrate/event/kinds.py`)

## context_files

- `tests/kernel/test_vocabulary_parity.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_vocabulary_parity.py`

### Invariants

- `process/signals/current.json` does not change.
- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_vocabulary_parity.py`

### Edits

Lines 3–22, old:

```python
"""Sprint 394 — gate the locked lifecycle vocabulary against the code.

`process/signals/current.json` (the locked vocabulary, symlinked to `0.5.json`) documents the
twelve reserved `substrate.*` lifecycle kinds. Nothing checked that document against the code, and
the version pointer had already drifted (`kinds.VOCAB_VERSION` and its comments cited 0.3/0.4
while `current.json` points at 0.5). This test closes the loop for the TAG SET: the kinds the
vocabulary names and the kinds the kernel can actually emit must be the same twelve, or the build
fails.

The code's source of truth is the frozen msgspec Structs DEFINED in `src/substrate/lifecycle.py`
(one per lifecycle kind; `ProducerRef`, imported from `types.py`, is not one of them). The code set
is derived by importing the module and collecting those Structs programmatically — never a
hand-copied list, which would be a second place to drift. A wire kind is `substrate.` + the Struct's
class name (`kinds.RUN_STARTED == "substrate.RunStarted"` beside `class RunStarted`), so the
vocabulary's tag names minus the `substrate.` prefix must equal the Struct class names.

What the gate catches: a new kernel lifecycle Struct added without a vocabulary bump (code set gains
a name the vocabulary lacks), and a vocabulary tag with no backing Struct (vocabulary names a kind
the code cannot emit). Both fail, named by which side carries the extra.
"""
```

New:

```python
"""Tests that the lifecycle kinds in the signal vocabulary match the lifecycle event Structs."""
```

Line 32, old:

```python
from substrate._support.kinds import RESERVED_PREFIX
```

New:

```python
from substrate.event.kinds import RESERVED_PREFIX
```

### Content assertions

- `grep -qxF '"""Tests that the lifecycle kinds in the signal vocabulary match the lifecycle event Structs."""' tests/kernel/test_vocabulary_parity.py` returns 0
- `sh -c '! grep -q "substrate\._support" tests/kernel/test_vocabulary_parity.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_vocabulary_parity.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_vocabulary_parity.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_vocabulary_parity.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_vocabulary_parity.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file names no `substrate._support` module, opens with its sentence, and its tests pass.

## notes

Line 34 finds the repository from `parents[2]`. The form moves the file to `tests/event/`, the same depth, so the path holds after the move.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
