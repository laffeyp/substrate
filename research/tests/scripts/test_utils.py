# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what the research scripts share, without a model, a container or the network."""

from __future__ import annotations

from pathlib import Path

import pytest

from research.scripts.utils import (
    Score,
    across_repos,
    append_row,
    foreign_fingerprints,
    one_segment,
    pace,
    print_score,
    rows_by_cell,
    solve_and_grade_each,
)


def _instance(repo, number, *, is_leaking=False):
    tests = "src/a.py" if is_leaking else "tests/test_a.py"
    return {
        "instance_id": f"{repo}-{number}",
        "repo": repo,
        "patch": "+++ b/src/a.py\n",
        "test_patch": f"+++ b/{tests}\n",
        "FAIL_TO_PASS": ["tests/test_a.py::test_a"],
    }


def test_instances_are_taken_from_one_repository_after_another():
    instances = [_instance("b", 1), _instance("a", 1), _instance("a", 2), _instance("a", 3)]

    chosen = across_repos(instances, 3)

    assert [instance["instance_id"] for instance in chosen] == ["a-1", "b-1", "a-2"]


def test_an_instance_the_firewall_refuses_is_not_taken():
    instances = [_instance("a", 1, is_leaking=True), _instance("a", 2)]

    assert [instance["instance_id"] for instance in across_repos(instances, 5)] == ["a-2"]


def test_a_failed_solve_is_kept_and_an_empty_patch_is_not_graded(tmp_path, capsys):
    def solve(instance):
        if instance["instance_id"] == "a-1":
            raise RuntimeError("no container")
        return ""

    score = solve_and_grade_each([_instance("a", 1), _instance("a", 2)], solve, tmp_path)

    assert score == Score(resolved=[], errors=[("a-1", "solve: RuntimeError")])
    printed = capsys.readouterr().out
    assert "--- a-1 (a) ---\n  SOLVE FAILED: RuntimeError: no container\n" in printed
    assert "--- a-2 (a) ---\n  no patch produced\n" in printed


def test_a_score_names_what_resolved_and_what_failed(capsys):
    print_score("HOST-BACKEND SCORE", "model=m", 3, Score(["a-1"], [("a-2", "grade: OSError")]))

    assert capsys.readouterr().out == (
        "\n==================== HOST-BACKEND SCORE ====================\n"
        "model=m | instances=3 | errors=1\n"
        "RESOLVED: 1/3 -> ['a-1']\n"
        "  err a-2: grade: OSError\n"
    )


def test_a_cells_file_is_read_back_by_cell(tmp_path):
    cells = tmp_path / "cells.jsonl"
    row = {"arm": "full", "case_id": "c1", "trial": 0, "config_fp": "abc"}

    append_row(cells, row)

    assert rows_by_cell(cells) == {("full", "c1", 0): row}
    assert foreign_fingerprints([row, {"config_fp": None}], "def") == {"abc"}
    assert foreign_fingerprints([row], "abc") == set()


def test_a_cells_file_that_is_not_there_has_no_rows():
    assert rows_by_cell(Path("no-such-cells.jsonl")) == {}


def test_one_segment_of_a_record_is_read_and_no_other(tmp_path):
    for number in (1, 2):
        (tmp_path / f"events-00000{number}.jsonl").write_text('{"kind": "SelectedPatch"}\n')

    assert one_segment(tmp_path) == [{"kind": "SelectedPatch"}]


def test_a_record_without_a_segment_is_not_one_with_an_empty_segment(tmp_path):
    assert one_segment(tmp_path) is None

    (tmp_path / "events-000001.open.jsonl").touch()

    assert one_segment(tmp_path) == []


def test_the_pace_tells_the_time_that_is_left():
    per_minute, minutes_left = pace(done=10, total=40, elapsed_seconds=60.0)

    assert per_minute == pytest.approx(10.0)
    assert minutes_left == pytest.approx(3.0)
