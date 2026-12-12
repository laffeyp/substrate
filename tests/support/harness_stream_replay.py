# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations

import sys
from pathlib import Path

from substrate.agents.command_line.responder import CommandLineResponder

FIXTURES = Path(__file__).parent.parent / "fixtures" / "harness_streams"

# A stand-in CLI: prints a saved stream whatever its arguments, as a harness would.
REPLAY = "import sys; sys.stdout.write(open(sys.argv[1]).read())"


def replaying(name: str, fmt: str) -> CommandLineResponder:
    return CommandLineResponder(
        [sys.executable, "-c", REPLAY, str(FIXTURES / name)], name="replay", stream_format=fmt
    )
