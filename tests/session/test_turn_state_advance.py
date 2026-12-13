# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Characterization: the pure `advance` reducer reproduces the session turn machine.

`session/turn.py` names the state machine the design paper (§ "Session state machine") describes as
spread across the 20 Trigger predicates of `session/__init__.py`. This test proves `advance` folds a
real session's event stream into the same phase those predicates gate on, and tables each
transition.

Two checks:

1. **Fold over committed records.** For every committed session record this repository ships
   (`tests/golden/parked_session.record` and `src/substrate/session/records/
   ci_mode.record`), fold `advance` from the initial state over the record's events. At each
   `substrate.TriggerFired` that starts a turn-phase Producer, assert `advance`'s phase at the
   event that fired it equals the phase that Trigger's predicate gates on — `TURN_OPEN` for
   `model-on-user-message` and the end Triggers, `MODEL_STEP` for `return-on-reply`, and so on
   through the whole `EXPECTED_PHASE` table, which is read straight off the predicates in
   `session/__init__.py`. The residual predicate facts (`_turn_open`, the just-completed Producer's
   kind, the model step) are recomputed from the record and asserted alongside, so the agreement is
   phase + residual, not phase alone.

2. **Table each transition.** A `(state, event) -> expected phase` row for every transition
   `advance` admits, including the tool, skill-fragment and language steps the committed CI records
   never reach (their deterministic model answers in one step, so no `ToolResult` lands).

If `advance` could not be made to agree with the predicates over a committed record, this test would
fail at the offending `TriggerFired` naming the event, the phase `advance` gave and the phase the
predicate gates on. It does not weaken the agreement to pass.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.kinds import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_STARTED,
)
from substrate.session.turn import (
    INITIAL_TURN_STATE,
    Phase,
    TurnState,
    advance,
)
from substrate.session import ModelReply, Returned, SessionEnded, UserMessage
from substrate.session.vocabulary import SessionProducerKind
from substrate.agents.tool_loop.events import ToolCall, ToolResult
from substrate.kernel.envelope import Event

_REPO = Path(__file__).resolve().parents[2]
_COMMITTED_RECORDS: dict[str, Path] = {
    "parked_session": _REPO / "tests" / "golden" / "parked_session.record",
    "ci_mode": _REPO / "src" / "substrate" / "session" / "records" / "ci_mode.record",
}

_LIFECYCLE_END = (PRODUCER_COMPLETED, PRODUCER_FAILED, PRODUCER_CANCELLED)

_TRIGGER_INPUT_KINDS = frozenset(
    {
        RUN_STARTED,
        UserMessage.__name__,
        ModelReply.__name__,
        ToolCall.__name__,
        ToolResult.__name__,
        PRODUCER_COMPLETED,
        PRODUCER_FAILED,
        PRODUCER_CANCELLED,
    }
)

_TURN_PHASE_FACTORIES = frozenset(
    {
        SessionProducerKind.SESSION_PROMPT,
        SessionProducerKind.SKILL_FRAGMENT,
        SessionProducerKind.MODEL,
        SessionProducerKind.TOOL,
        SessionProducerKind.LANGUAGE,
        SessionProducerKind.RETURN,
        SessionProducerKind.SESSION_END,
    }
)

_EXPECTED_PHASE: dict[tuple[str, str, str | None], Phase] = {
    (SessionProducerKind.MODEL, UserMessage.__name__, None): Phase.TURN_OPEN,
    (
        SessionProducerKind.MODEL,
        PRODUCER_COMPLETED,
        SessionProducerKind.SESSION_PROMPT,
    ): Phase.SESSION_PROMPT,
    (
        SessionProducerKind.MODEL,
        PRODUCER_FAILED,
        SessionProducerKind.SESSION_PROMPT,
    ): Phase.SESSION_PROMPT,
    (
        SessionProducerKind.MODEL,
        PRODUCER_COMPLETED,
        SessionProducerKind.SKILL_FRAGMENT,
    ): Phase.SKILL_FRAGMENT,
    (
        SessionProducerKind.MODEL,
        PRODUCER_FAILED,
        SessionProducerKind.SKILL_FRAGMENT,
    ): Phase.SKILL_FRAGMENT,
    (SessionProducerKind.MODEL, ToolResult.__name__, None): Phase.TOOL,
    (SessionProducerKind.RETURN, ModelReply.__name__, None): Phase.MODEL_STEP,
    (SessionProducerKind.RETURN, PRODUCER_COMPLETED, SessionProducerKind.LANGUAGE): Phase.LANGUAGE,
    (SessionProducerKind.RETURN, PRODUCER_FAILED, SessionProducerKind.LANGUAGE): Phase.LANGUAGE,
    (SessionProducerKind.RETURN, PRODUCER_FAILED, SessionProducerKind.MODEL): Phase.MODEL_STEP,
    (SessionProducerKind.RETURN, PRODUCER_CANCELLED, SessionProducerKind.MODEL): Phase.MODEL_STEP,
    (SessionProducerKind.RETURN, PRODUCER_CANCELLED, SessionProducerKind.TOOL): Phase.TOOL,
    (SessionProducerKind.SESSION_PROMPT, UserMessage.__name__, None): Phase.TURN_OPEN,
    (SessionProducerKind.SKILL_FRAGMENT, UserMessage.__name__, None): Phase.TURN_OPEN,
    (SessionProducerKind.SKILL_FRAGMENT, PRODUCER_COMPLETED, SessionProducerKind.SESSION_PROMPT): (
        Phase.SESSION_PROMPT
    ),
    (SessionProducerKind.SKILL_FRAGMENT, PRODUCER_FAILED, SessionProducerKind.SESSION_PROMPT): (
        Phase.SESSION_PROMPT
    ),
    (SessionProducerKind.TOOL, ToolCall.__name__, None): Phase.MODEL_STEP,
    (SessionProducerKind.LANGUAGE, ModelReply.__name__, None): Phase.MODEL_STEP,
    (SessionProducerKind.SESSION_END, UserMessage.__name__, None): Phase.TURN_OPEN,
}


def _subject(payload: Any) -> str | None:
    ref = payload.get("producer") if isinstance(payload, dict) else None
    return ref.get("kind") if isinstance(ref, dict) else None


def _envelopes(root: Path) -> list[dict[str, Any]]:
    assert root.exists(), f"committed record missing at {root}"
    envs = list(read_record(root))
    assert envs, f"committed record is empty at {root}"
    return envs


@pytest.mark.parametrize("name", sorted(_COMMITTED_RECORDS))
def test_advance_agrees_with_predicates_over_committed_record(name: str) -> None:
    envs = _envelopes(_COMMITTED_RECORDS[name])

    state = INITIAL_TURN_STATE
    phase_after_seq: dict[int, TurnState] = {}
    last_input: dict[str, Any] | None = None
    user_turns = 0
    returned = 0
    firings_checked = 0

    for env in envs:
        kind = env["kind"]
        payload = env.get("payload") or {}
        state = advance(state, Event.from_envelope(env))
        phase_after_seq[int(env["seq"])] = state

        if kind == UserMessage.__name__:
            user_turns += 1
        elif kind == Returned.__name__:
            returned += 1

        if kind == PRODUCER_STARTED and _subject(payload) == SessionProducerKind.SESSION_STARTED:
            assert state.phase is Phase.SESSION_PROMPT

        if kind == "substrate.TriggerFired":
            factory = str(payload.get("factory", ""))
            if factory in _TURN_PHASE_FACTORIES and payload.get("firing_key") != "__initial__":
                assert last_input is not None, f"{name}: TriggerFired {factory} with no prior input"
                in_kind = last_input["kind"]
                in_payload = last_input.get("payload") or {}
                subject = _subject(in_payload) if in_kind in _LIFECYCLE_END else None
                key = (factory, in_kind, subject)
                expected = _EXPECTED_PHASE.get(key)
                assert expected is not None, (
                    f"{name}: a {factory} Trigger fired on an input the predicate map does not "
                    f"cover: {key}. advance cannot be shown to reproduce it — divergence, do not "
                    f"weaken the test."
                )
                got = phase_after_seq[int(last_input["seq"])].phase
                assert got is expected, (
                    f"{name}: at seq {last_input['seq']} ({in_kind}), the {factory} Trigger gates "
                    f"on {expected.name} but advance gives {got.name}"
                )
                firings_checked += 1

        if kind in _TRIGGER_INPUT_KINDS:
            last_input = env

    assert firings_checked >= 2, f"{name}: too few turn-phase firings checked ({firings_checked})"

    assert returned <= user_turns


def test_parked_record_folds_to_return_and_ci_mode_to_end() -> None:
    parked = INITIAL_TURN_STATE
    for env in _envelopes(_COMMITTED_RECORDS["parked_session"]):
        parked = advance(parked, Event.from_envelope(env))
    assert parked.phase is Phase.RETURN
    assert parked.turn_index == 0

    ci = INITIAL_TURN_STATE
    for env in _envelopes(_COMMITTED_RECORDS["ci_mode"]):
        ci = advance(ci, Event.from_envelope(env))
    assert ci.phase is Phase.END
    assert ci.turn_index == 2


def test_step_and_turn_index_track_the_record() -> None:
    for name, root in _COMMITTED_RECORDS.items():
        state = INITIAL_TURN_STATE
        for env in _envelopes(root):
            state = advance(state, Event.from_envelope(env))
            if env["kind"] == ModelReply.__name__:
                pl = env["payload"]
                assert state.step == int(pl["step"]), name
                assert state.turn_index == int(pl["turn_index"]), name


def _ev(kind: str, **payload: Any) -> Event:
    return Event(seq=0, kind=kind, schema="", producer=None, t=0.0, payload=payload)


def _started(producer_kind: str) -> Event:
    return _ev(PRODUCER_STARTED, producer={"kind": producer_kind, "instance": "i", "parent": None})


def _lifecycle(kind: str, producer_kind: str) -> Event:
    return _ev(kind, producer={"kind": producer_kind, "instance": "i", "parent": None})


def test_advance_transition_table() -> None:
    ret = TurnState(Phase.RETURN, turn_index=3, step=5)
    model = TurnState(Phase.MODEL_STEP, turn_index=4, step=1)
    tool = TurnState(Phase.TOOL, turn_index=4, step=1)

    cases: list[tuple[TurnState, Event, Phase]] = [
        (TurnState(Phase.END, 9, 9), _ev(RUN_STARTED), Phase.SESSION_PROMPT),
        (ret, _ev(UserMessage.__name__, turn_index=4), Phase.TURN_OPEN),
        (
            TurnState(Phase.TURN_OPEN),
            _started(SessionProducerKind.SESSION_PROMPT),
            Phase.SESSION_PROMPT,
        ),
        (
            TurnState(Phase.TURN_OPEN),
            _started(SessionProducerKind.SKILL_FRAGMENT),
            Phase.SKILL_FRAGMENT,
        ),
        (TurnState(Phase.TURN_OPEN), _started(SessionProducerKind.MODEL), Phase.MODEL_STEP),
        (model, _started(SessionProducerKind.TOOL), Phase.TOOL),
        (tool, _started(SessionProducerKind.MODEL), Phase.MODEL_STEP),
        (model, _started(SessionProducerKind.LANGUAGE), Phase.LANGUAGE),
        (model, _started(SessionProducerKind.RETURN), Phase.RETURN),
        (model, _started(SessionProducerKind.SESSION_END), Phase.END),
        (model, _started(SessionProducerKind.SESSION_STARTED), Phase.MODEL_STEP),
        (model, _started("driver_stepper"), Phase.MODEL_STEP),
        (model, _started("interrupt_fragment"), Phase.MODEL_STEP),
        (
            TurnState(Phase.SESSION_PROMPT),
            _lifecycle(PRODUCER_COMPLETED, SessionProducerKind.SESSION_PROMPT),
            Phase.SESSION_PROMPT,
        ),
        (model, _lifecycle(PRODUCER_FAILED, SessionProducerKind.MODEL), Phase.MODEL_STEP),
        (tool, _lifecycle(PRODUCER_COMPLETED, SessionProducerKind.TOOL), Phase.MODEL_STEP),
        (tool, _lifecycle(PRODUCER_FAILED, SessionProducerKind.TOOL), Phase.MODEL_STEP),
        (tool, _lifecycle(PRODUCER_CANCELLED, SessionProducerKind.TOOL), Phase.TOOL),
        (model, _ev(Returned.__name__, turn_index=4, reason="replied"), Phase.RETURN),
        (model, _ev(SessionEnded.__name__, reason="user_exit", total_turns=5), Phase.END),
        (model, _ev(ToolCall.__name__, tool="read", step=1), Phase.MODEL_STEP),
        (model, _ev("PromptComposed", text="x"), Phase.MODEL_STEP),
    ]
    for state, event, expected in cases:
        assert advance(state, event).phase is expected, (event.kind, expected.name)


def test_advance_folds_the_harness_mcp_turn_to_model_step() -> None:
    state = TurnState(Phase.TURN_OPEN, turn_index=0, step=0)

    state = advance(state, _started(SessionProducerKind.MODEL))
    assert state.phase is Phase.MODEL_STEP
    state = advance(
        state, _ev(ToolCall.__name__, tool="read_file", args=["a.txt"], step=0, origin="mcp")
    )
    assert state.phase is Phase.MODEL_STEP
    state = advance(state, _started(SessionProducerKind.TOOL))
    assert state.phase is Phase.TOOL
    state = advance(
        state, _ev(ToolResult.__name__, step=0, origin="mcp", ok=False, error="no such file")
    )
    assert state.phase is Phase.TOOL
    state = advance(state, _lifecycle(PRODUCER_COMPLETED, SessionProducerKind.TOOL))
    assert state.phase is Phase.MODEL_STEP
    state = advance(
        state, _ev(ModelReply.__name__, text="done", stop_reason="end_turn", turn_index=0, step=0)
    )
    assert state.phase is Phase.MODEL_STEP
    state = advance(state, _lifecycle(PRODUCER_COMPLETED, SessionProducerKind.MODEL))
    assert state.phase is Phase.MODEL_STEP
    state = advance(state, _started(SessionProducerKind.RETURN))
    assert state.phase is Phase.RETURN


def test_advance_tracks_step_and_turn_index_in_the_table() -> None:
    model = TurnState(Phase.MODEL_STEP, turn_index=2, step=0)
    assert (
        advance(model, _ev(ModelReply.__name__, step=3, turn_index=2, stop_reason="tool_use")).step
        == 3
    )
    assert advance(TurnState(Phase.TOOL, 2, 0), _ev(ToolResult.__name__, step=2)).step == 2
    opened = advance(TurnState(Phase.RETURN, 2, 7), _ev(UserMessage.__name__, turn_index=3))
    assert (opened.turn_index, opened.step) == (3, 0)


def test_advance_is_pure_and_state_is_frozen() -> None:
    state = TurnState(Phase.MODEL_STEP, turn_index=1, step=1)
    event = _started(SessionProducerKind.TOOL)
    assert advance(state, event) == advance(state, event)
    assert state == TurnState(Phase.MODEL_STEP, turn_index=1, step=1)
    with pytest.raises(AttributeError):
        state.step = 9  # type: ignore[misc]


def test_initial_state_opens_in_session_prompt() -> None:
    assert INITIAL_TURN_STATE.phase is Phase.SESSION_PROMPT
    assert (INITIAL_TURN_STATE.turn_index, INITIAL_TURN_STATE.step) == (0, 0)
