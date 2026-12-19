---
id: 103
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 103 — the package of the instruments, with its error

## scope

The package `examples/conversation/instruments/` is created with `exceptions.py`, which holds `ScoringError`.

## prerequisites

- 102 (creates the package `examples/conversation/`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples" and "Errors"
- `src/substrate/examples/conversation/instruments/exceptions.py`
- `src/substrate/examples/conversation/instruments/__init__.py`

## signal contract

### Emits

- none

### Consumes

- the files under `context_files`

### Invariants

- `ScoringError` does not subclass `SubstrateError`, as the form says of packages outside the library.

## artifact contract

### Files created

- `examples/conversation/instruments/exceptions.py`
- `examples/conversation/instruments/__init__.py`

### Files modified

- none

### Edits

**`examples/conversation/instruments/exceptions.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The error of the scoring rules and of a record that they cannot score."""


class ScoringError(Exception):
    pass
```

**`examples/conversation/instruments/__init__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The instruments that listen to a conversation, and the scoring of what the grader finds."""

from .exceptions import ScoringError

__all__ = ["ScoringError"]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.conversation.instruments import ScoringError"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/conversation/instruments` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/conversation/instruments` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/conversation/instruments` returns 0

## observation contract

Cards 111 and 115 observe the error.

## rules

- 6: the package's error is in its own `exceptions.py`, and its name ends in `Error`.
- 5: the face imports the name and lists it.

## done criteria

The modules of cards 104 to 107 have a package to stand in and an error to raise.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in later cards.
- [x] Two files, one concept.
