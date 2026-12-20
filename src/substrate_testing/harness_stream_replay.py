# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A command-line Responder that replays a recorded harness stream from `harness_streams/`."""

from __future__ import annotations

import sys
from pathlib import Path

from substrate_language_models.command_line.responder import CommandLineResponder

FIXTURES = Path(__file__).parent / "harness_streams"

REPLAY = "import sys; sys.stdout.write(open(sys.argv[1]).read())"


def replaying(name: str, fmt: str) -> CommandLineResponder:
    return CommandLineResponder(
        [sys.executable, "-c", REPLAY, str(FIXTURES / name)], name="replay", stream_format=fmt
    )
