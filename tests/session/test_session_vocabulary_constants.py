# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Session-vocabulary constants — sprint 070 StrEnum classes + sprint 071
producer-kind / trigger-id enums (sprint 498: `SessionProducerKind`, `SessionTriggerId`).

Pins:
 - Every StrEnum's members map to the documented wire strings.
 - SessionProducerKind and SessionTriggerId member values match the strings
   used at registration sites (grep-check).
 - SESSION_PRODUCER_KINDS and SESSION_TRIGGER_IDS frozensets cover the
   full declared set.
"""

from __future__ import annotations

from substrate.topologies.session.vocabulary import (
    SessionProducerKind,
    SessionTriggerId,
    SESSION_PRODUCER_KINDS,
    SESSION_TRIGGER_IDS,
    ParkReason,
    ReturnReason,
    StopReason,
    SessionEndReason,
    SessionWarningKind,
)


def test_session_end_reason_values() -> None:
    """Every SessionEndReason member maps to its documented wire string.
    Locks the enum against value drift."""
    assert SessionEndReason.USER_EXIT.value == "user_exit"
    assert SessionEndReason.USER_END.value == "user_end"
    assert SessionEndReason.TURN_CAP.value == "turn_cap"
    assert SessionEndReason.DAEMON_SHUTDOWN.value == "daemon_shutdown"
    assert SessionEndReason.CALLER_STOP.value == "caller_stop"  # v0.14 (§ Z.1)
    assert set(SessionEndReason) == {
        SessionEndReason.USER_EXIT,
        SessionEndReason.USER_END,
        SessionEndReason.TURN_CAP,
        SessionEndReason.DAEMON_SHUTDOWN,
        SessionEndReason.CALLER_STOP,
    }


def test_v03_turn_end_values() -> None:
    """ModelReply.stop_reason and Returned.reason wire strings (vocabulary § K)."""
    assert {s.value for s in StopReason} == {"end_turn", "tool_use", "wrap_up"}
    assert {r.value for r in ReturnReason} == {"replied", "model_error", "interrupted"}


def test_park_reason_values() -> None:
    """Every ParkReason member maps to its documented wire string."""
    assert ParkReason.FINAL_ANSWER.value == "final_answer"
    assert ParkReason.MODEL_ERROR.value == "model_error"
    assert ParkReason.INTERRUPT.value == "interrupt"
    assert len(set(ParkReason)) == 3


def test_session_warning_kind_values() -> None:
    """Three v0.2.1 SessionWarning kinds."""
    assert SessionWarningKind.SEED_ALONE_EXCEEDS.value == "seed_alone_exceeds"
    assert SessionWarningKind.BUNDLE_CHANGED.value == "bundle_changed"
    assert SessionWarningKind.FRAGMENT_SOURCE_FAILED.value == "fragment_source_failed"


def test_strenum_equals_str_wire_shape() -> None:
    """StrEnum members compare `==` with their underlying string. Locks
    the msgspec-compat invariant sprint 070 verified at start of card."""
    assert SessionEndReason.USER_EXIT == "user_exit"
    assert ParkReason.FINAL_ANSWER == "final_answer"
    assert SessionWarningKind.FRAGMENT_SOURCE_FAILED == "fragment_source_failed"


def test_producer_kind_final_strs() -> None:
    """Every SessionProducerKind member matches its documented wire
    string. Sprint 071's block."""
    assert SessionProducerKind.SESSION_STARTED == "session_started"
    assert SessionProducerKind.MODEL == "model"
    assert SessionProducerKind.TOOL == "tool"
    assert SessionProducerKind.RETURN == "return"
    assert SessionProducerKind.SESSION_END == "session_end"
    assert SessionProducerKind.SESSION_PROMPT == "session_prompt"
    assert SessionProducerKind.FIRST_MESSAGE == "first_message"
    assert SessionProducerKind.DRIVER_STEPPER == "driver_stepper"


def test_session_producer_kinds_frozenset_covers_all() -> None:
    """SESSION_PRODUCER_KINDS holds every declared producer kind. A
    new SessionProducerKind member that omits itself from the frozenset
    trips here rather than at a subtle predicate site."""
    expected = {
        SessionProducerKind.SESSION_STARTED,
        SessionProducerKind.MODEL,
        SessionProducerKind.TOOL,
        SessionProducerKind.RETURN,
        SessionProducerKind.SESSION_END,
        SessionProducerKind.SESSION_PROMPT,
        SessionProducerKind.FIRST_MESSAGE,
        SessionProducerKind.INTERRUPT_FRAGMENT,
        SessionProducerKind.DRIVER_STEPPER,
        SessionProducerKind.SKILL_FRAGMENT,
        SessionProducerKind.LANGUAGE,
        "report",  # v0.14 (§ Z.2): a run session's report
    }
    assert SESSION_PRODUCER_KINDS == expected


def test_trigger_id_final_strs() -> None:
    """Every TRIGGER_ID_* constant matches its wire string."""
    assert SessionTriggerId.TOOL_ON_TOOL_CALL == "tool-on-tool-call"
    assert SessionTriggerId.MODEL_ON_TOOL_RESULT == "model-on-tool-result"
    assert SessionTriggerId.MODEL_WRAP_UP_ON_TOOL_RESULT == "model-wrap-up-on-tool-result"
    assert SessionTriggerId.RETURN_ON_REPLY == "return-on-reply"
    assert SessionTriggerId.RETURN_ON_MODEL_ERROR == "return-on-model-error"
    assert SessionTriggerId.RETURN_ON_INTERRUPT == "return-on-interrupt"
    assert SessionTriggerId.END_ON_EXIT == "end-on-exit"
    assert SessionTriggerId.END_ON_TURN_CAP == "end-on-turn-cap"
    assert SessionTriggerId.END_ON_END_REQUEST == "end-on-end-request"
    assert SessionTriggerId.DRIVER_STEPPER_ON_RETURNED == "driver-stepper-on-returned"
    assert SessionTriggerId.MODEL_ON_USER_MESSAGE == "model-on-user-message"


def test_session_trigger_ids_frozenset_covers_all() -> None:
    """SESSION_TRIGGER_IDS holds every declared trigger id. K261 removed the per-turn chain's
    four triggers and compose-on-interrupt-tool-result, and added model-on-user-message and
    first-message-on-session-prompt. K263 removed warn-on-fragment-error: session_prompt records a
    failed source itself. K274 added session-prompt-on-session-changed; K277 added
    skill-fragment-on-user-message and model-on-skill-fragment. K299 replaced
    session-prompt-on-session-changed with session-prompt-on-user-message-change,
    model-on-session-prompt-change and skill-fragment-on-session-prompt-change (§ V)."""
    # v0.11 (§ W.4): language-on-reply, return-on-language; v0.14 (§ Z.2): report-on-returned.
    assert len(SESSION_TRIGGER_IDS) == 21
    assert "session-prompt-on-session-changed" not in SESSION_TRIGGER_IDS
    assert {
        "session-prompt-on-user-message-change",
        "model-on-session-prompt-change",
        "skill-fragment-on-session-prompt-change",
    } <= SESSION_TRIGGER_IDS
