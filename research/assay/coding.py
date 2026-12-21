# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The firewalled coding Suite: dev tests for the loop, held-out tests for the oracle."""

from __future__ import annotations

import re
from collections.abc import Iterator, Sequence

from msgspec import Struct, convert

from example_topologies.best_of_n import Candidate, Solved
from example_topologies.coding_flow import (
    CodingFlow,
    CodingTask,
    parse_artifacts,
    run_gate,
    sanitize_candidate_artifacts,
    walkthrough_responders,
)
from research.assay.oracle import Envelope, ExternalGraderOracle
from research.assay.suite import ABLATION, BASELINE, FULL, Arm, Case, Suite
from substrate import Topology
from substrate_command_line.interpreter import own_interpreter_env

_PASSED_RE = re.compile(r"(\d+)\s+passed")


class CodingProblem(Struct, frozen=True):
    problem_id: str
    spec: str
    dev_gate: str
    dev_fixtures: dict[str, str]
    grading_command: str
    grading_tests: dict[str, str]


def coding_oracle(*, timeout: float = 120.0) -> ExternalGraderOracle:
    def grader(record: list[Envelope], ground_truth: object) -> tuple[bool, str]:
        if not isinstance(ground_truth, CodingProblem):
            raise TypeError(
                f"the coding oracle grades a CodingProblem, got {type(ground_truth).__name__}"
            )
        response = _chosen_response(record)
        if response is None:
            return (False, "no candidate passed the dev gate (Exhausted) — no solution to grade")
        return _grade_held_out(ground_truth, response, timeout=timeout)

    return ExternalGraderOracle(grader=grader, metric="resolved")


def _chosen_response(record: Sequence[Envelope]) -> str | None:
    chosen = next(_events(record, Solved), None)
    if chosen is None:
        return None
    for candidate in _events(record, Candidate):
        if (candidate.round, candidate.slot) == (chosen.round, chosen.slot):
            return candidate.response
    return None


def _events[E: Struct](record: Sequence[Envelope], event_type: type[E]) -> Iterator[E]:
    for envelope in record:
        if envelope["kind"] == event_type.__name__:
            yield convert(envelope["payload"], event_type)


def _grade_held_out(problem: CodingProblem, response: str, *, timeout: float) -> tuple[bool, str]:
    drafted = sanitize_candidate_artifacts(parse_artifacts(response))
    result = run_gate(
        {**drafted, **problem.grading_tests},
        problem.grading_command,
        timeout=timeout,
        environment=own_interpreter_env(),
    )
    expected = sum(test.count("def test_") for test in problem.grading_tests.values())
    is_resolved = result.passed and _did_held_out_pass(result.summary, expected)
    return (
        is_resolved,
        f"held-out grade: {'resolved' if is_resolved else 'not resolved'} "
        f"(rc={result.returncode}; need >= {expected} held-out tests reported passed)",
    )


def _did_held_out_pass(summary: str, expected: int) -> bool:
    lowered = summary.lower()
    if expected <= 0 or " failed" in lowered or " error" in lowered:
        return False
    reported = _PASSED_RE.search(summary)
    return reported is not None and int(reported.group(1)) >= expected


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
    return Suite(
        name="coding-firewalled",
        version="0.1",
        cases=tuple(
            Case(case_id=problem.problem_id, payload={}, ground_truth=problem)
            for problem in problems
        ),
        arms=(
            _flow_arm("strong_ref", BASELINE, [strong_model], max_rounds=1),
            _flow_arm("weak_single", ABLATION, weak[:1], max_rounds=1),
            _flow_arm("ensemble_no_correction", ABLATION, weak, max_rounds=1),
            _flow_arm("full", FULL, weak, max_rounds=max_rounds),
        ),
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


def _flow_arm(name: str, role: str, models: list[str], *, max_rounds: int) -> Arm:
    def build(case: Case) -> Topology:
        return CodingFlow(
            _task(case.ground_truth),
            responders=walkthrough_responders(models),
            n=len(models),
            max_rounds=max_rounds,
            environment=own_interpreter_env(),
        )

    return Arm(name, build, role=role)


def _task(problem: CodingProblem) -> CodingTask:
    return CodingTask(
        name=problem.problem_id,
        spec=problem.spec,
        gate=problem.dev_gate,
        fixtures=problem.dev_fixtures,
        ci_good="",
        ci_bad="",
    )
