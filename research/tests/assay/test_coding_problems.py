# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Bank verification — every firewalled problem is solvable AND the firewall is fair.

For each problem, a reference solution is run through BOTH the dev gate and the held-out gate (full
ruff + mypy --strict + pytest). If a reference fails either, the problem is malformed (or the dev
and held-out tests disagree) and this test catches it before any model run. One overfit case
proves the firewall has teeth (passes dev, fails held-out). Runs real subprocesses; no models.
"""

import tomllib
from pathlib import Path

import pytest

from research.assay.coding import coding_oracle
from research.assay.coding_problems import coding_problem_bank
from substrate.agents.patterns.coding_flow.gate import parse_artifacts, run_gate

# A correct solution per problem, as a drafter would emit it
# (`# path: <module>.py` + a fenced block).
_REFERENCES: dict[str, str] = tomllib.loads(
    (Path(__file__).parent / "coding_references.toml").read_text(encoding="utf-8")
)


def test_bank_is_nontrivial_and_each_problem_has_a_reference() -> None:
    bank = coding_problem_bank()
    assert len(bank) >= 10
    ids = [p.problem_id for p in bank]
    assert len(set(ids)) == len(ids)  # unique
    assert set(ids) == set(_REFERENCES)  # every problem has a reference


@pytest.mark.parametrize("problem", coding_problem_bank(), ids=lambda p: p.problem_id)
def test_reference_passes_both_gates(problem) -> None:
    # the reference must pass the DEV gate (solvable) AND the HELD-OUT gate (the held-out tests
    # agree with the dev tests on a correct solution — the firewall is fair, not impossible).
    ref = _REFERENCES[problem.problem_id]
    arts = parse_artifacts(ref)
    dev = run_gate({**arts, **problem.dev_fixtures}, problem.dev_gate)
    assert dev.passed, f"{problem.problem_id} reference failed DEV gate:\n{dev.summary}"
    grade = run_gate({**arts, **problem.grading_tests}, problem.grading_command)
    assert grade.passed, f"{problem.problem_id} reference failed HELD-OUT gate:\n{grade.summary}"


def test_firewall_has_teeth_on_a_real_problem() -> None:
    # an overfit fizzbuzz that special-cases only the dev inputs (n in {3, 5}) passes dev but fails
    # the held-out gate via the oracle — the firewall catches teaching-to-the-test.
    problem = next(p for p in coding_problem_bank() if p.problem_id == "fizzbuzz")
    overfit = (
        "# path: fb.py\n```python\n"
        "def fizzbuzz(n: int) -> list[str]:\n"
        "    if n == 3:\n"
        "        return ['1', '2', 'Fizz']\n"
        "    return ['1', '2', 'Fizz', '4', 'Buzz']\n```\n"
    )
    record = [
        {"kind": "Candidate", "payload": {"round": 1, "slot": 0, "response": overfit}},
        {"kind": "Solved", "payload": {"round": 1, "slot": 0}},
    ]
    # it passes the dev gate...
    dev = run_gate({**parse_artifacts(overfit), **problem.dev_fixtures}, problem.dev_gate)
    assert dev.passed
    # ...but the oracle (held-out) catches it.
    assert coding_oracle().grade(record, problem).passed is False
