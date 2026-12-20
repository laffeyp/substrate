# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests how `substrate tail` prints events, which ones it picks, and that it can follow."""

import json
from pathlib import Path

import pytest
from click.testing import CliRunner
from msgspec import Struct

from substrate_command_line import main
from substrate.event.kinds import RUN_FINALISED, RUN_STARTED
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.topology.topology import Initial, Topology


class Note(Struct, frozen=True):
    text: str


async def write(topic):
    yield Note(text=topic)


async def review(topic):
    yield Note(text=f"more on {topic}")


_WRITER = Producer(write, (Note,))
_REVIEWER = Producer(review, (Note,))
_ESSAY = Topology(
    producers=(_WRITER, _REVIEWER),
    initial=(Initial(_WRITER, "tides"), Initial(_REVIEWER, "tides")),
)


@pytest.fixture
async def record(tmp_path: Path) -> Path:
    await _ESSAY.run(tmp_path)
    return tmp_path


def _tail(record: Path, *options: str) -> list[dict]:
    result = CliRunner().invoke(main, ["tail", str(record), "--format", "jsonl", *options])
    assert result.exit_code == 0, result.output
    return [json.loads(line) for line in result.stdout.splitlines()]


def test_tail_prints_one_aligned_line_for_each_event(record: Path) -> None:
    result = CliRunner().invoke(main, ["tail", str(record)])

    lines = result.stdout.splitlines()
    assert result.exit_code == 0, result.output
    assert lines[0].split()[:2] == ["seq=0", RUN_STARTED]
    assert [line.split()[0] for line in lines] == [f"seq={frame['seq']}" for frame in _tail(record)]
    assert "text=tides" in result.stdout


def test_tail_prints_each_event_whole_as_json(record: Path) -> None:
    assert _tail(record) == list(read_record(record))


def test_tail_prints_the_events_of_the_kinds_it_is_given(record: Path) -> None:
    frames = _tail(record, "--kind", f"Note,{RUN_FINALISED}")

    assert [frame["kind"] for frame in frames] == ["Note", "Note", RUN_FINALISED]


def test_tail_prints_the_events_of_one_kind_of_producer(record: Path) -> None:
    frames = _tail(record, "--kind", "Note", "--producer", "writ")

    assert [frame["payload"]["text"] for frame in frames] == ["tides"]


def test_tail_prints_the_events_of_one_producer_by_its_reference(record: Path) -> None:
    producer = _tail(record, "--kind", "Note", "--producer", "review")[0]["producer"]
    reference = f"{producer['kind']}[{producer['instance']}]"

    frames = _tail(record, "--kind", "Note", "--producer", reference)

    assert [frame["payload"]["text"] for frame in frames] == ["more on tides"]


def test_tail_prints_the_events_from_a_seq_on(record: Path) -> None:
    last = _tail(record)[-1]["seq"]

    frames = _tail(record, "--since", str(last - 1))

    assert [frame["seq"] for frame in frames] == [last - 1, last]


def test_tail_follows_a_record_until_the_run_is_finalised(record: Path) -> None:
    frames = _tail(record, "--follow", "--until-finalised")

    assert frames == _tail(record)
    assert frames[-1]["kind"] == RUN_FINALISED
