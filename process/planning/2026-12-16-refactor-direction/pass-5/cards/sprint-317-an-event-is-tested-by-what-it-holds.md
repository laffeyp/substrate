---
id: 317
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 317 — an Event is tested by what it holds

## scope

The five tests of `tests/event/test_event_types.py` are named for the behavior each checks, and its Events are made in one place.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/event/test_event_types.py`
- `src/substrate/event/event.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- No assertion goes.

## artifact contract

### Files created

- none

### Files modified

- `tests/event/test_event_types.py`

### Edits

The whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the Event, ProducerRef and BlobRef types."""

import msgspec
import pytest

from substrate.event import BlobRef, Event, ProducerRef


def _event(producer=None):
    return Event(
        seq=3, kind="CountReached", schema="CountReached@1", producer=producer, t=0.2, payload={"n": 1}
    )


def test_an_event_names_the_producer_that_emitted_it():
    event = _event(ProducerRef(kind="counter", instance="01ABC", parent=None))

    assert event.producer.kind == "counter"
    assert (event.seq, event.payload) == (3, {"n": 1})


def test_an_event_of_the_run_itself_has_no_producer():
    assert _event().producer is None


def test_an_event_cannot_be_changed():
    event = _event()

    with pytest.raises(AttributeError):
        event.seq = 2


def test_a_blob_reference_holds_the_size_of_the_blob():
    assert BlobRef(sha256="sha256:" + "0" * 64, bytes=2048).bytes == 2048


def test_a_reference_with_a_field_of_the_wrong_type_is_not_decoded():
    with pytest.raises(msgspec.ValidationError, match="instance"):
        msgspec.json.decode(b'{"kind":"counter","instance":123}', type=ProducerRef)
```

Last, the format: `uv run --locked --extra dev --python 3.12 ruff format tests/event/test_event_types.py`.

### Content assertions

- `sh -c 'test "$(grep -c "^def test_" tests/event/test_event_types.py)" -eq 5'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/event/test_event_types.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/event/test_event_types.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/event` returns 0

## observation contract

None; the tests are the check.

## rules

- 12: `msgspec.json.decode` decodes once; no decoder is built for one use.
- 17: `ev`, `b` and `dec` are gone.
- 21: a test is named for its behavior, where `test_event_constructs_with_producer_ref` and `test_blobref_shape` were named for a call.

## done criteria

Each of the five names is a sentence about the type.

## notes

`test_kinds.py` and `test_vocabulary_parity.py`, the other files of the folder, were read and break no rule.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
