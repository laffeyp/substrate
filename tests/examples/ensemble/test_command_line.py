# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of the ensemble runs what its flags say."""

import pytest

from examples.ensemble import Candidate, Verdict
from examples.ensemble.command_line import main
from substrate.event.lifecycle import ProducerCancelled
from tests.support.recorded_events import recorded


def test_the_command_records_five_answers_and_a_verdict(tmp_path):
    assert main(["--root", str(tmp_path)]) == 0

    assert len(recorded(tmp_path, Candidate)) == 5
    assert len(recorded(tmp_path, Verdict)) == 1


def test_two_members_that_linger_are_cancelled(tmp_path):
    main(["--linger", "5", "--root", str(tmp_path)])

    assert len(recorded(tmp_path, Candidate)) == 3
    assert len(recorded(tmp_path, ProducerCancelled)) == 2


def test_a_quorum_of_more_than_the_members_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit):
        main(["--quorum", "9", "--root", str(tmp_path)])

    assert "quorum must be <= 5 members, got 9" in capsys.readouterr().err
