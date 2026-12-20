# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command line gives the version of the library it belongs to."""

from click.testing import CliRunner

import substrate
from substrate_command_line import main


def test_the_command_gives_the_version_of_the_library() -> None:
    result = CliRunner().invoke(main, ["--version"])

    assert result.exit_code == 0
    assert result.stdout == f"substrate {substrate.__version__}\n"
