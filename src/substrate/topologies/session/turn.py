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
`Event` is imported under TYPE_CHECKING only, so this module adds no runtime import of the type layer
beyond the plain name constants below.
"""

from __future__ import annotations

from enum import Enum, auto
from typing import TYPE_CHECKING, Any

from msgspec import Struct

from ...constants import (
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_STARTED,
)
from ..tool_loop.kinds import TOOL_RESULT
from .vocabulary import (
    MODEL_REPLY,
    PRODUCER_KIND_LANGUAGE,
    PRODUCER_KIND_MODEL,
    PRODUCER_KIND_RETURN,
    PRODUCER_KIND_SESSION_END,
    PRODUCER_KIND_SESSION_PROMPT,
    PRODUCER_KIND_SKILL_FRAGMENT,
    PRODUCER_KIND_TOOL,
    RETURNED,
    SESSION_ENDED,
    USER_MESSAGE,
)

if TYPE_CHECKING:
    from ...types import Event


class Phase(Enum):
    """The turn's eight states (design paper § "Session state machine").

    A `UserMessage` opens a turn (`TURN_OPEN`); a message that arrives while a setting differs from
    the record records the change through `session_prompt` (`SESSION_PROMPT`); a `/dellm` message
    loads a skill's body as a fragment (`SKILL_FRAGMENT`); the `model` Producer builds, records and
    sends the prompt (`MODEL_STEP`); a `tool_use` reply runs a tool through the shared seam
    (`TOOL`); a final reply measures the turn's language when the session names it (`LANGUAGE`); the
    `return` Producer hands control back to the user (`RETURN`); a `/exit`, the turn cap or an end
    request ends the session (`END`).

    The session opens in `SESSION_PROMPT`: its session-open fragments run first (the
    `Initial(session_prompt)` Producer), before the first `UserMessage`. Between turns it rests in
    `RETURN` — the paused state a `UserMessage` reopens. The members are build-time identities, not
    record strings (K266); `auto()` values are never serialized.
    """

    TURN_OPEN = auto()
    SESSION_PROMPT = auto()
    SKILL_FRAGMENT = auto()
    MODEL_STEP = auto()
    TOOL = auto()
    LANGUAGE = auto()
    RETURN = auto()
    END = auto()


class TurnState(Struct, frozen=True):
    """The turn machine as one value (design paper § "Session state machine").

    `phase` is the current `Phase`; `turn_index` is the 0-based turn the session is on; `step` is
    the model step within that turn (0 on a turn's first model call, incremented as each `ToolResult`
    re-fires the model). Frozen, so `advance` returns a fresh state rather than mutating one and the
    fold carries no shared state. Not a record vocabulary Struct: it is never emitted or serialized,
    so it declares no kind name and joins no `SESSION_KINDS` list (K266).
    """

    phase: Phase
    turn_index: int = 0
    step: int = 0


# The session opens by running its session-open prompt fragments (the `Initial(session_prompt)`
# Producer), so a fold that has seen nothing yet is in SESSION_PROMPT; `substrate.RunStarted`
# re-asserts it at seq 0.
INITIAL_TURN_STATE = TurnState(phase=Phase.SESSION_PROMPT)


# ProducerStarted carries the head Producer's kind; its kind selects the phase the turn is now in.
# Producers off the turn's critical path — `session_started` (the boot instrument), `driver_stepper`
# (the CI harness that injects messages), `first_message` (writes the first UserMessage),
# `interrupt_fragment` (injects a fragment the model reads on its next step) and `report` (a run
# session's report) — are absent here, so their start leaves the phase where it was.
_PHASE_BY_PRODUCER: dict[str, Phase] = {
    PRODUCER_KIND_SESSION_PROMPT: Phase.SESSION_PROMPT,
    PRODUCER_KIND_SKILL_FRAGMENT: Phase.SKILL_FRAGMENT,
    PRODUCER_KIND_MODEL: Phase.MODEL_STEP,
    PRODUCER_KIND_TOOL: Phase.TOOL,
    PRODUCER_KIND_LANGUAGE: Phase.LANGUAGE,
    PRODUCER_KIND_RETURN: Phase.RETURN,
    PRODUCER_KIND_SESSION_END: Phase.END,
}


def _subject_kind(payload: Any) -> str | None:
    """The kind of the Producer a lifecycle event is about (its payload's subject ref, P-SUBJECT-ID).

    The envelope's own `producer` is null for runtime-emitted lifecycle events; the Producer the
    event concerns rides the payload as `{"producer": {"kind": ..., "instance": ..., ...}}`. This is
    what `_producer_kind_from_ref` reads off the decoded lifecycle Struct in a Trigger context.
    """
    if not isinstance(payload, dict):
        return None
    ref = payload.get("producer")
    return ref.get("kind") if isinstance(ref, dict) else None


def advance(state: TurnState, event: Event) -> TurnState:
    """Fold one event into the turn state — pure, total, no I/O.

    The phase follows the Producer at the head of the turn, the same realized log the Trigger
    predicates read:

    - `substrate.RunStarted` opens the run in `SESSION_PROMPT` (turn 0, step 0).
    - A `UserMessage` opens a turn: `TURN_OPEN`, its `turn_index`, step reset to 0. This is the phase
      `model-on-user-message`, `skill-fragment-on-user-message`, `session-prompt-on-user-message-
      change` and the end Triggers gate on; which one fires is their residual event / config check
      (`_skill_of`, `_pending_changes`, the exit sentinel, the turn cap), not the phase.
    - A `substrate.ProducerStarted` moves the phase to its subject's phase (`session_prompt` →
      `SESSION_PROMPT`, `skill_fragment` → `SKILL_FRAGMENT`, `model` → `MODEL_STEP`, `tool` →
      `TOOL`, `language` → `LANGUAGE`, `return` → `RETURN`, `session_end` → `END`). A head Producer's
      `ProducerCompleted` / `ProducerFailed` / `ProducerCancelled` does NOT move the phase — the
      predicates that start the next step read `_producer_kind_from_ref` on the just-completed
      Producer while the phase still names it; the next `ProducerStarted` advances it. The one
      exception is the `tool` Producer: a tool runs inside a model step, so its `ProducerCompleted`
      or `ProducerFailed` returns the phase to `MODEL_STEP` — the step resumes. On the harness MCP
      path (K286) the single model step calls the tool and continues to its reply with no new
      `ProducerStarted`, so without this the phase would stay `TOOL` through the final `ModelReply`
      and `return-on-reply`/`return-on-model-error` would fire in `TOOL`, not `MODEL_STEP`. A tool
      `ProducerCancelled` is a hard interrupt that returns the turn, so it leaves the phase at `TOOL`
      for `return-on-interrupt` to read the cancelled subject.
    - A `ModelReply` records this model step (`step`, `turn_index`) with the phase already
      `MODEL_STEP`; a `ToolResult` records the step reached with the phase already `TOOL`.
    - `Returned` and `SessionEnded` re-assert `RETURN` / `END` (their Producer's start set it).

    Every other kind (TriggerFired, ProducerStarted of an off-path Producer, PromptComposed,
    PromptFragment, SessionStarted, …) leaves the state unchanged.
    """
    kind = event.kind
    payload = event.payload if isinstance(event.payload, dict) else {}

    if kind == RUN_STARTED:
        return TurnState(phase=Phase.SESSION_PROMPT, turn_index=0, step=0)

    if kind == USER_MESSAGE:
        return TurnState(
            phase=Phase.TURN_OPEN,
            turn_index=int(payload.get("turn_index", state.turn_index)),
            step=0,
        )

    if kind == PRODUCER_STARTED:
        phase = _PHASE_BY_PRODUCER.get(_subject_kind(payload) or "")
        return state if phase is None else TurnState(phase, state.turn_index, state.step)

    if kind in (PRODUCER_COMPLETED, PRODUCER_FAILED):
        # A tool runs inside the model step; its completion or failure resumes the step (K286: the
        # harness MCP path's one model step calls the tool and continues to its reply). Every other
        # head Producer's completion leaves the phase naming it, so the next step's predicate reads
        # `_producer_kind_from_ref` while the phase still names the just-completed Producer.
        if state.phase is Phase.TOOL and _subject_kind(payload) == PRODUCER_KIND_TOOL:
            return TurnState(Phase.MODEL_STEP, state.turn_index, state.step)
        return state

    if kind == MODEL_REPLY:
        return TurnState(
            phase=state.phase,
            turn_index=int(payload.get("turn_index", state.turn_index)),
            step=int(payload.get("step", state.step)),
        )

    if kind == TOOL_RESULT:
        return TurnState(
            phase=state.phase,
            turn_index=state.turn_index,
            step=int(payload.get("step", state.step)),
        )

    if kind == RETURNED:
        return TurnState(Phase.RETURN, state.turn_index, state.step)

    if kind == SESSION_ENDED:
        return TurnState(Phase.END, state.turn_index, state.step)

    return state
