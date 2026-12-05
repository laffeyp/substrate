# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Session-topology Views (piece A, sprint 205).

`TurnHistory` keeps each turn's seq span and size, for the model step's history window.

`FragmentCohort` owns turn-scoping for the model step's prompt. Session-open fragments (role,
bundle_*, tools_suite, parent_context), written once by `session_prompt`, land in every prompt.
Turn-scoped fragments (an interrupt directive) belong only to the next prompt: the cohort
clears its turn slice on every PromptComposed, which the model step records before each call.
"""

from __future__ import annotations

from typing import Any, NamedTuple

from ..kernel.constants import PRODUCER_STARTED, RUN_STARTED
from ..kernel.event import Event, Subscription
from ..topologies.tool_loop import ToolResult
from .structs import (
    ModelReply,
    PromptComposed,
    PromptFragment,
    Returned,
    SessionChanged,
    SessionEnded,
    SessionStarted,
    TranscriptCompacted,
    UserMessage,
)
from .turn import INITIAL_TURN_STATE, TurnState, advance
from .vocabulary import (
    CONTROL_DEFAULTS,
    SESSION_OPEN_SOURCES,
    TURN_SCOPED_SOURCES,
    parse_prompt_source,
)


def producer_kind_from_lifecycle_payload(payload: Any) -> str | None:
    """Read `producer.kind` off a `substrate.ProducerStarted / Failed / Cancelled` payload.

    The lifecycle envelopes carry `payload["producer"]` as `{kind, instance, parent}` per
    kernel §4. The session's trigger predicates filter by that kind; this helper is the one
    source of truth for the defensive `isinstance` ladder.
    """
    ref = payload.get("producer") if isinstance(payload, dict) else None
    return ref.get("kind") if isinstance(ref, dict) else None


class HistoryState(NamedTuple):
    """`TurnHistory`'s value: each turn as `(from_seq, to_seq, cost, savings)`, the record's last
    compaction cut, and the driver's measured estimate scale (§ S.2, § S.5)."""

    turns: list[tuple[int, int, int, list[tuple[int, int]]]]
    cleared_through: int | None
    dropped: tuple[int, int] | None
    scale: float
    window: int | None  # § S.9: the context window the harness last reported, if any
    # § S.5 (K350): a harness driver's scale, its first call's whole input over the estimate.
    first_call_scale: float | None = None


class LiveUserTurns:
    """The count of live `UserMessage`s: a continued session's imported ones (`slash_source`
    `continued`, § AF, K351) are history, not turns this session ran. The first message's trigger
    waits for 0, `_turn_index` counts from it, and the turn cap reads it."""

    deterministic = True

    def __init__(self) -> None:
        self.subscription = Subscription(kinds=frozenset({UserMessage.__name__}))
        self._n = 0

    def update(self, event: Event) -> None:
        from .vocabulary import CONTINUED_SLASH_SOURCE

        payload = event.payload if isinstance(event.payload, dict) else {}
        if payload.get("slash_source") != CONTINUED_SLASH_SOURCE:
            self._n += 1

    def value(self) -> int:
        return self._n


class TurnHistory:
    """Each turn's seq span, estimated rendered size, and what clearing each of its tool results
    would save, in record order (K261, K268, K292). Also the record's last `TranscriptCompacted`
    cut, which the next cut starts from, and the driver's measured scale: the latest reported
    `ModelReply.usage.prompt_tokens` over the `total_tokens` of the `PromptComposed` before it.

    The model triggers choose the prompt's history window from these and hand the model step a
    ticket to the kept seq range of the record; the model step reads those events with
    `api.read_range`. The view keeps only the current turn's events (to price it as it grows);
    finished turns are a span, a size and their savings.
    """

    deterministic = True

    def __init__(self, kinds: frozenset[str]) -> None:
        self.subscription = Subscription(kinds=kinds | {PromptComposed.__name__})
        self._turns: list[list[Any]] = []  # [from_seq, to_seq, cost, savings]
        # the current turn's rendering state; each event's count is added as it arrives.
        self._render: Any = None
        self._tools: dict[str, str] = {}
        self._driver_turn = False
        self._cleared: int | None = None
        self._dropped: tuple[int, int] | None = None
        self._last_estimate = 0
        self._scale = 1.0
        self._first_call_scale: float | None = None
        self._window: int | None = None

    def update(self, event: Event) -> None:
        from .transcript import (
            TurnRender,
            event_cost,
            event_saving,
            is_driver_turn,
            measured_scale,
            turn_header_cost,
        )

        payload = event.payload if isinstance(event.payload, dict) else {}
        if event.kind == PromptComposed.__name__:
            self._last_estimate = int(payload.get("total_tokens") or 0)
            return
        if event.kind == TranscriptCompacted.__name__:
            cleared = payload.get("cleared_through_seq")
            dropped = payload.get("dropped_seq_range")
            self._cleared = int(cleared) if isinstance(cleared, int) else None
            self._dropped = (int(dropped[0]), int(dropped[1])) if dropped else None
        elif event.kind == ModelReply.__name__:
            usage = payload.get("usage")
            if isinstance(usage, dict) and isinstance(usage.get("context_window"), int):
                self._window = int(usage["context_window"])
            if isinstance(usage, dict) and not usage.get("estimated", True):
                self._scale = measured_scale(
                    int(usage.get("prompt_tokens") or 0), self._last_estimate
                )
            if isinstance(usage, dict) and isinstance(usage.get("first_call_prompt_tokens"), int):
                self._first_call_scale = measured_scale(
                    int(usage["first_call_prompt_tokens"]), self._last_estimate
                )
        env = {"seq": event.seq, "kind": event.kind, "payload": event.payload}
        if event.kind == UserMessage.__name__:
            self._render, self._tools = TurnRender(), {}
            self._driver_turn = is_driver_turn([env])
            header = 0 if self._driver_turn else turn_header_cost([env])
            self._turns.append([event.seq, event.seq, header, []])
        elif self._render is None:
            return  # before the first UserMessage: not part of any turn
        # one event's count, added once — `transcript.turn_cost` is the same sum. Recounting
        # the whole turn on every event cost 5.35 s of an 11,882-envelope resume.
        self._turns[-1][1] = event.seq
        if not self._driver_turn:
            self._turns[-1][2] += event_cost(env, self._render)
        saving = event_saving(env, self._tools)
        if saving is not None:
            self._turns[-1][3].append(saving)

    def value(self) -> HistoryState:
        return HistoryState(
            turns=[(a, b, c, list(d)) for a, b, c, d in self._turns],
            cleared_through=self._cleared,
            dropped=self._dropped,
            scale=self._scale,
            window=self._window,
            first_call_scale=self._first_call_scale,
        )


class FragmentCohort:
    """Turn-scoped view over `PromptFragment` events.

    Two internal buckets. `_session_open` keeps every session-open fragment in arrival order;
    `session_prompt` writes them once per session (a bundle's `extends` chain gives one
    methodology fragment per link), and a resume writes none (K265). Before K265 it kept one slot
    per source and the newest won, which dropped all but the last link's methodology. `_turn`
    accumulates turn-scoped fragments in arrival order and clears on every `PromptComposed`, so a
    fragment reaches exactly one prompt.

    `value()` returns a merged list of `(seq, payload)` tuples ordered by seq. The model
    triggers pass them as the step's `fragments`, and PromptComposed records their seqs in
    `fragment_seqs`, so a reader can trace a prompt back to every source PromptFragment.

    An unknown source value is dropped with no state change. Deterministic
    (payload-derived, no wall-clock read); the compose-emit boundary is a
    typed record event, not an external timer.
    """

    deterministic = True

    def __init__(self) -> None:
        self.subscription = Subscription(
            kinds=frozenset({PromptFragment.__name__, PromptComposed.__name__})
        )
        self._session_open: list[tuple[int, dict[str, Any]]] = []
        self._turn: list[tuple[int, dict[str, Any]]] = []

    def update(self, event: Event) -> None:
        payload = event.payload if isinstance(event.payload, dict) else {}
        if event.kind == PromptComposed.__name__:
            self._turn.clear()
            return
        raw_source = payload.get("source")
        if not isinstance(raw_source, str):
            return
        source = parse_prompt_source(raw_source)
        if source is None:
            return
        entry = (event.seq, dict(payload))
        if source in SESSION_OPEN_SOURCES:
            self._session_open.append(entry)
        elif source in TURN_SCOPED_SOURCES:
            self._turn.append(entry)

    def value(self) -> list[tuple[int, dict[str, Any]]]:
        merged = _newest_generation(self._session_open) + self._turn
        merged.sort(key=lambda item: item[0])
        return merged


def _generation(payload: dict[str, Any]) -> int:
    provenance = payload.get("provenance")
    raw = provenance.get("generation") if isinstance(provenance, dict) else None
    return int(raw) if isinstance(raw, int) else -1


def _newest_generation(
    entries: list[tuple[int, dict[str, Any]]],
) -> list[tuple[int, dict[str, Any]]]:
    """K274: a SessionChanged of the bundle or per_turn writes those sources again, each fragment
    carrying the change's seq as `generation`. For each source keep only its newest generation;
    fragments written at session open are generation -1."""
    newest: dict[str, int] = {}
    for _seq, payload in entries:
        source = str(payload.get("source", ""))
        newest[source] = max(newest.get(source, -1), _generation(payload))
    return [
        (seq, payload)
        for seq, payload in entries
        if _generation(payload) == newest[str(payload.get("source", ""))]
    ]


class SessionSettings:
    """The last recorded driver, bundle, reminder line and date (K274). The model step compares
    them with the session's current settings and writes a SessionChanged for each that differs.

    Folds `SessionStarted` (driver, bundle, the baseline's date), the newest `per_turn` fragment,
    and `SessionChanged` (the new value). A field never recorded is absent, and absent fields
    are not compared."""

    deterministic = True

    def __init__(self) -> None:
        self.subscription = Subscription(
            kinds=frozenset(
                {SessionStarted.__name__, PromptFragment.__name__, SessionChanged.__name__}
            )
        )
        self._settings: dict[str, str] = {}

    def update(self, event: Event) -> None:
        payload = event.payload if isinstance(event.payload, dict) else {}
        if event.kind == SessionStarted.__name__:
            self._settings["driver"] = str(payload.get("driver_model") or "")
            self._settings["bundle"] = str(payload.get("bundle") or "")
            self._settings.setdefault("per_turn", "")
            baseline = payload.get("baseline")
            if isinstance(baseline, dict) and baseline.get("date"):
                self._settings["date"] = str(baseline["date"])
            # § T (K296): the controls the session opened with; a record from before v0.8 opened
            # at the defaults, so a control set on it later is still seen as a change.
            for control, default in CONTROL_DEFAULTS.items():
                self._settings[control] = str(payload.get(control) or default)
        elif event.kind == PromptFragment.__name__:
            if parse_prompt_source(str(payload.get("source", ""))) == "per_turn":
                self._settings["per_turn"] = str(payload.get("text", ""))
        elif event.kind == SessionChanged.__name__:
            self._settings[str(payload.get("field", ""))] = str(payload.get("new", ""))

    def value(self) -> dict[str, str]:
        return dict(self._settings)


class TurnStateView:
    """The session turn machine as a reducer View (design paper r4 § "Session state machine").

    Folds `advance` from `INITIAL_TURN_STATE` over the session's events and exposes the current
    `TurnState` — its `phase` the turn's phase, `turn_index` and `step` the turn and model step.
    The design's reducer-View idea: all state lives on the log and this View is its projection, so
    the machine is read off the record rather than reconstructed by holding the 20 Trigger
    predicates in mind.

    It subscribes to exactly the kinds `advance` transitions on: `substrate.RunStarted` and a
    `UserMessage` open, a `substrate.ProducerStarted` moves the phase to its subject Producer's, a
    `ModelReply` or `ToolResult` records the step, and `Returned` / `SessionEnded` close. `advance`
    is total — every other kind leaves the state unchanged — so an unseen kind costs no transition.
    Deterministic (payload-derived, no wall-clock read).

    No predicate reads this View yet (card B4 moves the Triggers onto `phase_is` reading it);
    registering it adds its name to the manifest's `views` list and changes nothing else.
    """

    deterministic = True

    def __init__(self) -> None:
        self.subscription = Subscription(
            kinds=frozenset(
                {
                    RUN_STARTED,
                    UserMessage.__name__,
                    PRODUCER_STARTED,
                    ModelReply.__name__,
                    ToolResult.__name__,
                    Returned.__name__,
                    SessionEnded.__name__,
                }
            )
        )
        self._state = INITIAL_TURN_STATE

    def update(self, event: Event) -> None:
        self._state = advance(self._state, event)

    def value(self) -> TurnState:
        return self._state
