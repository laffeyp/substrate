# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what `substrate inspect` answers about causes, a range of events and another record."""

from pathlib import Path

import pytest
from click.testing import CliRunner
from msgspec import Struct

from substrate_command_line import main
from substrate_command_line.utils import EXIT_CONFIG, EXIT_OK
from substrate.event.kinds import PRODUCER_STARTED
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.topology.topology import Initial, Topology


class Note(Struct, frozen=True):
    text: str


async def write(topic):
    yield Note(text=topic)


_WRITER = Producer(write, (Note,))


def _essay(topic: str) -> Topology:
    return Topology(producers=(_WRITER,), initial=(Initial(_WRITER, topic),))


@pytest.fixture
async def record(tmp_path: Path) -> Path:
    root = tmp_path / "record"
    await _essay("tides").run(root)
    return root


@pytest.fixture
def writer(record: Path) -> str:
    started = next(frame for frame in read_record(record) if frame["kind"] == PRODUCER_STARTED)
    return f"write[{started['payload']['producer']['instance']}]"


def test_the_cause_of_an_initial_producer_is_the_start_of_the_run(
    record: Path, writer: str
) -> None:
    result = CliRunner().invoke(main, ["inspect", str(record), "--producer", writer, "--why"])

    assert result.exit_code == EXIT_OK, result.output
    assert result.stdout.startswith(f"producer={writer}\n")
    assert "caused_by:\n  seq=" in result.stdout
    assert "RunStarted" in result.stdout


def test_the_ancestry_of_an_initial_producer_ends_at_the_start_of_the_run(
    record: Path, writer: str
) -> None:
    result = CliRunner().invoke(main, ["inspect", str(record), "--producer", writer, "--ancestry"])

    assert result.exit_code == EXIT_OK, result.output
    assert result.stdout.startswith(f"{writer}  caused_by RunStarted at seq=")


def test_a_producer_the_record_does_not_hold_is_refused_in_one_line(record: Path) -> None:
    result = CliRunner().invoke(main, ["inspect", str(record), "--producer", "judge", "--why"])

    assert result.exit_code == EXIT_CONFIG
    assert result.stderr.startswith("[config] ")
    assert len(result.stderr.splitlines()) == 1


def test_a_range_that_runs_backward_is_refused_in_one_line(record: Path) -> None:
    result = CliRunner().invoke(main, ["inspect", str(record), "--between", "5", "2"])

    assert result.exit_code == EXIT_CONFIG
    assert result.stderr == "[config] decisions_between: a=5 > b=2\n"


async def test_the_first_event_where_two_records_differ_is_named(
    record: Path, tmp_path: Path
) -> None:
    other = tmp_path / "other"
    await _essay("rivers").run(other)

    same = CliRunner().invoke(main, ["inspect", str(record), "--diff", str(record)])
    different = CliRunner().invoke(main, ["inspect", str(record), "--diff", str(other)])

    assert "no divergence" in same.stdout
    assert "first divergence at index 1" in different.stdout
