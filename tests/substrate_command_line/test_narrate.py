# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `substrate narrate` tells a run's failures, and cries no wolf over a good run."""

from pathlib import Path

from click.testing import CliRunner
from msgspec import Struct

from substrate.producer.producer import Producer
from substrate.topology.topology import Initial, Topology
from substrate_command_line import main
from substrate_command_line.utils import EXIT_OK


class Note(Struct, frozen=True):
    text: str


async def write(topic):
    yield Note(text=topic)


async def give_up(_topic):
    raise RuntimeError("boom")
    yield Note(text="never")


def _essay(body) -> Topology:
    writer = Producer(body, (Note,))
    return Topology(producers=(writer,), initial=(Initial(writer, "tides"),))


async def test_a_summary_counts_the_failures_in_its_first_line(tmp_path: Path) -> None:
    await _essay(give_up).run(tmp_path)

    result = CliRunner().invoke(main, ["narrate", str(tmp_path), "--summary"])

    assert result.exit_code == EXIT_OK, result.output
    assert result.stdout.startswith("Run finalised WITH 1 FAILURE: ")


async def test_a_summary_of_a_good_run_names_no_failure(tmp_path: Path) -> None:
    await _essay(write).run(tmp_path)

    result = CliRunner().invoke(main, ["narrate", str(tmp_path), "--summary"])

    assert result.exit_code == EXIT_OK, result.output
    assert result.stdout.startswith("Run finalised")
    assert "FAILURE" not in result.stdout


async def test_a_story_tells_a_failure_and_counts_it_at_its_end(tmp_path: Path) -> None:
    await _essay(give_up).run(tmp_path)

    result = CliRunner().invoke(main, ["narrate", str(tmp_path)])

    assert result.exit_code == EXIT_OK, result.output
    assert "FAILED" in result.stdout
    assert result.stderr.startswith("[warning] 1 authoring failure(s) above")
