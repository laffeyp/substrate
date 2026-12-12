# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`ExternalEvent` (B10): one check for the three doors an application event enters by, and one
frame on disk whichever door it used.

The doors are `Runtime.resume`, `Runtime.inject_event` and `append_at_rest`. A frame carries a
sequence number, a timestamp and a checksum that differ per record; with those three removed the
frame the event wrote must be the same bytes.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

import pytest
import rfc8785
from msgspec import Struct

from substrate.kernel.external_event import ExternalEvent, append_at_rest
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.producer import Producer
from substrate.kernel.runtime import Runtime
from substrate.kernel.termination import quiescence
from substrate.kernel.topology import Initial, RegistrationError, Topology
from tests.support.pause_resume import ApprovalGranted, pause_resume_topology


class Beat(Struct, frozen=True):
    n: int


async def _pulse(_inp: object) -> AsyncIterator[Beat]:
    for beat in range(1, 5):
        await asyncio.sleep(0.1)
        yield Beat(n=beat)


def _inject_topology() -> Topology:
    pulse = Producer(_pulse, (Beat,))
    return Topology(
        producers=(pulse,),
        initial=(Initial(pulse, input=None),),
        termination=quiescence(),
        external=(ApprovalGranted,),
    )


def _frame_bytes(record_root: Path, kind: str) -> bytes:
    """The one frame of `kind` on the record, without the per-record seq, t and crc."""
    frames = [frame for frame in read_record(record_root) if frame["kind"] == kind]
    assert len(frames) == 1
    return rfc8785.dumps(
        {name: value for name, value in frames[0].items() if name not in ("seq", "t", "crc")}
    )


@pytest.mark.asyncio
async def test_the_three_doors_write_byte_identical_frames(tmp_path: Path) -> None:
    event = ApprovalGranted(approved=True)

    resumed_root = tmp_path / "resume"
    paused = await Runtime(resumed_root, persistent=True).run(pause_resume_topology)
    assert paused.status == "paused"
    await Runtime(resumed_root, persistent=True).resume(pause_resume_topology, resume_event=event)

    at_rest_root = tmp_path / "at_rest"
    paused = await Runtime(at_rest_root, persistent=True).run(pause_resume_topology)
    assert paused.status == "paused"
    append_at_rest(at_rest_root, event)

    injected_root = tmp_path / "inject"
    runtime = Runtime(injected_root)

    async def inject_midway() -> None:
        await asyncio.sleep(0.2)
        runtime.inject_event(event)

    await asyncio.gather(runtime.run(_inject_topology()), inject_midway())

    resumed = _frame_bytes(resumed_root, "ApprovalGranted")
    assert _frame_bytes(at_rest_root, "ApprovalGranted") == resumed
    assert _frame_bytes(injected_root, "ApprovalGranted") == resumed


class _Reserved:
    pass


_Reserved.__name__ = "substrate.Forged"


@pytest.mark.parametrize("entry", ["resume", "inject", "at_rest"])
def test_a_reserved_kind_is_refused_whichever_door_it_came_by(entry: Any) -> None:
    with pytest.raises(RegistrationError, match="reserved"):
        ExternalEvent(_Reserved(), entry).validate()


@pytest.mark.parametrize("entry", ["resume", "inject", "at_rest"])
def test_a_non_canonical_payload_is_refused_whichever_door_it_came_by(entry: Any) -> None:
    with pytest.raises(RegistrationError, match="not canonical"):
        ExternalEvent({"ratio": float("nan")}, entry).validate()
