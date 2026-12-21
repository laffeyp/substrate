# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests run_suite_with_salvage: salvage, error classes, budgets, hook, skip and concurrency."""

from __future__ import annotations

import asyncio

import pytest
from msgspec import Struct

from research.assay.oracle import LogProjectionOracle
from research.assay.run import PerCellBudget, run_suite_with_salvage
from research.assay.suite import Arm, Case, Suite
from substrate import Initial, Producer, Topology, quiescence
from substrate_assays.assay_format import CellSource, Verdict


class _Answer(Struct, frozen=True):
    text: str


class _GraderError(RuntimeError):
    pass


async def _echo(text):
    yield _Answer(text=text)


def _topology(body, text):
    producer = Producer(body, (_Answer,))
    return Topology(
        producers=(producer,), initial=(Initial(producer, text),), termination=quiescence()
    )


def _answered(envelopes):
    return next((e["payload"]["text"] for e in envelopes if e["kind"] == _Answer.__name__), None)


class _RefusesToGrade:
    def __init__(self, refused):
        self._refused = refused
        self._oracle = LogProjectionOracle(extract=_answered)

    def grade(self, record, ground_truth):
        if ground_truth == self._refused:
            raise _GraderError("oracle-crashed")
        return self._oracle.grade(record, ground_truth)


def _suite(*texts, arms=("a1",), body=_echo, oracle=None):
    return Suite(
        name="echo_suite",
        version="v1",
        cases=tuple(
            Case(case_id=f"c{i}", payload={}, ground_truth=text)
            for i, text in enumerate(texts, start=1)
        ),
        arms=tuple(
            Arm(name=name, build=lambda case: _topology(body, case.ground_truth)) for name in arms
        ),
        oracle=oracle or LogProjectionOracle(extract=_answered, metric="text_match"),
        control_arm=arms[0],
        primary_metric="text_match",
        null_rule="no-null-rule",
    )


def _as_flake(error):
    return ("timed_out" if isinstance(error, TimeoutError) else "flake", False)


@pytest.mark.parametrize("trials", [1, 2])
async def test_every_triple_runs_and_grades(tmp_path, trials):
    outcomes = await run_suite_with_salvage(
        _suite("alpha", "beta", arms=("a1", "a2")), tmp_path, trials=trials
    )

    assert len(outcomes) == 4 * trials
    assert {outcome.source for outcome in outcomes} == {CellSource.RUN}
    assert all(outcome.result is not None for outcome in outcomes)
    assert {outcome.result.verdict for outcome in outcomes} == {Verdict.PASS}


async def test_salvage_grades_the_old_record_and_runs_nothing(tmp_path):
    await _topology(_echo, "false").run(tmp_path / "old" / "a1__c1__t0")

    (outcome,) = await run_suite_with_salvage(
        _suite("true"), tmp_path / "run", salvage_dir=tmp_path / "old"
    )

    assert outcome.source is CellSource.SALVAGE
    assert outcome.result is not None
    assert outcome.result.verdict is Verdict.FAIL
    assert outcome.elapsed_ms == 0
    assert outcome.usage is not None
    assert outcome.usage.model_calls == 0
    assert not (tmp_path / "run").exists()


async def test_a_folder_that_is_not_salvageable_is_run(tmp_path):
    (tmp_path / "old" / "a1__c1__t0").mkdir(parents=True)

    (outcome,) = await run_suite_with_salvage(
        _suite("true"),
        tmp_path / "run",
        salvage_dir=tmp_path / "old",
        is_salvageable=lambda root: (root / "manifest.json").exists(),
    )

    assert outcome.source is CellSource.RUN


@pytest.mark.parametrize("classify", [None, lambda _error: ("data_bug", True)])
async def test_an_error_that_halts_is_raised_as_it_was(tmp_path, classify):
    suite = _suite("x", oracle=_RefusesToGrade("x"))

    with pytest.raises(_GraderError, match="oracle-crashed"):
        await run_suite_with_salvage(suite, tmp_path, classify_exception=classify)


async def test_a_halt_cancels_the_cells_that_still_run(tmp_path):
    ended = []

    async def wait_unless_first(text):
        if text != "x":
            try:
                await asyncio.sleep(20)
            finally:
                ended.append(text)
        yield _Answer(text=text)

    suite = _suite("x", "y", body=wait_unless_first, oracle=_RefusesToGrade("x"))

    with pytest.raises(_GraderError):
        await run_suite_with_salvage(suite, tmp_path, concurrency=2)

    assert ended == ["y"]


async def test_a_classified_flake_is_recorded_and_the_sweep_goes_on(tmp_path):
    suite = _suite("raise", "ok", oracle=_RefusesToGrade("raise"))

    outcomes = await run_suite_with_salvage(suite, tmp_path, classify_exception=_as_flake)

    failed, passed = sorted(outcomes, key=lambda outcome: outcome.case.case_id)
    assert failed.source is CellSource.ERROR
    assert failed.exception_reason == "flake"
    assert failed.halt is False
    assert passed.source is CellSource.RUN


async def test_a_cell_over_its_budget_is_an_error_outcome(tmp_path):
    async def answer_late(text):
        await asyncio.sleep(20)
        yield _Answer(text=text)

    budget = PerCellBudget(time_s=0.05, reason="test-timeout")

    (outcome,) = await run_suite_with_salvage(
        _suite("x", body=answer_late),
        tmp_path,
        budget_for_cell=lambda _arm, _case: budget,
        classify_exception=_as_flake,
    )

    assert outcome.source is CellSource.ERROR
    assert outcome.exception_reason == "timed_out"
    assert outcome.budget == budget
    assert outcome.budget is not None
    assert outcome.budget.time_s == 0.05
    assert outcome.budget.reason == "test-timeout"


async def test_the_hook_is_called_once_for_each_cell(tmp_path):
    seen = []

    async def keep(outcome):
        seen.append(outcome)

    outcomes = await run_suite_with_salvage(_suite("a", "b", "c"), tmp_path, on_outcome=keep)

    assert len(seen) == 3
    assert len(outcomes) == 3
    assert {outcome.case.case_id for outcome in seen} == {"c1", "c2", "c3"}
    assert seen == outcomes


async def test_a_skipped_triple_is_not_run(tmp_path):
    outcomes = await run_suite_with_salvage(
        _suite("a", "b", "c"), tmp_path, skip=lambda _arm, case, _trial: case.case_id == "c2"
    )

    assert len(outcomes) == 2
    assert {outcome.case.case_id for outcome in outcomes} == {"c1", "c3"}


async def test_no_more_cells_run_at_once_than_asked(tmp_path):
    live: list[str] = []
    most = []

    async def watched(text):
        live.append(text)
        most.append(len(live))
        await asyncio.sleep(0.05)
        live.remove(text)
        yield _Answer(text=text)

    await run_suite_with_salvage(_suite(*"abcdef", body=watched), tmp_path, concurrency=2)

    assert max(most) == 2
