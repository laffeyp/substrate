# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `substrate stats` prints a run's sidecar, and says when there is none."""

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


_WRITER = Producer(write, (Note,))
_ESSAY = Topology(producers=(_WRITER,), initial=(Initial(_WRITER, "tides"),))


async def test_the_entries_of_a_sidecar_are_counted_and_printed(tmp_path: Path) -> None:
    await _ESSAY.run(tmp_path, writer_stats=True)

    result = CliRunner().invoke(main, ["stats", str(tmp_path), "--sidecar", "writer_stats"])

    heading, *entries = result.stdout.splitlines()
    assert result.exit_code == EXIT_OK, result.output
    assert heading == f"writer_stats: {len(entries)} record(s)"
    assert entries


async def test_a_run_that_kept_no_sidecar_is_said_to_have_none(tmp_path: Path) -> None:
    await _ESSAY.run(tmp_path)

    result = CliRunner().invoke(main, ["stats", str(tmp_path)])

    assert result.exit_code == EXIT_OK, result.output
    assert result.stdout == ""
    assert result.stderr.startswith("[empty] no writer_stats sidecar at ")
