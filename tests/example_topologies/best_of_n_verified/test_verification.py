# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what a check and a model say of a candidate, and what is recorded when either fails."""

import pytest

from example_topologies.best_of_n_verified import read_verdict, verify_by_check, verify_by_model
from example_topologies.prompts import prompt_environment
from substrate.topologies.best_of_n import Verdict
from tests.support.model_call_stubs import USAGE, Raises, Says, drain

CANDIDATE = {"round": 3, "slot": 2, "response": "x"}


def _verdict(*, passed, summary, source):
    return Verdict(
        round=3,
        slot=2,
        passed=passed,
        returncode=0 if passed else 1,
        summary=summary,
        source=source,
    )


def _model_body(verifier):
    return verify_by_model(verifier, prompt_environment("example_topologies.best_of_n_verified"))(
        "t"
    )


@pytest.mark.parametrize(
    ("reply", "passed"),
    [
        ("Sure, my verdict: PASS. It is correct.", True),
        ("FAIL — the answer is wrong", False),
        ("PASS on correctness, though it could FAIL on style", True),
        ("This would FAIL; only later could it PASS", False),
        ("I am not sure about this one", False),
    ],
)
def test_the_first_verdict_word_decides_and_none_fails(reply, passed):
    assert read_verdict(reply)[0] is passed


def test_a_reply_without_a_verdict_word_says_so():
    assert "unparseable" in read_verdict("I am not sure about this one")[1]


def test_a_check_gives_one_verdict_with_its_reason():
    body = verify_by_check(lambda response: (response == "y", "nope"))("t")

    assert drain(body, CANDIDATE) == [_verdict(passed=False, summary="nope", source="check")]


def test_a_check_that_raises_fails_the_candidate():
    def check(response):
        raise ValueError("bad check")

    failed = _verdict(passed=False, summary="(verify failed: ValueError)", source="check")
    assert drain(verify_by_check(check)("t"), CANDIDATE) == [failed]


def test_a_model_gives_its_usage_and_then_a_verdict():
    passed = _verdict(passed=True, summary="PASS fine", source="model")

    assert drain(_model_body(Says("PASS fine")), CANDIDATE) == [USAGE, passed]


def test_a_model_that_raises_fails_the_candidate_without_a_usage():
    failed = _verdict(passed=False, summary="(verify failed: RuntimeError)", source="model")

    assert drain(_model_body(Raises()), CANDIDATE) == [failed]
