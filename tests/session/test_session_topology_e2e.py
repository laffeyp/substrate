# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 210 — piece-A observation contract end-to-end (in-process discharge).

**Scope amendment folded 2026-08-26.** The sprint card names a `substrate chat
deterministic --script fixtures/three_turns.json --name test-piece-a` CLI
subprocess harness. That CLI lands in pieces B/C/D (sprints 214-221); it does
not exist yet. Rescoped: this sprint discharges the RECORD-LEVEL observation
contract in-process today. The stderr-substring checks and the terminal
screenshot check defer to sprint 221 (once `substrate chat` exists). The
application-kind sequence, the per-event payload predicates, the lifecycle
coverage, and BOTH termination shapes (production `pause_await_input(Returned)`
and CI-wrapper `threshold_count(SessionEnded, 1)`) all fire here.

The fixture `tests/fixtures/three_turns.json` lives on disk so sprint 221 can
pick it up unchanged. Two conversation turns plus `/exit` — three UserMessage
events total; the filename reflects the count, not the prose gloss.

Two discharge paths per the sprint 210 closure review 2026-08-26:

  1. **Production shape via `.resume()` between pauses.** The daemon-driven
     flow uses `session_topology`'s `pause_await_input(Returned)` termination.
     `test_piece_a_pauses_between_turns_and_finalises_on_exit` fires three
     `.resume()` calls against one persistent record, asserts two
     `TerminationMatched(decision="pause-await-input")` events (turns 0 and 1)
     plus one `finalise-run` on the `/exit` UserMessage's SessionEnded.

  2. **CI-mode via one `.run()` in the wrapper.** `ci_session_topology`
     overwrites the production termination with `threshold_count(SessionEnded, 1)`
     so a scripted session drives itself to finalise inside one `.run()`.
     Level-3(a) replay locks byte-identical determinism.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.replay import assert_replayable
from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.kernel.topology import Topology
from substrate.testing import assert_event, assert_no_event, assert_sequence
from substrate.session import UserMessage, session_topology
from tests.support.ci_session import calculator_ci_session
from examples.tool_loop.calculator import CALCULATOR
from tests.support.session_build import session_config

pytestmark = pytest.mark.filterwarnings(r"ignore:session_topology\(record_root=None\)")


_FIXTURES = Path(__file__).parent.parent / "fixtures"
_FIXTURE_FILE = _FIXTURES / "three_turns.json"


def _load_turns() -> tuple[str, ...]:
    entries = json.loads(_FIXTURE_FILE.read_text(encoding="utf-8"))
    return tuple(str(e["text"]) for e in entries)


def _read(record_root: Path) -> list[dict[str, Any]]:
    return list(read_record(record_root))


def _payload_kinds(envelopes: list[dict[str, Any]]) -> list[str]:
    return [e["kind"] for e in envelopes if not e["kind"].startswith("substrate.")]


def _count_by_kind(envelopes: list[dict[str, Any]], kind: str) -> int:
    return sum(1 for e in envelopes if e["kind"] == kind)


@pytest.mark.asyncio
async def test_piece_a_ci_wrapper_observation_contract(tmp_path: Path) -> None:
    turns = _load_turns()
    assert turns == ("say hi", "count to five", "/exit"), f"fixture drifted: {turns}"
    record_root = tmp_path / "test-piece-a"
    result = await Runtime(record_root).run(
        calculator_ci_session(turns=turns, session_id="test-piece-a")
    )
    assert result.status == "finalised"

    envelopes = _read(record_root)
    kinds = _payload_kinds(envelopes)

    assert _count_by_kind(envelopes, "UserMessage") == 3
    assert 2 <= _count_by_kind(envelopes, "ModelReply") <= 3
    assert _count_by_kind(envelopes, "FinalAnswer") == 0
    assert _count_by_kind(envelopes, "SessionEnded") == 1
    assert 2 <= _count_by_kind(envelopes, "Returned") <= 3
    assert set(kinds) == {
        "SessionStarted",
        "UserMessage",
        "ModelReply",
        "Returned",
        "SessionEnded",
        "PromptComposed",
        "PromptFragment",
    }
    assert _count_by_kind(envelopes, "SessionStarted") == 1
    assert 2 <= _count_by_kind(envelopes, "PromptComposed") <= 3

    ordered_head = [k for k in kinds if k not in {"Returned", "PromptComposed", "PromptFragment"}]
    assert ordered_head[:5] == [
        "SessionStarted",
        "UserMessage",
        "ModelReply",
        "UserMessage",
        "ModelReply",
    ]
    assert "SessionEnded" in ordered_head

    user_messages = [e for e in envelopes if e["kind"] == "UserMessage"]
    assert [e["payload"]["turn_index"] for e in user_messages] == [0, 1, 2]
    assert [e["payload"]["text"] for e in user_messages] == list(turns)

    model_replies = [e for e in envelopes if e["kind"] == "ModelReply"]
    turn_indices = [e["payload"]["turn_index"] for e in model_replies]
    assert turn_indices == [0, 1] or turn_indices == [0, 1, 2]

    assert all(e["payload"]["step"] == 0 for e in model_replies)
    assert all(e["payload"]["stop_reason"] == "end_turn" for e in model_replies)

    parks = [e for e in envelopes if e["kind"] == "Returned"]
    assert all(e["payload"]["reason"] == "replied" for e in parks)
    park_turn_indices = [e["payload"]["turn_index"] for e in parks]
    assert park_turn_indices == [0, 1] or park_turn_indices == [0, 1, 2]

    assert_event(record_root, "SessionEnded", reason="user_exit", total_turns=3)
    assert_no_event(record_root, "SessionWarning")


@pytest.mark.asyncio
async def test_piece_a_lifecycle_events_cover_each_producer(tmp_path: Path) -> None:
    record_root = tmp_path / "test-piece-a-lifecycle"
    await Runtime(record_root).run(
        calculator_ci_session(turns=_load_turns(), session_id="test-piece-a-lifecycle")
    )
    envelopes = _read(record_root)
    started_kinds = {
        e["payload"]["producer"]["kind"]
        for e in envelopes
        if e["kind"] == "substrate.ProducerStarted"
    }
    completed_kinds = {
        e["payload"]["producer"]["kind"]
        for e in envelopes
        if e["kind"] == "substrate.ProducerCompleted"
    }
    assert {"driver_stepper", "model", "return", "session_end"} <= started_kinds, (
        f"missing ProducerStarted for one of the session producers: got {started_kinds}"
    )
    assert {"driver_stepper", "model", "return"} <= completed_kinds, (
        f"missing ProducerCompleted for driver_stepper/model/return: got {completed_kinds}"
    )
    trigger_ids = {
        e["payload"].get("trigger_id") for e in envelopes if e["kind"] == "substrate.TriggerFired"
    }
    assert {
        "model-on-user-message",
        "return-on-reply",
        "end-on-exit",
        "driver-stepper-on-returned",
    } <= trigger_ids


@pytest.mark.asyncio
async def test_piece_a_ci_wrapper_termination_is_finalise_run(tmp_path: Path) -> None:
    record_root = tmp_path / "test-piece-a-termination"
    await Runtime(record_root).run(
        calculator_ci_session(turns=_load_turns(), session_id="test-piece-a-termination")
    )
    envelopes = _read(record_root)
    term_events = [e for e in envelopes if e["kind"] == "substrate.TerminationMatched"]
    assert len(term_events) == 1
    assert term_events[0]["payload"].get("decision") == "finalise-run"
    assert envelopes[-1]["kind"] == "substrate.RunFinalised"


@pytest.mark.asyncio
async def test_piece_a_ci_wrapper_is_replayable(tmp_path: Path) -> None:
    record_root = tmp_path / "test-piece-a-replay"
    await Runtime(record_root).run(
        calculator_ci_session(turns=_load_turns(), session_id="test-piece-a-replay")
    )
    assert_replayable(record_root, "3a")


def _production_session_factory(*, session_id: str) -> Topology:
    return session_topology(
        config=session_config(
            driver=DeterministicResponder(seed=0),
            seed="you are a companion in a terminal session",
            tools=CALCULATOR,
            turn_max_steps=8,
            session_id=session_id,
            workspace_path="/tmp/session-test",
        )
    )


@pytest.mark.asyncio
async def test_piece_a_pauses_between_turns_and_finalises_on_exit(tmp_path: Path) -> None:
    turns = _load_turns()
    record_root = tmp_path / "test-piece-a-pauses"
    for turn_index, text in enumerate(turns):
        result = await Runtime(record_root, persistent=True).resume(
            _production_session_factory(session_id="test-piece-a-pauses"),
            resume_event=UserMessage(
                text=text,
                turn_index=turn_index,
                assembled_prompt=text,
                slash_source="chat",
            ),
        )
        if turn_index < 2:
            assert result.status == "paused", (
                f"turn {turn_index} expected pause, got {result.status}"
            )
        else:
            assert result.status == "finalised", (
                f"turn {turn_index} (/exit) expected finalised, got {result.status}"
            )
    envelopes = _read(record_root)
    term_events = [e for e in envelopes if e["kind"] == "substrate.TerminationMatched"]
    decisions = [e["payload"].get("decision") for e in term_events]
    assert decisions == ["pause-await-input", "pause-await-input", "finalise-run"], (
        f"unexpected TerminationMatched decisions: {decisions}"
    )
    pause_conditions = [
        e["payload"].get("resume_condition")
        for e in term_events
        if e["payload"].get("decision") == "pause-await-input"
    ]
    assert pause_conditions == ["UserMessage", "UserMessage"]
    assert_event(record_root, "SessionEnded", reason="user_exit")
    parks = [e for e in envelopes if e["kind"] == "Returned"]
    park_turns = [e["payload"]["turn_index"] for e in parks]
    assert park_turns == [0, 1]


def test_fixture_shape() -> None:
    entries = json.loads(_FIXTURE_FILE.read_text(encoding="utf-8"))
    assert isinstance(entries, list) and len(entries) == 3
    assert all(isinstance(e, dict) and "text" in e for e in entries)
    assert entries[-1]["text"] == "/exit"
    synthetic = [
        {"seq": i, "kind": "UserMessage", "payload": {"text": e["text"]}, "schema": "UserMessage"}
        for i, e in enumerate(entries)
    ]
    assert_sequence(synthetic, ["UserMessage", "UserMessage", "UserMessage"])
