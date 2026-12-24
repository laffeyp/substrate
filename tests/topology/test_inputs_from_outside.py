# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that an input from outside is recorded alike on resume, at rest and in a live run."""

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
        {
            name: value
            for name, value in frames[0].items()
            if name not in ("seq", "t", "crc", "producer")
        }
    )


@pytest.mark.asyncio
async def test_the_three_ways_in_write_the_same_frame(tmp_path: Path) -> None:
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
