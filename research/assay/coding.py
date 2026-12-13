# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The firewalled coding benchmark — the legible first measurement (review cracks 1, 2, 6).

A topology winning on a coding benchmark is the thing people already understand; this builds it to a
standard that survives scrutiny. Two corrections from the methodology review are structural here:

  - CRACK 1 — the FIREWALL. coding_flow's correction loop is fed the gate's failures, so if the gate
    the agent iterates on shares tests with the oracle that grades it, the loop is taught to the
    test and a "win" is leakage. So a CodingProblem carries TWO disjoint test sets: the DEV tests
    (the agent's gate — what it sees and iterates against) and the HELD-OUT grading tests (what the
    `coding_oracle` scores on, never shown to the agent). The candidate cannot overwrite the
    held-out tests either (fixtures win on key collision, both in the gate and here).
  - CRACK 2 — ATTRIBUTE the win to the MECHANISM, not "more attempts." The arm matrix is an ablation
    ladder: a single weak model, the weak ENSEMBLE without correction, and the full ensemble + the
    correction loop — each a delta against the control, so a gain is pinned to the specific
    structure.
  - CRACK 6 — the control is the STRONG single model (the bar to erode). The headline question is
    the TOST equivalence verdict on `full`: does orchestration around weak/free models reach the
    strong model? "equivalent" = the erosion the whole project is aiming at, measured rather than
    asserted.

The oracle is an external-grader (it runs the held-out tests in a sandbox), so it is
run-and-observe, NOT replayable, and a deterministic grader is not a valid one — partial/leaky tests
still mis-score (SWE-Bench+; crack 5). `coding_oracle` reports the held-out verdict per Case;
grader-validity (residual oracle error) is a follow-up axis, not claimed away as "ground truth".
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from typing import Any

from msgspec import Struct

from substrate.cli.interpreter import own_interpreter_env
from substrate.agents.patterns.coding_flow import coding_flow_topology, walkthrough_responders
from substrate.agents.patterns.coding_flow.gate import (
    parse_artifacts,
    run_gate,
    sanitize_candidate_artifacts,
)
from substrate.agents.patterns.coding_flow.task import CodingTask
from research.assay.oracle import ExternalGraderOracle
from research.assay.suite import ABLATION, BASELINE, FULL, Arm, Case, Suite


class CodingProblem(Struct, frozen=True):
    problem_id: str
    spec: str
    dev_gate: str
    dev_fixtures: dict[str, str]
    grading_command: str
    grading_tests: dict[str, str]


def _selected_candidate_response(record: Sequence[Mapping[str, Any]]) -> str | None:
    solved = [e for e in record if e["kind"] == "Solved"]
    if not solved:
        return None
    rnd = int(solved[0]["payload"]["round"])
    slot = int(solved[0]["payload"]["slot"])
    for e in record:
        if (
            e["kind"] == "Candidate"
            and int(e["payload"]["round"]) == rnd
            and int(e["payload"]["slot"]) == slot
        ):
            return str(e["payload"]["response"])
    return None


def coding_oracle(*, timeout: float = 120.0) -> ExternalGraderOracle:

    def grader(record: list[Mapping[str, Any]], ground_truth: Any) -> tuple[bool, str]:
        problem: CodingProblem = ground_truth
        response = _selected_candidate_response(record)
        if response is None:
            return (False, "no candidate passed the dev gate (Exhausted) — no solution to grade")
        artifacts = {
            **sanitize_candidate_artifacts(parse_artifacts(response)),
            **problem.grading_tests,
        }
        result = run_gate(
            artifacts, problem.grading_command, timeout=timeout, environment=own_interpreter_env()
        )
        expected = sum(t.count("def test_") for t in problem.grading_tests.values())
        resolved = result.passed and _held_out_actually_passed(result.summary, expected)
        return (
            resolved,
            f"held-out grade: {'resolved' if resolved else 'not resolved'} (rc={result.returncode}; "
            f"need >= {expected} held-out tests reported passed)",
        )

    return ExternalGraderOracle(grader=grader, metric="resolved")


_PASSED_RE = re.compile(r"(\d+)\s+passed")


def _held_out_actually_passed(summary: str, expected: int) -> bool:
    low = summary.lower()
    if expected <= 0 or " failed" in low or " error" in low:
        return False
    m = _PASSED_RE.search(summary)
    return m is not None and int(m.group(1)) >= expected


def _task(problem: CodingProblem) -> CodingTask:
    return CodingTask(
        name=problem.problem_id,
        spec=problem.spec,
        gate=problem.dev_gate,
        fixtures=problem.dev_fixtures,
        ci_good="",
        ci_bad="",
    )


def coding_suite(
    problems: Sequence[CodingProblem],
    *,
    strong_model: str,
    weak_models: Sequence[str],
    equivalence_margin: float = 0.1,
    pass_k: int = 1,
    max_rounds: int = 2,
) -> Suite:
    if not weak_models:
        raise ValueError("coding_suite needs at least one weak model")
    weak = list(weak_models)
    n = len(weak)

    def build(models: list[str], k: int, rounds: int) -> Any:
        def b(case: Case) -> Any:
            return coding_flow_topology(
                _task(case.ground_truth),
                responders=walkthrough_responders(models),
                n=k,
                max_rounds=rounds,
                environment=own_interpreter_env(),
            )

        return b

    cases = tuple(Case(case_id=p.problem_id, payload={}, ground_truth=p) for p in problems)
    arms = (
        Arm("strong_ref", build([strong_model], 1, 1), role=BASELINE),
        Arm("weak_single", build([weak[0]], 1, 1), role=ABLATION),
        Arm("ensemble_no_correction", build(weak, n, 1), role=ABLATION),
        Arm("full", build(weak, n, max_rounds), role=FULL),
    )
    return Suite(
        name="coding-firewalled",
        version="0.1",
        cases=cases,
        arms=arms,
        oracle=coding_oracle(),
        control_arm="strong_ref",
        primary_metric="resolved-held-out",
        null_rule=(
            "the headline is the TOST verdict on `full` vs the strong control: `equivalent` (CI inside "
            "±margin) means free orchestration reached the strong model; `inferior` means a real gap "
            "remains; non-significance alone is never read as either."
        ),
        equivalence_margin=equivalence_margin,
        pass_k=pass_k,
    )
