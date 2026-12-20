# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of the adversarial pair runs it for the attempts it is given."""

import pytest

from example_topologies.adversarial_pair import Artifact
from example_topologies.adversarial_pair.command_line import main
from example_topologies.recorded_events import recorded


@pytest.mark.parametrize(("attempts", "versions"), [("0", [0]), ("1", [0, 1])])
def test_the_command_runs_the_attempts_it_is_given(tmp_path, attempts, versions):
    exit_code = main(["--root", str(tmp_path), "--max-attempts", attempts])

    assert exit_code == 0
    assert [artifact.version for artifact in recorded(tmp_path, Artifact)] == versions


def test_fewer_than_no_attempts_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit):
        main(["--root", str(tmp_path), "--max-attempts", "-1"])

    assert "max_attempts must be >= 0, got -1" in capsys.readouterr().err
