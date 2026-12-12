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

from substrate.agents.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate.agents.patterns.best_of_n import Candidate
from substrate.agents.patterns.coding_flow import _drafter_body
from substrate.agents.patterns.coding_flow.task import kvstore_task
from tests.support.model_call_stubs import USAGE, Raises, Says, drain


def test_failing_drafter_yields_only_the_describe_error_candidate() -> None:
    events = drain(_drafter_body(kvstore_task(), [Raises()]), {"round": 2, "slot": 0})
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

    events = drain(_drafter_body(kvstore_task(), [_Chained()]), {"round": 1, "slot": 0})
    assert events == [
        Candidate(
            round=1,
            slot=0,
            response="[model call failed: RuntimeError: wrapped; caused by OSError: disk]",
        )
    ]


def test_failing_drafter_slot_picks_its_responder() -> None:
    events = drain(_drafter_body(kvstore_task(), [Says("fine"), Raises()]), {"round": 1, "slot": 3})
    assert [type(e) for e in events] == [Candidate]
    assert events[0].response.startswith("[model call failed: RuntimeError")


def test_succeeding_drafter_yields_usage_then_candidate() -> None:
    events = drain(_drafter_body(kvstore_task(), [Says("files")]), {"round": 1, "slot": 0})
    assert events == [USAGE, Candidate(round=1, slot=0, response="files")]
