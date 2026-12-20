# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of the coding flow makes the candidates and the rounds it is asked for."""

import pytest

from example_topologies.best_of_n import Candidate, Exhausted, Solved, Verdict
from example_topologies.coding_flow.command_line import main
from example_topologies.recorded_events import recorded


def test_the_last_of_the_candidates_passes_the_gate(tmp_path):
    exit_code = main(["--candidates", "2", "--root", str(tmp_path)])

    assert exit_code == 0
    assert len(recorded(tmp_path, Candidate)) == 2
    assert recorded(tmp_path, Solved) == [Solved(round=1, slot=1)]


def test_a_gate_without_time_fails_every_round(tmp_path):
    main(["--candidates", "1", "--rounds", "2", "--timeout", "0.01", "--root", str(tmp_path)])

    assert {verdict.summary for verdict in recorded(tmp_path, Verdict)} == {
        "gate timed out after 0.01s"
    }
    assert recorded(tmp_path, Exhausted) == [Exhausted(rounds=2)]


def test_no_candidates_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit) as refusal:
        main(["--candidates", "0", "--root", str(tmp_path)])

    assert refusal.value.code == 2
    assert "--candidates must be >= 1, got 0" in capsys.readouterr().err
