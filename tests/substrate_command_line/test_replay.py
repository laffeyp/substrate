# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the verdict of `substrate replay` at each level, and its comparison of two records."""

from pathlib import Path

from click.testing import CliRunner, Result
from msgspec import Struct

from substrate_command_line import main
from substrate_command_line.utils import EXIT_FAILED, EXIT_OK
from substrate.producer.producer import Producer
from substrate.topology.topology import Initial, Topology


class Note(Struct, frozen=True):
    text: str


async def write(topic):
    yield Note(text=topic)


_WRITER = Producer(write, (Note,))
_STEADY_WRITER = Producer(write, (Note,), deterministic=True)


def _essay(writer: Producer, topic: str) -> Topology:
    return Topology(producers=(writer,), initial=(Initial(writer, topic),))


def _replay(root: Path, *options: str) -> Result:
    return CliRunner().invoke(main, ["replay", str(root), *options])


async def test_level_2_verifies_the_input_of_every_decision(tmp_path: Path) -> None:
    await _essay(_WRITER, "tides").run(tmp_path)

    result = _replay(tmp_path, "--level", "2")

    assert result.exit_code == EXIT_OK, result.output
    assert "[OK] Level 2 replay successful." in result.stdout
    assert "Decisions verified: 1" in result.stdout


async def test_level_3b_is_said_to_be_deferred(tmp_path: Path) -> None:
    await _essay(_WRITER, "tides").run(tmp_path)

    result = _replay(tmp_path, "--level", "3b")

    assert result.exit_code == EXIT_FAILED
    assert result.stderr.startswith("[deferred] ")


async def test_level_3a_holds_for_a_deterministic_run(tmp_path: Path) -> None:
    await _essay(_STEADY_WRITER, "tides").run(tmp_path)

    result = _replay(tmp_path, "--level", "3a")

    assert result.exit_code == EXIT_OK, result.output
    assert "[OK] Level 3(a) preconditions verified" in result.stdout
    assert "Decisions verified: 1" in result.stdout


async def test_level_3a_is_refused_for_a_run_that_may_vary(tmp_path: Path) -> None:
    await _essay(_WRITER, "tides").run(tmp_path)

    result = _replay(tmp_path, "--level", "3a")

    assert result.exit_code == EXIT_FAILED
    assert "refused: non-deterministic Producer kinds present: ['write']" in result.stderr


async def test_replay_names_the_first_event_where_two_records_differ(tmp_path: Path) -> None:
    await _essay(_WRITER, "tides").run(tmp_path / "one")
    await _essay(_WRITER, "rivers").run(tmp_path / "other")

    result = _replay(tmp_path / "one", "--diff", str(tmp_path / "other"))

    assert result.exit_code == EXIT_OK
    assert "first divergence at index 1" in result.stdout
