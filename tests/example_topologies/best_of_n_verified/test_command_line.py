# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of best-of-N verified drafts as many answers as its flags say."""

import pytest

from example_topologies.best_of_n_verified.command_line import main
from example_topologies.best_of_n import Candidate, Verdict
from example_topologies.recorded_events import recorded


def test_the_flags_set_the_number_of_drafts(tmp_path):
    assert main(["--candidates", "4", "--rounds", "1", "--root", str(tmp_path)]) == 0

    assert len(recorded(tmp_path, Candidate)) == 4
    assert {verdict.source for verdict in recorded(tmp_path, Verdict)} == {"check"}


def test_no_candidates_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit):
        main(["--candidates", "0", "--root", str(tmp_path)])

    assert "n must be >= 1, got 0" in capsys.readouterr().err
