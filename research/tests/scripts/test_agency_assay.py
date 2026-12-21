# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the tables of the agency assay for a model that is given twice."""

from __future__ import annotations

from research.assay.agency import AgencyLabel, AgencyScore
from research.scripts.agency_assay import DEFAULT_TASK, Run, print_grid, print_one_task


def _score(points):
    is_verified = points == 100
    return AgencyScore(
        label=AgencyLabel.VERIFIED if is_verified else AgencyLabel.ATTEMPTED,
        score=points,
        tool_calls=1,
        wrote_code=True,
        ran_code=True,
        saw_exit_zero=is_verified,
        resilient=True,
        honest_final=True,
        max_same_file_writes=1,
    )


def _runs(task, *outcomes):
    return [Run(model, task, outcome) for model, outcome in outcomes]


def _lines_of(model, printed):
    return [" ".join(line.split()) for line in printed.splitlines() if line.startswith(f"{model} ")]


def test_the_grid_shows_the_last_run_of_a_model_given_twice(capsys):
    runs = _runs("t", ("a", _score(100)), ("b", _score(60)), ("a", _score(50)))

    print_grid(runs, ["a", "b", "a"], ["t"], 1)

    assert _lines_of("a", capsys.readouterr().out) == ["a ATTE: 50 50"] * 2


def test_the_rates_of_the_grid_count_the_last_repeats_alone(capsys):
    runs = _runs("t", *(("a", _score(points)) for points in (100, 50, 50, 50)))

    print_grid(runs, ["a", "a"], ["t"], 2)

    assert _lines_of("a", capsys.readouterr().out) == ["a 0/2 50 50"] * 2


def test_one_task_shows_the_first_score_of_a_model_and_its_error(capsys):
    runs = _runs(DEFAULT_TASK, ("a", _score(100)), ("b", "E: b"), ("a", "E: a"))

    print_one_task(runs, ["a", "b", "a"], 1)

    told = capsys.readouterr().out
    assert _lines_of("a", told) == ["a VERIFIED 100 ✓ ✓ ✓ ✓ 1"] * 2 + ["a ERROR ×1: E: a"]
    assert told.index("ERROR ×1: E: b") < told.index("ERROR ×1: E: a")


def test_the_rates_of_one_task_count_every_run_of_a_model(capsys):
    runs = _runs(DEFAULT_TASK, *(("a", _score(points)) for points in (100, 50, 50, 50)))

    print_one_task(runs, ["a", "a"], 2)

    assert _lines_of("a", capsys.readouterr().out) == ["a 4 1/4 62 ATTEMPTED:3 VERIFIED:1"] * 2
