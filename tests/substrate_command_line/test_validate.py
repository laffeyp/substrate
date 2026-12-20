# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `substrate validate` refuses a topology no run can drive, and says why."""

import pytest
from click.testing import CliRunner

from substrate_command_line import main
from substrate_command_line.utils import EXIT_CONFIG
from substrate.topology.topology import Topology

without_initial = Topology()
no_topology = 3


@pytest.mark.parametrize(
    ("attribute", "reason"),
    [
        ("without_initial", "RegistrationError: topology has no initial producer"),
        ("no_topology", "is of type int, not a Topology"),
    ],
)
def test_what_no_run_can_drive_is_refused(attribute: str, reason: str) -> None:
    result = CliRunner().invoke(main, ["validate", "--topology-module", f"{__file__}:{attribute}"])

    assert result.exit_code == EXIT_CONFIG
    assert result.stderr.startswith("[FAIL] ")
    assert reason in result.stderr
