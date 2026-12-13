# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The session turn machine as a value: `Phase`, `TurnState` and the pure `advance` reducer.

The design paper (§ "Session state machine") names a fault: `session_topology` implements a state
machine — turn open, session prompt, skill fragment, model step, tool, language measurement,
return, end — with no state type. A phase exists only as a conjunction spread across the 20 Trigger
predicates in `session/__init__.py`, and a reader reconstructs the machine by holding all of them in
mind. This module gives the machine a name: a closed `Phase` enum for those eight states, a frozen
`TurnState` (`phase`, `turn_index`, `step`), and a pure `advance(state, event) -> TurnState` that
folds a session's event stream into the current phase.

`advance` is the design's reducer-View idea (all state lives on the log; a View is its projection).
It is pure — no I/O, no globals — so the whole machine tests as a table and reproduces over a
committed record without running a topology. It keys the phase on the log the predicates key on:
`ProducerStarted` carries the head Producer's kind (the phase the next step runs under), a
`UserMessage` opens the turn, and `Returned` / `SessionEnded` close it — the same realized log the
`_producer_kind_from_ref`, `_turn_open` and `_step_of` predicates read through their Views.

Build-time types, not record vocabulary (K266): `Phase` and `TurnState` name nothing on the wire —
no Producer emits them and no record carries them — so they live here, out of the session Struct
namespace. `advance` reads `Event` (the on-disk envelope's typed form, `types.py`) structurally;
`Event` is imported under TYPE_CHECKING only, so this module adds no runtime import of the type
layer beyond the plain name constants below.
"""

from __future__ import annotations

from enum import Enum, auto
from typing import TYPE_CHECKING, Any

from msgspec import Struct

from ..kernel.kinds import PRODUCER_COMPLETED, PRODUCER_FAILED, PRODUCER_STARTED, RUN_STARTED
from substrate.agents.tool_loop.events import ToolResult
from .structs import ModelReply, Returned, SessionEnded, UserMessage
from .vocabulary import SessionProducerKind

if TYPE_CHECKING:
    from ..kernel.envelope import Event


class Phase(Enum):
    TURN_OPEN = auto()
    SESSION_PROMPT = auto()
    SKILL_FRAGMENT = auto()
    MODEL_STEP = auto()
    TOOL = auto()
    LANGUAGE = auto()
    RETURN = auto()
    END = auto()


class TurnState(Struct, frozen=True):
    phase: Phase
    turn_index: int = 0
    step: int = 0


INITIAL_TURN_STATE = TurnState(phase=Phase.SESSION_PROMPT)


_PHASE_BY_PRODUCER: dict[str, Phase] = {
    SessionProducerKind.SESSION_PROMPT: Phase.SESSION_PROMPT,
    SessionProducerKind.SKILL_FRAGMENT: Phase.SKILL_FRAGMENT,
    SessionProducerKind.MODEL: Phase.MODEL_STEP,
    SessionProducerKind.TOOL: Phase.TOOL,
    SessionProducerKind.LANGUAGE: Phase.LANGUAGE,
    SessionProducerKind.RETURN: Phase.RETURN,
    SessionProducerKind.SESSION_END: Phase.END,
}


def _subject_kind(payload: Any) -> str | None:
    if not isinstance(payload, dict):
        return None
    ref = payload.get("producer")
    return ref.get("kind") if isinstance(ref, dict) else None


def advance(state: TurnState, event: Event) -> TurnState:
    kind = event.kind
    payload = event.payload if isinstance(event.payload, dict) else {}

    if kind == RUN_STARTED:
        return TurnState(phase=Phase.SESSION_PROMPT, turn_index=0, step=0)

    if kind == UserMessage.__name__:
        return TurnState(
            phase=Phase.TURN_OPEN,
            turn_index=int(payload.get("turn_index", state.turn_index)),
            step=0,
        )

    if kind == PRODUCER_STARTED:
        phase = _PHASE_BY_PRODUCER.get(_subject_kind(payload) or "")
        return state if phase is None else TurnState(phase, state.turn_index, state.step)

    if kind in (PRODUCER_COMPLETED, PRODUCER_FAILED):
        if state.phase is Phase.TOOL and _subject_kind(payload) == SessionProducerKind.TOOL:
            return TurnState(Phase.MODEL_STEP, state.turn_index, state.step)
        return state

    if kind == ModelReply.__name__:
        return TurnState(
            phase=state.phase,
            turn_index=int(payload.get("turn_index", state.turn_index)),
            step=int(payload.get("step", state.step)),
        )

    if kind == ToolResult.__name__:
        return TurnState(
            phase=state.phase,
            turn_index=state.turn_index,
            step=int(payload.get("step", state.step)),
        )

    if kind == Returned.__name__:
        return TurnState(Phase.RETURN, state.turn_index, state.step)

    if kind == SessionEnded.__name__:
        return TurnState(Phase.END, state.turn_index, state.step)

    return state
