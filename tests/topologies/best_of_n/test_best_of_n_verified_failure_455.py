# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Characterization of best_of_n_verified's drafter/validator failure output (sprint 455).

Pins, at the body level, the exact event sequence each body yields when its model/check call raises,
and when it succeeds. Written against the old inline-catch bodies FIRST; the `on_failure`-wrapped
bodies must reproduce the same events. A failing call yields NO ModelUsage: the usage yield sits
after a successful `respond`.
"""

from __future__ import annotations

import asyncio
from typing import Any

from substrate.agents.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate.topologies.applications.best_of_n_verified import _drafter_body, _validator_body
from substrate.agents.patterns.best_of_n import Candidate, Verdict

_USAGE = ModelUsage(model="stub", prompt_tokens=3, completion_tokens=2, wall_ms=0, estimated=True)


class _Raises:
    async def respond(self, request: ModelRequest) -> ModelResponse:
        raise RuntimeError("model unreachable")


class _Says:
    def __init__(self, text: str) -> None:
        self._text = text

    async def respond(self, request: ModelRequest) -> ModelResponse:
        return ModelResponse(text=self._text, usage=_USAGE)


def _drain(body: Any, inp: dict[str, Any]) -> list[Any]:
    async def go() -> list[Any]:
        return [e async for e in body(inp)]

    return asyncio.run(go())


def test_failing_drafter_yields_only_the_failure_candidate() -> None:
    events = _drain(_drafter_body("t", _Raises()), {"round": 2, "slot": 1})
    assert events == [Candidate(round=2, slot=1, response="(draft failed: RuntimeError)")]
    assert not any(isinstance(e, ModelUsage) for e in events)


def test_succeeding_drafter_yields_usage_then_candidate() -> None:
    events = _drain(_drafter_body("t", _Says("hi")), {"round": 1, "slot": 0})
    assert events == [_USAGE, Candidate(round=1, slot=0, response="hi")]


def test_failing_check_yields_the_failure_verdict_from_the_check_source() -> None:
    def check(response: str) -> tuple[bool, str]:
        raise ValueError("bad check")

    events = _drain(_validator_body("t", check), {"round": 3, "slot": 2, "response": "x"})
    assert events == [
        Verdict(
            round=3,
            slot=2,
            passed=False,
            returncode=1,
            summary="(verify failed: ValueError)",
            source="check",
        )
    ]


def test_failing_judge_yields_the_failure_verdict_from_the_model_source_and_no_usage() -> None:
    events = _drain(_validator_body("t", _Raises()), {"round": 1, "slot": 0, "response": "x"})
    assert events == [
        Verdict(
            round=1,
            slot=0,
            passed=False,
            returncode=1,
            summary="(verify failed: RuntimeError)",
            source="model",
        )
    ]
    assert not any(isinstance(e, ModelUsage) for e in events)


def test_succeeding_judge_yields_usage_then_verdict() -> None:
    events = _drain(
        _validator_body("t", _Says("PASS fine")), {"round": 1, "slot": 0, "response": "x"}
    )
    assert events == [
        _USAGE,
        Verdict(round=1, slot=0, passed=True, returncode=0, summary="PASS fine", source="model"),
    ]


def test_succeeding_check_yields_one_verdict() -> None:
    events = _drain(
        _validator_body("t", lambda r: (False, "nope")), {"round": 1, "slot": 0, "response": "x"}
    )
    assert events == [
        Verdict(round=1, slot=0, passed=False, returncode=1, summary="nope", source="check")
    ]
