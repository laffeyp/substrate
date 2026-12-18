---
id: 023
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 023 — producer_input returns a ProducerInput

## scope

`runtime/producer_input.py` defines the frozen dataclass `ProducerInput`, and `producer_input` returns it. Until card 029 a `ProducerInput` can also be unpacked into the three values the function returned, so its two callers move one at a time.

## prerequisites

- 009 (names the types of `encoding.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, "What does not change", §2, §7
- `src/substrate/runtime/producer_input.py`
- `src/substrate/runtime/run_start.py`
- `src/substrate/runtime/trigger_firing.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The same recorded fields, hash and copy. An input of `None` is recorded as `resolved_input: null`.
- The blob is written before the copy is decoded.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/producer_input.py`

### Edits

**`src/substrate/runtime/producer_input.py`**, the whole file, lines 1–40 as they stand at `2ffa17b3`, is replaced by:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Producer-input resolution: a resolved input becomes its recorded fields, hash and copy."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

import msgspec
from msgspec import UNSET, Struct, UnsetType

from ..encoding import SafeCanonical, content_hash, try_canonical
from ..exceptions import InputTypeError
from ..record.inputs import check_input
from .payload_resolution import BLOB_THRESHOLD_BYTES

if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter


@dataclass(frozen=True)
class ProducerInput:
    resolved_input: Any | UnsetType
    input_blob: Any | UnsetType
    sha256: str
    copy: object

    def __iter__(self) -> Iterator[Any]:
        if self.input_blob is UNSET:
            yield {"resolved_input": self.resolved_input}
        else:
            yield {"input_blob": self.input_blob}
        yield self.sha256
        yield self.copy


def producer_input(record: RecordWriter, resolved: object) -> ProducerInput:
    if resolved is None:
        return ProducerInput(
            resolved_input=None, input_blob=UNSET, sha256=content_hash(None), copy=None
        )
    check_input(resolved)
    canonical = try_canonical(resolved)
    if not canonical.ok:
        raise InputTypeError(
            f"producer input has no canonical form: {canonical.reason} at {canonical.at_path}"
        )
    resolved_input: Any | UnsetType = UNSET
    input_blob: Any | UnsetType = UNSET
    if canonical.nbytes <= BLOB_THRESHOLD_BYTES:
        resolved_input = canonical.builtins
    else:
        blob_reference = record.put_blob(canonical.raw_bytes)
        input_blob = {"$blob": blob_reference.sha256, "bytes": blob_reference.bytes}
    return ProducerInput(
        resolved_input=resolved_input,
        input_blob=input_blob,
        sha256=canonical.hash,
        copy=_decode_copy(canonical, resolved),
    )


def _decode_copy(canonical: SafeCanonical, resolved: object) -> object:
    if isinstance(resolved, Struct):
        return msgspec.json.decode(canonical.raw_bytes, type=type(resolved))
    return msgspec.json.decode(canonical.raw_bytes)
```

### Content assertions

- `grep -q "^class ProducerInput:" src/substrate/runtime/producer_input.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/producer_input.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/runtime/producer_input.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/producer_input.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_input_isolation.py tests/runtime/test_robustness_ingestion.py tests/runtime/test_robustness_storage_and_cooldown.py tests/record/test_replay.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 14: the copy is one named step, `_decode_copy(canonical, resolved)`, and the bad case raises first.
- 16: the three values have names and types, `class ProducerInput`; the one of the first two that does not apply is `UNSET`, as in `TriggerFired`.

## done criteria

`producer_input` returns a `ProducerInput`, and both callers still work.

## notes

`run_start.py:61` and `trigger_firing.py:130` unpack the result into three names and spread the first into a dict. A class with `__iter__` can be unpacked the same way, so this card changes one file. Cards 024 and 026 move the two callers to the fields, and card 029 takes `__iter__` out.

The inline-or-blob choice stays written out here; the form leaves its three copies to pass 3.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
