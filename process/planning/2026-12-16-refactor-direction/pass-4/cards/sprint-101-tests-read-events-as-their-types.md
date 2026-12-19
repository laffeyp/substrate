---
id: 101
status: pending
phase: 4
pass_kind: observation
---

# Sprint 101 — a test reads a record's events as their own types

## scope

`tests/support/recorded_events.py` is created. Its one function, `recorded`, reads a record's events of one type back as that type, an example's own events and the lifecycle events alike. It is for the tests of every example.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/support/trigger_firings.py`, a helper of the same kind
- `tests/examples/test_real_model_demos.py`, `_payloads`
- `src/substrate/event/kinds.py`, `recorded_kind`
- `src/substrate/event/lifecycle.py`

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
from substrate.event.kinds import recorded_kind


def recorded[E: msgspec.Struct](root: Path, event_type: type[E]) -> list[E]:
    kind = recorded_kind(event_type)
    return [
        msgspec.convert(frame["payload"], event_type)
        for frame in read_record(root, resolve_blobs=True)
        if frame["kind"] == kind
    ]
```

### Content assertions

- The committed record of every lifecycle kind gives back its seven `ProducerStarted` and the three events of its own type `Pulse`:

```
uv run --locked --extra dev --python 3.12 python -c '
from pathlib import Path
from msgspec import Struct
from substrate.event.lifecycle import ProducerStarted
from tests.support.recorded_events import recorded

class Pulse(Struct, frozen=True):
    n: int

root = Path("tests/fixtures/records/every_lifecycle_kind.record")
started = recorded(root, ProducerStarted)
assert len(started) == 7 and all(type(event) is ProducerStarted for event in started)
assert recorded(root, Pulse) == [Pulse(1), Pulse(2), Pulse(3)]
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/support/recorded_events.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/support/recorded_events.py` returns 0

## observation contract

None; the assertion that runs the function is the check.

## rules

- 7: the helper is in `tests/support/`, in a module named for what it holds, because the tests of every example may call it.
- 12: `read_record`, `recorded_kind` and `msgspec.convert` exist, and the helper joins them once for all the groups.
- 16: a test reads typed events, not dicts; the kind an event type is recorded under is asked of `recorded_kind`, its one home.

## done criteria

`recorded(root, ProducerStarted)` works as `recorded(root, Turn)` does.

## notes

A lifecycle event is recorded under its `wire_kind`, such as `substrate.ProducerStarted`, and any other under the name of its type. `recorded_kind` knows both.

A payload does not say which Producer emitted it: that is on the frame. A test that asks who emitted an event reads the frame with `read_record`.

`_payloads` in `tests/examples/test_real_model_demos.py` gives dicts; it stays until the closing group removes the file.

The skip of a test whose model is absent is `require_models`, in `tests/support/ollama_models.py` of card 016.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
