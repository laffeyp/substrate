# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of the ensemble runs what its flags say."""

import pytest

from example_topologies.ensemble import Candidate, Verdict
from example_topologies.ensemble.command_line import main
from substrate.event.lifecycle import ProducerCancelled
from example_topologies.recorded_events import recorded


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


def test_the_command_tells_the_answers_the_verdict_and_who_was_cancelled(tmp_path, capsys):
    main(["--linger", "5", "--root", str(tmp_path)])

    told = capsys.readouterr().err
    candidates, (verdict,) = recorded(tmp_path, Candidate), recorded(tmp_path, Verdict)
    distinct = len({candidate.answer for candidate in candidates})
    assert all(f"{each.member} answered {each.answer!r}" in told for each in candidates)
    assert f"the verdict is {verdict.chosen}: {verdict.answer!r}" in told
    assert "answer-m3 was cancelled" in told
    assert f"{distinct} distinct answers among 3" in told
