---
id: 046
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 046 — external-event door tests use three Producer entries

## scope

`tests/runtime/test_external_event.py` checks that `ApprovalGranted` is recorded the same way whether it enters through `resume_with`, `append_input`, or `start_producer`. Tests of `ExternalEvent.validate` go (C12: they construct only `ExternalEvent.validate`; `tests/topology/test_run_start.py` and `tests/runtime/test_input_isolation.py` do not contain `reserved` or `not canonical`).

## prerequisites

- 042
- 045
- 081 (`tests.support.pause_resume` exports `approver`; no `external=`)

## context_files

- `tests/runtime/test_external_event.py` as card 042 leaves it
- `tests/runtime/test_append_at_rest.py` as card 044 leaves it (for `_APPROVAL_INPUTS` pattern)
- `tests/runtime/test_inject_event.py` as card 045 leaves it

## signal contract

### Emits

- none — behavior-preserving on the three public entry points

### Consumes

- the files under `context_files`

### Invariants

- `test_the_three_doors_write_byte_identical_frames` remains; it compares `ApprovalGranted` payloads excluding seq/time/crc.
- Parametrized refusal tests for `ExternalEvent` are removed (C12: they construct only `ExternalEvent.validate`; no remaining test file covers the three-door `reserved` / `not canonical` checks).

## artifact contract

### Files created

- none

### Files modified

- `tests/runtime/test_external_event.py` — replace the entire file with:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that an outside ApprovalGranted is recorded the same way from each entry."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
import rfc8785
from msgspec import Struct

from substrate.producer.input_producer import input_producer
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.termination.policy import quiescence
from substrate.topology.at_rest import append_input
from substrate.topology.runtime import Runtime
from substrate.topology.topology import Initial, Topology
from tests.support.pause_resume import ApprovalGranted, approver, pause_resume_topology


_APPROVAL_INPUTS = input_producer(ApprovalGranted)


def _resumable_pause() -> Topology:
    return pause_resume_topology


class Beat(Struct, frozen=True):
    n: int


async def _pulse(_inp: object) -> AsyncIterator[Beat]:
    for beat in range(1, 5):
        await asyncio.sleep(0.1)
        yield Beat(n=beat)


def _live_pulse_topo() -> Topology:
    pulse = Producer(_pulse, (Beat,))
    return Topology(
        producers=(pulse, _APPROVAL_INPUTS),
        initial=(Initial(pulse, input=None),),
        termination=quiescence(),
    )


def _frame_bytes(record_root: Path, kind: str) -> bytes:
    frames = [frame for frame in read_record(record_root) if frame["kind"] == kind]
    assert len(frames) == 1
    return rfc8785.dumps(
        {name: value for name, value in frames[0].items() if name not in ("seq", "t", "crc", "producer")}
    )


@pytest.mark.asyncio
async def test_the_three_doors_write_byte_identical_frames(tmp_path: Path) -> None:
    event = ApprovalGranted(approved=True)

    resumed_root = tmp_path / "resume"
    paused = await Runtime(resumed_root, persistent=True).run(_resumable_pause())
    assert paused.status == "paused"
    await Runtime(resumed_root, persistent=True).resume_with(
        _resumable_pause(), Initial(approver, event)
    )

    at_rest_root = tmp_path / "at_rest"
    paused = await Runtime(at_rest_root, persistent=True).run(_resumable_pause())
    assert paused.status == "paused"
    append_input(at_rest_root, Initial(approver, event))

    injected_root = tmp_path / "inject"
    runtime = Runtime(injected_root)

    async def start_midway() -> None:
        await asyncio.sleep(0.2)
        runtime.start_producer(Initial(_APPROVAL_INPUTS, event))

    await asyncio.gather(runtime.run(_live_pulse_topo()), start_midway())

    resumed = _frame_bytes(resumed_root, "ApprovalGranted")
    assert _frame_bytes(at_rest_root, "ApprovalGranted") == resumed
    assert _frame_bytes(injected_root, "ApprovalGranted") == resumed
```

### Content assertions

- `sh -c '! grep -nE "ExternalEvent|append_at_rest|inject_event|resume_event|external_event|external=" tests/runtime/test_external_event.py'` exits 0.

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/test_external_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/runtime/test_external_event.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_external_event.py` returns 0

## observation contract

None.

## rules

- 12: three doors from pass 3 public API.
- 21: compares recorded payloads, not `ExternalEvent` internals.

## done criteria

The external-event runtime module names no deprecated module and keeps one byte-identity test across the three entries.

## notes

Comparing frames without `producer` fields: all three paths now attach an input Producer; the payload of `ApprovalGranted` must still match across doors.

Removed tests (C12): parametrized `ExternalEvent.validate` tests named only the deleted `external_event` module.

## self-review checklist

- [x] One file.