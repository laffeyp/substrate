# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Characterization of the research_sweep reader/critic/synthesizer and the coding_flow drafter
failure output (sprint 456).

Pins, at the body level, the exact event sequence each body yields when its model call raises, and
when it succeeds. Written against the old inline-catch bodies FIRST; the `on_failure`-wrapped bodies
must reproduce the same events. A failing call yields NO ModelUsage: the usage yield sits after a
successful `respond`. research_sweep names the failure by `type(exc).__name__`; coding_flow by
`describe_error(exc)` (type, message, cause chain).
"""

from __future__ import annotations

import asyncio
from typing import Any

from substrate.agents.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate.topologies.applications.research_sweep import (
    Finding,
    Gaps,
    Synthesis,
    _critic_factory,
    _reader_factory,
    _synthesizer_factory,
)
from substrate.agents.patterns.best_of_n import Candidate
from substrate.agents.patterns.coding_flow import _drafter_body
from substrate.agents.patterns.coding_flow.task import kvstore_task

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


_READ = {"index": 4, "source": "a.md", "content": "text"}
_FINDINGS = {"findings": [{"index": 0, "source": "a.md", "note": "n"}], "gaps": "g"}


def test_failing_reader_yields_only_the_failure_finding() -> None:
    events = _drain(_reader_factory("q", _Raises()), _READ)
    assert events == [Finding(index=4, source="a.md", note="(read failed: RuntimeError)")]
    assert not any(isinstance(e, ModelUsage) for e in events)


def test_succeeding_reader_yields_usage_then_finding() -> None:
    events = _drain(_reader_factory("q", _Says("  ok ")), _READ)
    assert events == [_USAGE, Finding(index=4, source="a.md", note="ok")]


def test_failing_critic_yields_only_the_failure_gaps() -> None:
    events = _drain(_critic_factory("q", _Raises()), _FINDINGS)
    assert events == [Gaps(note="(critic failed: RuntimeError)")]
    assert not any(isinstance(e, ModelUsage) for e in events)


def test_succeeding_critic_yields_usage_then_gaps() -> None:
    assert _drain(_critic_factory("q", _Says("missing x")), _FINDINGS) == [
        _USAGE,
        Gaps(note="missing x"),
    ]


def test_failing_synthesizer_yields_only_the_failure_synthesis() -> None:
    events = _drain(_synthesizer_factory("q", _Raises()), _FINDINGS)
    assert events == [Synthesis(text="(synthesis failed: RuntimeError)")]
    assert not any(isinstance(e, ModelUsage) for e in events)


def test_succeeding_synthesizer_yields_usage_then_synthesis() -> None:
    assert _drain(_synthesizer_factory("q", _Says("answer")), _FINDINGS) == [
        _USAGE,
        Synthesis(text="answer"),
    ]


def test_failing_drafter_yields_only_the_describe_error_candidate() -> None:
    events = _drain(_drafter_body(kvstore_task(), [_Raises()]), {"round": 2, "slot": 0})
    assert events == [
        Candidate(round=2, slot=0, response="[model call failed: RuntimeError: model unreachable]")
    ]
    assert not any(isinstance(e, ModelUsage) for e in events)


def test_failing_drafter_names_the_cause_chain() -> None:
    class _Chained:
        async def respond(self, request: ModelRequest) -> ModelResponse:
            try:
                raise OSError("disk")
            except OSError as inner:
                raise RuntimeError("wrapped") from inner

    events = _drain(_drafter_body(kvstore_task(), [_Chained()]), {"round": 1, "slot": 0})
    assert events == [
        Candidate(
            round=1,
            slot=0,
            response="[model call failed: RuntimeError: wrapped; caused by OSError: disk]",
        )
    ]


def test_failing_drafter_slot_picks_its_responder() -> None:
    events = _drain(
        _drafter_body(kvstore_task(), [_Says("fine"), _Raises()]), {"round": 1, "slot": 3}
    )
    assert [type(e) for e in events] == [Candidate]
    assert events[0].response.startswith("[model call failed: RuntimeError")


def test_succeeding_drafter_yields_usage_then_candidate() -> None:
    events = _drain(_drafter_body(kvstore_task(), [_Says("files")]), {"round": 1, "slot": 0})
    assert events == [_USAGE, Candidate(round=1, slot=0, response="files")]
