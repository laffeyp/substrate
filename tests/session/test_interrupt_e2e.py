# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""End-to-end test — Phase 8 item 7 through the full session topology.

`tests/test_inject_event.py` verifies the kernel primitive.
`tests/test_prompt_fragment_interrupt.py` verifies the fragment producer
in a minimal isolated topology. This test wires the full session
topology and injects an `InterruptRequested` envelope while a tool is running.

The test verifies:
 - InterruptRequested lands on the record with producer=null.
 - The interrupt_fragment_producer fires and emits one
   PromptFragment(source="interrupt", precedence=95).
 - The model step after the ToolResult builds and records its own prompt (K261), and that
   PromptComposed carries the interrupt fragment.
 - The FragmentCohort clears the turn slice on that PromptComposed —
   subsequent turns do not carry a stale interrupt directive.
"""

from __future__ import annotations

import asyncio
import time
from pathlib import Path
from typing import Any


from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.session import InterruptRequested, UserMessage, session_topology
from substrate.agents.tools.tool import Tool, ToolContext
from substrate.testing import normalize
from substrate.testing import pin_frames
from tests.support.session_build import session_config

_FIXTURE_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "characterization"


def _slow_add_tool() -> dict[str, Tool]:
    """CALCULATOR's add wrapped in a 150ms sleep so the injection window
    is wide enough to be timing-tolerant. Runs on a worker thread (Sprint
    076 `asyncio.to_thread`) so the event loop stays free to drain the
    inbox during the sleep."""

    def _add(a: list[Any], ctx: ToolContext | None = None) -> int:
        time.sleep(0.15)
        return int(a[0]) + int(a[1])

    return {
        "add": Tool(
            "add",
            "add(a, b) -> a+b (slow — for interrupt-timing tests)",
            True,
            _add,
        )
    }


async def _run_and_inject(tmp_path):
    """Runs the session topology in a task; a sibling task polls for the
    tool's ProducerStarted event on the runtime's live state and injects
    an InterruptRequested exactly then. Returns the run root."""

    root = tmp_path / "rec"
    runtime = Runtime(root)
    topology = session_topology(
        config=session_config(
            driver=DeterministicResponder(seed=0, menu=["TOOL: add args=[2,3]"]),
            tools=_slow_add_tool(),
            session_id="s_interrupt_e2e",
            workspace_path=str(tmp_path),
            script=[("add", [2, 3])],
            first_turn_user_message=UserMessage(
                text="please add 2 and 3",
                turn_index=0,
                assembled_prompt="please add 2 and 3",
                slash_source=None,
            ),
            max_turns=1,
            turn_max_steps=1,
        )
    )

    async def _watch_and_inject():
        # Wait until the run is live.
        while not runtime.is_running():
            await asyncio.sleep(0.005)
        # Wait until a tool ProducerStarted appears in kind_by_instance —
        # the tool is running on a worker thread, the event loop is free,
        # and the injection window is exactly here.
        deadline = time.monotonic() + 5.0
        while time.monotonic() < deadline:
            if any(kind == "tool" for kind in runtime.live_instances().values()):
                break
            await asyncio.sleep(0.01)
        runtime.inject_event(
            InterruptRequested(
                session_id="s_interrupt_e2e",
                tier="soft",
                source="test:e2e-injection",
            )
        )

    await asyncio.gather(runtime.run(topology), _watch_and_inject())
    return root


def _envs(root):
    return list(read_record(root))


def test_interrupt_lands_on_record_producer_null(tmp_path):
    root = asyncio.run(_run_and_inject(tmp_path))
    marks = [e for e in _envs(root) if e.get("kind") == "InterruptRequested"]
    assert len(marks) == 1, f"expected 1 InterruptRequested, got {len(marks)}"
    assert marks[0].get("producer") is None
    assert marks[0]["payload"]["tier"] == "soft"
    assert marks[0]["payload"]["source"] == "test:e2e-injection"


def test_interrupt_fragment_lands_with_directive(tmp_path):
    root = asyncio.run(_run_and_inject(tmp_path))
    fragments = [
        e
        for e in _envs(root)
        if e.get("kind") == "PromptFragment" and e["payload"].get("source") == "interrupt"
    ]
    assert len(fragments) == 1, f"expected 1 interrupt fragment, got {len(fragments)}"
    payload = fragments[0]["payload"]
    assert payload["precedence"] == 95
    assert "interrupt" in payload["text"].lower()
    assert payload["provenance"]["tier"] == "soft"


def test_composer_refires_on_tool_result_with_interrupt_pending(tmp_path):
    root = asyncio.run(_run_and_inject(tmp_path))
    envs = _envs(root)

    # Baseline PromptComposed count: turn 1 always produces one. If the
    # composer refired on ToolResult (because the interrupt was pending),
    # there is a SECOND PromptComposed after the ToolResult.
    composed_events = [e for e in envs if e.get("kind") == "PromptComposed"]
    tool_results = [e for e in envs if e.get("kind") == "ToolResult"]
    assert len(tool_results) >= 1, "test scaffolding: expected the slow_add tool to complete"
    assert len(composed_events) >= 2, (
        f"expected the composer to refire after ToolResult (>=2 PromptComposed), "
        f"got {len(composed_events)}"
    )

    # The second PromptComposed lands AFTER the ToolResult by seq.
    tr_seq = tool_results[0]["seq"]
    post_tr_composed = [e for e in composed_events if e["seq"] > tr_seq]
    assert post_tr_composed, "no PromptComposed landed after the ToolResult"

    # That refired PromptComposed's fragment_seqs traces back to the
    # interrupt PromptFragment; the composed text carries the interrupt
    # directive. PromptComposed stores fragment_seqs (traceability) and
    # text (the assembled prompt) — the fragment payloads themselves are
    # not on the emitted event, only their seqs (see composer.py:53).
    refire = post_tr_composed[0]
    fragment_seqs = list(refire["payload"].get("fragment_seqs") or [])
    interrupt_fragment = next(
        e
        for e in envs
        if e.get("kind") == "PromptFragment" and e["payload"].get("source") == "interrupt"
    )
    assert interrupt_fragment["seq"] in fragment_seqs, (
        f"refired PromptComposed.fragment_seqs did not include the interrupt "
        f"fragment (seq={interrupt_fragment['seq']}); got {fragment_seqs}"
    )
    assert "interrupt" in refire["payload"]["text"].lower(), (
        f"refired PromptComposed.text does not name the interrupt directive; "
        f"text={refire['payload']['text']!r}"
    )


def test_the_model_step_after_the_interrupt_records_its_own_prompt(tmp_path):
    """K261: the model producer builds each step's prompt from the fragment cohort and records
    it. The first PromptComposed after the ToolResult that follows the interrupt is the model's
    own, and nothing else starts between that ToolResult and it."""
    root = asyncio.run(_run_and_inject(tmp_path))
    envs = _envs(root)
    tool_results = [e for e in envs if e.get("kind") == "ToolResult"]
    assert tool_results, "test scaffolding: expected at least one ToolResult"
    tr_seq = tool_results[0]["seq"]
    composed_after_tr = [e for e in envs if e.get("kind") == "PromptComposed" and e["seq"] > tr_seq]
    assert composed_after_tr, "no fresh PromptComposed after the first ToolResult"
    composed = composed_after_tr[0]
    assert (composed.get("producer") or {}).get("kind") == "model", composed.get("producer")
    started = [
        (e["payload"].get("producer") or {}).get("kind")
        for e in envs
        if tr_seq < e["seq"] < composed["seq"] and e.get("kind") == "substrate.ProducerStarted"
    ]
    assert started == ["model"], f"producers started between ToolResult and the prompt: {started}"


def test_interrupt_frame_stream_is_pinned(tmp_path):
    """Frame-level pin (sprint 361): the inject-interrupt-while-a-tool-runs path's frames match
    the committed fixture via 359's comparator. The tests above assert the interrupt lands and
    the composer refires but not the frame content; this pins every frame's kind and payload.

    The pin is order-INVARIANT. An externally injected event lands at a non-deterministic bus
    position by design (`inject_event` is fire-and-forget; the main loop admits it on its next
    iteration), so the InterruptRequested frame's seq jitters by a frame or two between runs —
    verified: this path pins cleanly in isolation but the injection moves by one position when
    the module's other injection tests warm the process first. Pinning the sequence positionally
    would flake. The injection's ORDERING relationships are already pinned by the tests above
    (the refired PromptComposed carries the interrupt fragment's seq; the cohort clears it); this
    pin covers the frame multiset. The only per-run noise normalized away is the workspace path.
    """
    root = asyncio.run(_run_and_inject(tmp_path))
    fresh = normalize(list(read_record(root)), workspace_paths=(str(tmp_path),))
    diffs = pin_frames(fresh, _FIXTURE_DIR / "interrupt_e2e.frames.json", order_invariant=True)
    assert diffs == [], f"interrupt frame stream diverged from the committed fixture: {diffs[:5]}"


def test_fragment_cohort_clears_the_interrupt_on_the_composed_prompt(tmp_path):
    """The FragmentCohort clears turn-scoped entries on every PromptComposed
    emission (views.py::FragmentCohort.update line 100). The interrupt
    fragment is turn-scoped (vocabulary.py TURN_SCOPED_SOURCES), so once
    the composer folds it into a fresh PromptComposed, subsequent
    PromptComposed events must NOT carry the interrupt again."""

    root = asyncio.run(_run_and_inject(tmp_path))
    envs = _envs(root)
    composed_events = [e for e in envs if e.get("kind") == "PromptComposed"]

    # Read the interrupt fragment's seq; every PromptComposed after the
    # first one that referenced it must have it absent from fragment_seqs.
    interrupt_frags = [
        e
        for e in envs
        if e.get("kind") == "PromptFragment" and e["payload"].get("source") == "interrupt"
    ]
    if not interrupt_frags:
        return  # nothing to assert on
    interrupt_seq = interrupt_frags[0]["seq"]
    saw = False
    for e in composed_events:
        seqs = list(e["payload"].get("fragment_seqs") or [])
        if interrupt_seq in seqs:
            assert not saw, (
                "the interrupt fragment's seq appeared in a second "
                "PromptComposed — FragmentCohort's turn-slice clear did "
                "not deassert the flag"
            )
            saw = True
