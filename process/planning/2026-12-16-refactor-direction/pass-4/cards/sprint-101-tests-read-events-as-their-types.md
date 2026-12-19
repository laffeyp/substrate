---
id: 101
status: pending
phase: 4
pass_kind: observation
---

# Sprint 101 — a test reads a record's events as their own types

## scope

`tests/support/recorded_events.py` is created. Its one function, `recorded`, reads a record's events of one type back as that type. The tests of the conversation and of its four examples call it.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/support/trigger_firings.py`, a helper of the same kind
- `tests/examples/test_real_model_demos.py`, `_payloads`

## signal contract

### Emits

- none; the helper runs no Topology

### Consumes

- the files under `context_files`

### Invariants

- A payload that is not of the type it is read as is an error.

## artifact contract

### Files created

- `tests/support/recorded_events.py`

### Files modified

- none

### Edits

**`tests/support/recorded_events.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Reads the events of one type from a run record, as that type."""

from __future__ import annotations

from pathlib import Path

import msgspec

from substrate import read_record


def recorded[E: msgspec.Struct](root: Path, event_type: type[E]) -> list[E]:
    return [
        msgspec.convert(frame["payload"], event_type)
        for frame in read_record(root, resolve_blobs=True)
        if frame["kind"] == event_type.__name__
    ]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from tests.support.recorded_events import recorded"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/support/recorded_events.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/support/recorded_events.py` returns 0

## observation contract

The tests of the later cards call the helper; nothing is observed here.

## rules

- 7: the helper is in `tests/support/`, in a module named for what it holds, because several test folders call it.
- 12: `read_record` and `msgspec.convert` exist, and the helper joins them once for all.

## done criteria

A test reads a record's events as their own types.

## notes

`_payloads` in `tests/examples/test_real_model_demos.py` gives dicts; it stays until the closing group removes the file.

The skip of a test whose model is absent is `require_models`, in `tests/support/ollama_models.py` of card 016.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
