# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The assay control plane + control-ran guard + paired Report — Sprints 3 & 4.

End-to-end and deterministic, no network: two Arms (a baseline that always answers "20" and a full
Arm that answers each Case's ground truth) run over two Cases through `run_suite`, and
`build_report` produces the paired comparison. The arms emit a ModelUsage (via the metered seam,
with a deterministic stand-in) so the per-dimension usage aggregation is exercised too. The
conformance guard's three states and the delta-gating (no control -> no delta number) are tested
directly.
"""

import pytest
from msgspec import Struct

from substrate.termination.recipes import all_completed
from research.assay import (
    BASELINE,
    FAIL,
    FULL,
    NO_CONTROL,
    PASS,
    Arm,
    Case,
    LogProjectionOracle,
    Suite,
    build_report,
    check_control_ran,
    exact_mcnemar_p,
    run_suite,
)
from substrate.models.model_call import ModelRequest
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.model_call import ModelUsage


class _Final(Struct, frozen=True):
    text: str


def _answer_topology(answer: str):
    responder = DeterministicResponder(seed=0)

    async def answerer(_inp):
        _resp = await responder.respond(ModelRequest(prompt="decide"))
        _text, usage = _resp.text, _resp.usage
        yield usage
        yield _Final(text=answer)

    producer = Producer(answerer, (ModelUsage, _Final), deterministic=True)
    return Topology(
        producers=(producer,),
        initial=(Initial(producer, input=None),),
        termination=all_completed(),
    )


def _final_text(envelopes):
    finals = [e for e in envelopes if e["kind"] == "_Final"]
    return finals[-1]["payload"]["text"] if finals else None


def _suite() -> Suite:
    return Suite(
        name="demo",
        version="0.1",
        cases=(Case("a", {}, "20"), Case("b", {}, "30")),
        arms=(
            Arm(name="baseline", role=BASELINE, build=lambda case: _answer_topology("20")),
            Arm(
                name="full", role=FULL, build=lambda case: _answer_topology(str(case.ground_truth))
            ),
        ),
        oracle=LogProjectionOracle(extract=_final_text, metric="exact_match"),
        control_arm="baseline",
        primary_metric="exact_match",
        null_rule="report NULL if the primary-endpoint 95% CI crosses zero at the trial budget",
    )


async def test_run_suite_and_paired_report(tmp_path):
    suite = _suite()
    results = await run_suite(suite, tmp_path, trials=1)
    assert len(results) == 4
    report = build_report(suite, results)

    assert report.control_check.state == PASS
    by_name = {a.arm: a for a in report.arms}

    base = by_name["baseline"]
    assert base.pass_rate == 0.5
    assert base.delta_vs_control is None

    full = by_name["full"]
    assert full.pass_rate == 1.0
    assert full.delta_vs_control == 0.5
    assert full.discordant_control_only == 0
    assert full.discordant_arm_only == 1
    assert full.p_value == 1.0

    assert full.model_calls == 2
    assert full.completion_tokens == 2
    assert full.estimated_usage is True


async def test_delta_is_gated_when_control_did_not_run(tmp_path):
    suite = _suite()
    results = await run_suite(suite, tmp_path, trials=1)
    without_control = [r for r in results if r.arm != "baseline"]
    report = build_report(suite, without_control)
    assert report.control_check.state == NO_CONTROL
    for arm in report.arms:
        assert arm.delta_vs_control is None
        assert arm.p_value is None


async def test_control_ran_check_three_states(tmp_path):
    suite = _suite()
    results = await run_suite(suite, tmp_path, trials=1)

    assert check_control_ran(results, suite).state == PASS

    partial = [r for r in results if not (r.arm == "baseline" and r.case_id == "b")]
    fail = check_control_ran(partial, suite)
    assert fail.state == FAIL and "missing" in fail.detail

    none_control = [r for r in results if r.arm != "baseline"]
    assert check_control_ran(none_control, suite).state == NO_CONTROL


def test_exact_mcnemar_p():
    assert exact_mcnemar_p(0, 0) == 1.0
    assert exact_mcnemar_p(5, 5) == 1.0
    assert exact_mcnemar_p(8, 0) == pytest.approx(2 / 256)
    assert exact_mcnemar_p(8, 0) < 0.01


def test_suite_validation():
    case = Case("a", {}, "x")
    arm = Arm(name="only", role=BASELINE, build=lambda c: _answer_topology("x"))
    with pytest.raises(ValueError):
        Suite(
            "s", "0.1", (case,), (arm,), LogProjectionOracle(extract=_final_text), "nope", "m", "n"
        )
    with pytest.raises(ValueError):
        Suite("s", "0.1", (), (arm,), LogProjectionOracle(extract=_final_text), "only", "m", "n")
    with pytest.raises(ValueError):
        Arm(name="x", role="not-a-role", build=lambda c: _answer_topology("x"))
    with pytest.raises(ValueError):
        Arm(name="a__b", role=BASELINE, build=lambda c: _answer_topology("x"))
    with pytest.raises(ValueError):
        Suite(
            "s",
            "0.1",
            (Case("a/b", {}, "x"),),
            (arm,),
            LogProjectionOracle(extract=_final_text),
            "only",
            "m",
            "n",
        )
