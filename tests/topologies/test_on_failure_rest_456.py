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

from substrate.agents.model_call import ModelUsage
from substrate.topologies.applications.research_sweep import (
    Finding,
    Gaps,
    Synthesis,
    _critic_factory,
    _reader_factory,
    _synthesizer_factory,
)
from tests.support.model_call_stubs import USAGE, Raises, Says, drain

_READ = {"index": 4, "source": "a.md", "content": "text"}
_FINDINGS = {"findings": [{"index": 0, "source": "a.md", "note": "n"}], "gaps": "g"}


def test_failing_reader_yields_only_the_failure_finding() -> None:
    events = drain(_reader_factory("q", Raises()), _READ)
    assert events == [Finding(index=4, source="a.md", note="(read failed: RuntimeError)")]
    assert not any(isinstance(e, ModelUsage) for e in events)


def test_succeeding_reader_yields_usage_then_finding() -> None:
    events = drain(_reader_factory("q", Says("  ok ")), _READ)
    assert events == [USAGE, Finding(index=4, source="a.md", note="ok")]


def test_failing_critic_yields_only_the_failure_gaps() -> None:
    events = drain(_critic_factory("q", Raises()), _FINDINGS)
    assert events == [Gaps(note="(critic failed: RuntimeError)")]
    assert not any(isinstance(e, ModelUsage) for e in events)


def test_succeeding_critic_yields_usage_then_gaps() -> None:
    assert drain(_critic_factory("q", Says("missing x")), _FINDINGS) == [
        USAGE,
        Gaps(note="missing x"),
    ]


def test_failing_synthesizer_yields_only_the_failure_synthesis() -> None:
    events = drain(_synthesizer_factory("q", Raises()), _FINDINGS)
    assert events == [Synthesis(text="(synthesis failed: RuntimeError)")]
    assert not any(isinstance(e, ModelUsage) for e in events)


def test_succeeding_synthesizer_yields_usage_then_synthesis() -> None:
    assert drain(_synthesizer_factory("q", Says("answer")), _FINDINGS) == [
        USAGE,
        Synthesis(text="answer"),
    ]
