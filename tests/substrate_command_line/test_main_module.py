# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `python -m substrate` is the command `substrate`."""

import asyncio
import subprocess
import sys
from pathlib import Path

from msgspec import Struct

from substrate.producer.producer import Producer
from substrate.topology.topology import Initial, Topology


class Note(Struct, frozen=True):
    text: str


async def write(topic):
    yield Note(text=topic)


_WRITER = Producer(write, (Note,))
_ESSAY = Topology(producers=(_WRITER,), initial=(Initial(_WRITER, "tides"),))


def test_python_m_substrate_runs_a_verb(tmp_path: Path) -> None:
    asyncio.run(_ESSAY.run(tmp_path))

    finished = subprocess.run(
        [sys.executable, "-m", "substrate", "replay", str(tmp_path)],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )

    assert finished.returncode == 0, finished.stderr
    assert "replay successful" in finished.stdout
