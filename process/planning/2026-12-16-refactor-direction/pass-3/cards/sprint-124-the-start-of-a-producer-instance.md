---
id: 124
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 124 — the start of a Producer instance is one thing

## scope

`producer/start.py` is created and holds `ProducerStart`, the start of one Producer instance, and `prepare_start`, which makes it: it checks the input, offloads it when it is large, builds the `TriggerFired` that records it, and gives the body its own copy. A Trigger's firing and a run's initial Producers both build this today, in `runtime/trigger_firing.py` and `runtime/run_start.py`. `tests/producer/test_start.py` covers it.

## prerequisites

- 006 (adds `RecordWriter.offload`)
- 008 (leaves `runtime/producer_input.py` as it is quoted here)
- 061 (adds a line to the form's tree)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, "The rest of `runtime/`"
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree
- `src/substrate/runtime/producer_input.py`
- `src/substrate/runtime/run_start.py`
- `src/substrate/runtime/trigger_firing.py`
- `src/substrate/record/inputs.py`
- `src/substrate/record/record_writer.py`
- `src/substrate/encoding.py`
- `src/substrate/event/lifecycle.py`

## signal contract

### Emits

- none — no run uses the new module until card 134

### Consumes

- the files under `context_files`

### Invariants

- `TriggerFired` carries the same fields as today, with exactly one of `resolved_input` and `input_blob`.

## artifact contract

### Files created

- `src/substrate/producer/start.py`
- `tests/producer/test_start.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Edits

**`src/substrate/producer/start.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The start of one Producer instance: the event that records it and the input its body gets."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

import msgspec
from msgspec import UNSET, Struct
from ulid import ULID

from ..encoding import SafeCanonical, try_canonical
from ..event import ProducerRef
from ..event.lifecycle import TriggerFired
from ..exceptions import InputTypeError
from ..record.inputs import check_input

if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter


@dataclass(frozen=True)
class ProducerStart:
    fired: TriggerFired
    input: object
    parent: str | None = None

    @property
    def producer(self) -> ProducerRef:
        return ProducerRef(
            kind=self.fired.factory, instance=self.fired.instance, parent=self.parent
        )


def prepare_start(
    record: RecordWriter,
    kind: str,
    given: object,
    *,
    trigger_id: str,
    firing_key: object,
    parent: str | None = None,
) -> ProducerStart:
    canonical = _canonical_input(given)
    stub = record.offload(canonical)
    fired = TriggerFired(
        trigger_id=trigger_id,
        firing_key=firing_key,
        factory=kind,
        instance=str(ULID()),
        input_sha256=canonical.hash,
        resolved_input=canonical.builtins if stub is None else UNSET,
        input_blob=UNSET if stub is None else stub,
    )
    return ProducerStart(fired=fired, input=_decoded_copy(canonical, given), parent=parent)


def _canonical_input(given: object) -> SafeCanonical:
    check_input(given)
    canonical = try_canonical(given)
    if not canonical.ok:
        raise InputTypeError(
            f"producer input has no canonical form: {canonical.reason} at {canonical.at_path}"
        )
    return canonical


def _decoded_copy(canonical: SafeCanonical, given: object) -> object:
    if isinstance(given, Struct):
        return msgspec.json.decode(canonical.raw_bytes, type=type(given))
    return msgspec.json.decode(canonical.raw_bytes)
```

**`tests/producer/test_start.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the start of a Producer instance: what is recorded and what the body is given."""

import pytest
from msgspec import UNSET, Struct

from substrate.encoding import content_hash
from substrate.event import ProducerRef
from substrate.exceptions import InputTypeError
from substrate.producer.start import prepare_start
from substrate.record.record_reader import resolve_blob_payload
from substrate.record.record_writer import BLOB_THRESHOLD_BYTES, RecordWriter


class Question(Struct, frozen=True):
    text: str


@pytest.fixture
def record(tmp_path):
    writer = RecordWriter(tmp_path)
    yield writer
    writer.close()


def _start(record, given, parent=None):
    return prepare_start(
        record, "judge", given, trigger_id="judge-on-question", firing_key=3, parent=parent
    )


@pytest.mark.parametrize(
    ("given", "recorded"), [(None, None), ({"n": 1}, {"n": 1}), (Question("why"), {"text": "why"})]
)
def test_a_start_records_its_input_and_gives_the_body_a_copy(record, given, recorded):
    start = _start(record, given)

    assert start.fired.resolved_input == recorded
    assert start.fired.input_blob is UNSET
    assert start.fired.input_sha256 == content_hash(given)
    assert start.input == given


def test_the_body_does_not_share_its_input_with_the_caller(record):
    given = {"notes": ["first"]}

    start = _start(record, given)
    given["notes"].append("second")

    assert start.input == {"notes": ["first"]}


def test_a_large_input_is_recorded_as_a_blob(record, tmp_path):
    given = "x" * BLOB_THRESHOLD_BYTES

    start = _start(record, given)

    assert start.fired.resolved_input is UNSET
    assert resolve_blob_payload(start.fired.input_blob, tmp_path) == given


def test_a_start_names_its_producer_by_the_recorded_instance(record):
    start = _start(record, None, parent="01PARENT")

    assert start.producer == ProducerRef(
        kind="judge", instance=start.fired.instance, parent="01PARENT"
    )


@pytest.mark.parametrize("given", [b"raw", float("nan")])
def test_an_input_that_cannot_be_recorded_is_refused(record, given):
    with pytest.raises(InputTypeError):
        _start(record, given)
```

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree, as card 061 leaves it. Old:

```
    failure.py
    producer.py
  event/
```

New:

```
    failure.py
    producer.py
    start.py
  event/
```

### Content assertions

- `test -s src/substrate/producer/start.py`
- `test -s tests/producer/test_start.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/start.py tests/producer/test_start.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/start.py tests/producer/test_start.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer tests/test_structure.py` returns 0

## observation contract

None beyond the tests; no run uses the module yet.

## rules

- 12: `check_input`, `try_canonical` and `RecordWriter.offload` do the work; two builders of `TriggerFired` become one.
- 14: a bad input raises first.
- 16: the Producer's kind and instance are read from the recorded event, not stored beside it; the tuple `(kind, input, instance, parent)` becomes a type.

## done criteria

One function makes the start of a Producer instance, and its event and its input agree.

## notes

`None` needs no case of its own: its canonical form is `null`, whose hash is `content_hash(None)` and which decodes to `None`. `runtime/producer_input.py` goes in card 143.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files and one line of the form, one concept.
