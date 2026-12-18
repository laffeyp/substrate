# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `terminal_output` gives the last payload a run's application emitted."""

from pathlib import Path

import pytest
from msgspec import Struct

from substrate.producer.definition import Producer
from substrate.record.projections.summary import terminal_output
from substrate.runtime.execution import Runtime
from substrate.termination.policy import quiescence
from substrate.topology.definition import Initial, Topology


class Said(Struct, frozen=True):
    text: str


async def speak(_input):
    for text in ("one", "two", "한"):
        yield Said(text=text)


_speaker = Producer(speak, (Said,))
_speaking = Topology(
    producers=(_speaker,),
    initial=(Initial(_speaker, input=None),),
    termination=quiescence(),
)


async def test_terminal_output_is_the_last_application_payload(tmp_path: Path) -> None:
    root = tmp_path / "run"
    await Runtime(root).run(_speaking)

    output = terminal_output(str(root))

    assert output == {"text": "한"}


def test_terminal_output_of_a_folder_with_no_record_is_none(tmp_path: Path) -> None:
    assert terminal_output(str(tmp_path)) is None


@pytest.mark.parametrize(
    ("written", "damaged"),
    [(b'"two"', b'"twx"'), ("한".encode(), b"\xed\xb5\x9c")],
    ids=["a-changed-letter", "one-bit-makes-a-lone-surrogate"],
)
async def test_terminal_output_of_a_damaged_record_is_none(
    tmp_path: Path, written: bytes, damaged: bytes
) -> None:
    root = tmp_path / "run"
    await Runtime(root).run(_speaking)
    (segment,) = root.glob("events-*.jsonl")
    segment.write_bytes(segment.read_bytes().replace(written, damaged))

    output = terminal_output(str(root))

    assert output is None
