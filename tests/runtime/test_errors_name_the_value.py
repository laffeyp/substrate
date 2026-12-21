# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that an error, raised or written to the run record, names the value it failed on."""

from __future__ import annotations

from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from msgspec import Struct

from substrate.event.kinds import PRODUCER_FAILED
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.termination.policy import quiescence
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
from substrate.utils import describe_error
from substrate.record.projections.divergence import error_sentinel
from substrate_testing.exception_repr_sites import sites_writing_a_repr


class Tick(Struct, frozen=True):
    n: int


def test_an_oserror_names_its_path(tmp_path: Path) -> None:
    missing = tmp_path / "no-such-folder" / "file.txt"
    with pytest.raises(FileNotFoundError) as raised:
        missing.read_text()

    text = describe_error(raised.value)

    assert text.startswith("FileNotFoundError: ")
    assert str(missing) in text


def test_a_chained_error_names_its_cause(tmp_path: Path) -> None:
    missing = tmp_path / "gone"
    with pytest.raises(RuntimeError) as raised:
        try:
            missing.read_text()
        except FileNotFoundError as inner:
            raise RuntimeError("could not load the role file") from inner

    text = describe_error(raised.value)

    assert text.startswith(
        "RuntimeError: could not load the role file; caused by FileNotFoundError: "
    )
    assert str(missing) in text


def test_an_empty_message_names_the_class() -> None:
    assert describe_error(TimeoutError()) == "TimeoutError"


async def test_producer_failed_names_the_path(tmp_path: Path) -> None:
    missing = tmp_path / "missing-input.txt"

    async def _reads(_inp: object) -> AsyncIterator[Tick]:
        missing.read_text()
        yield Tick(n=1)

    reader = Producer(_reads, (Tick,))
    topo = Topology(
        producers=(reader,), initial=(Initial(reader, input=None),), termination=quiescence()
    )

    await Runtime(tmp_path / "rec").run(topo)
    failed = [e["payload"] for e in read_record(tmp_path / "rec") if e["kind"] == PRODUCER_FAILED]
    assert len(failed) == 1
    assert str(missing) in failed[0]["error"], failed[0]["error"]


def test_the_inspector_still_keeps_the_class() -> None:
    assert (
        error_sentinel("FileNotFoundError: [Errno 2] No such file or directory: '/x'")
        == "<FileNotFoundError>"
    )
    assert (
        error_sentinel("FileNotFoundError(2, 'No such file or directory')") == "<FileNotFoundError>"
    )


def test_no_record_site_writes_a_repr() -> None:
    offenders = sites_writing_a_repr(
        [
            "bus/open_bus.py",
            "producer/supervisor.py",
            "termination/terminator.py",
            "topology/run_start.py",
            "topology/runtime.py",
            "topology/topology.py",
            "trigger/firing.py",
        ]
    )
    assert not offenders, offenders
