# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of the code review reads the file and keeps to the flags it is given."""

import pytest

from example_topologies.code_review import CritiquePosted, VerdictRendered
from example_topologies.code_review.command_line import main
from substrate.event.lifecycle import ProducerCancelled
from example_topologies.recorded_events import recorded


def _summaries(root):
    return {critique.role: critique.summary for critique in recorded(root, CritiquePosted)}


def test_the_reviewers_read_the_file_they_are_given(tmp_path):
    (tmp_path / "one.py").write_text("x = 1\n")
    (tmp_path / "two.py").write_text("x = 2\n")

    codes = [
        main([str(tmp_path / name), "--root", str(tmp_path / name[:3])])
        for name in ("one.py", "two.py")
    ]

    assert codes == [0, 0]
    assert _summaries(tmp_path / "one") != _summaries(tmp_path / "two")


def test_only_the_roles_that_are_named_review(tmp_path):
    main(["--roles", "style", "security", "--root", str(tmp_path)])

    (verdict,) = recorded(tmp_path, VerdictRendered)
    assert set(_summaries(tmp_path)) == {"style", "security"}
    assert verdict.n_critiques == 2


def test_the_slow_reviewers_are_cancelled_after_the_verdict(tmp_path):
    main(["--slow-roles", "style", "--linger", "5", "--root", str(tmp_path)])

    cancelled = [event.producer.kind for event in recorded(tmp_path, ProducerCancelled)]
    assert cancelled == ["reviewer-style"]


def test_the_quorum_is_the_number_of_critiques_the_judge_reads(tmp_path):
    main(["--quorum", "5", "--root", str(tmp_path)])

    (verdict,) = recorded(tmp_path, VerdictRendered)
    assert verdict.n_critiques == 5


def test_a_file_that_cannot_be_read_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit) as refusal:
        main([str(tmp_path / "none.py"), "--root", str(tmp_path / "run")])

    assert refusal.value.code == 2
    assert "none.py cannot be read" in capsys.readouterr().err
    assert not (tmp_path / "run").exists()
