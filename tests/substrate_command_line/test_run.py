# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `substrate run` refuses what it cannot run, with its exit code and record root."""

import time
from pathlib import Path

import pytest
from click.testing import CliRunner
from msgspec import Struct

from substrate_command_line import main
from substrate_command_line.utils import EXIT_CONFIG, EXIT_LOCKED
from substrate.producer.producer import Producer
from substrate.record.locking import acquire_lock, release_lock
from substrate.topology.topology import Initial, Topology


class Note(Struct, frozen=True):
    text: str


async def write(topic):
    yield Note(text=topic)


_WRITER = Producer(write, (Note,))
essay = Topology(producers=(_WRITER,), initial=(Initial(_WRITER, "tides"),))


@pytest.mark.parametrize("following", [[], ["--tail"]])
def test_a_locked_record_is_refused(tmp_path: Path, following: list[str]) -> None:
    lock = acquire_lock(tmp_path, start_time=time.time())
    arguments = ["--topology-module", f"{__file__}:essay", "--root", str(tmp_path), "--persistent"]

    result = CliRunner().invoke(main, ["run", *arguments, *following])
    release_lock(lock)

    assert result.exit_code == EXIT_LOCKED
    assert result.stdout == f"{tmp_path}\n"
    assert "[lock]" in result.stderr


def test_an_attribute_that_is_no_topology_is_refused(tmp_path: Path) -> None:
    result = CliRunner().invoke(
        main, ["run", "--topology-module", f"{__file__}:write", "--root", str(tmp_path)]
    )

    assert result.exit_code == EXIT_CONFIG
    assert result.stdout == f"{tmp_path}\n"
    assert "is of type function, not a Topology" in result.stderr
