---
id: 463
status: pending
phase: 5
pass_kind: finish
---

# Sprint 463 — the session's Views are folds

*Committed in substrate-ui.*

## scope

The eight Views of `views/projections.py` take the form substrate ships: each names the events it listens to with `on` and the next state with `fold`. The classes with `kinds`, `update` and `value` go. Each View keeps its name, its `deterministic` flag, its events and the value it gives for the same record; a new test holds all four.

## prerequisites

- 381, 383 (give the tool events at `topologies.session.events`)
- 407, 453 (change other imports of `test_context_window.py` and `test_harness_prompt_measured.py`)
- 455 (the face of `views/`)
- 460 (reads `HistoryState`)
- 462 (changes `scripts/complexity_baseline.json`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/views/projections.py`, as card 383 leaves it
- `topologies/session/views/turn_state.py`
- `topologies/session/prompt_assembly/history_window.py`, `event_cost`, `event_saving`, `measured_scale`, `turn_header_cost`
- `topologies/session/prompt_assembly/model_prompt.py`, `TURN_EVENT_KINDS`, `TurnRender`, `is_driver_turn`
- `../substrate/src/substrate/view/view.py` and `standard.py`
- the five tests under "Files modified"

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The names, the order and the events of the eight Views stay, so a `RunStarted` is recorded as before.
- The value of each View, after each event of a record, is today's.
- `HistoryState`, `SessionViewName`, `SESSION_VIEWS` and the eight names keep their names. `HistoryState` keeps its fields.

## artifact contract

### Files created

- `tests/orchestration/session/test_session_views.py`

### Files modified

- `topologies/session/views/projections.py`
- `scripts/complexity_baseline.json`, one entry goes
- `tests/orchestration/bundles/test_bundle_style_stack.py`, `tests/orchestration/drivers/test_context_window.py`, `tests/orchestration/prompts/test_harness_prompt_measured.py`, `tests/orchestration/prompts/test_turn_counted_once.py`, `tests/orchestration/session/test_defect_turn_state_view.py`: each builds its View from the declaration
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`topologies/session/views/projections.py`**, the whole file below its two license lines. New:

```python
"""The Views of a session: what its Triggers read of the events so far.

`TURN_HISTORY` keeps each turn's span of seqs and its size, for the window of the model step.

`FRAGMENT_COHORT` holds the prompt fragments of the next model call. Those written when the session
opens (the role, the bundle, the tools, the parent's context) are in every prompt. A fragment of one
turn, such as an interrupt's directive, is in the next prompt only: each `PromptComposed`, which the
model step records before its call, ends it.
"""

from __future__ import annotations

from collections.abc import Callable
from enum import StrEnum
from typing import Any, NamedTuple

from substrate import (
    Event,
    ProducerCompleted,
    ProducerFailed,
    RunStarted,
    View,
    ViewName,
    kind_count,
)
from substrate.event import ProducerStarted
from topologies.session.events import BackgroundTaskEnded
from topologies.session.events import FinalAnswer
from topologies.session.events import HarnessToolCall
from topologies.session.events import HarnessToolResult
from topologies.session.events import ModelReply
from topologies.session.events import Park
from topologies.session.events import PromptComposed
from topologies.session.events import PromptFragment
from topologies.session.events import Returned
from topologies.session.events import SessionChanged
from topologies.session.events import SessionEnded
from topologies.session.events import SessionStarted
from topologies.session.events import ToolCall
from topologies.session.events import ToolResult
from topologies.session.events import TopologyRunEnded
from topologies.session.events import TranscriptCompacted
from topologies.session.events import UserMessage
from topologies.session.prompt_assembly.history_window import event_cost
from topologies.session.prompt_assembly.history_window import event_saving
from topologies.session.prompt_assembly.history_window import measured_scale
from topologies.session.prompt_assembly.history_window import turn_header_cost
from topologies.session.prompt_assembly.model_prompt import TurnRender
from topologies.session.prompt_assembly.model_prompt import is_driver_turn
from topologies.session.views.turn_state import INITIAL_TURN_STATE
from topologies.session.views.turn_state import TurnState
from topologies.session.views.turn_state import advance
from topologies.session.session_vocabulary.controls import CONTROL_DEFAULTS
from topologies.session.session_vocabulary.prompt_sources import SESSION_OPEN_SOURCES
from topologies.session.session_vocabulary.prompt_sources import TURN_SCOPED_SOURCES
from topologies.session.session_vocabulary.prompt_sources import PromptSource
from topologies.session.session_vocabulary.prompt_sources import parse_prompt_source
from topologies.session.session_vocabulary.kinds import CONTINUED_SLASH_SOURCE


class SessionViewName(StrEnum):
    RESULTS = "results"
    USER_TURNS = "user_turns"
    USER_MESSAGES = "user_messages"
    RETURNED_TURNS = "returned_turns"
    FRAGMENT_COHORT = "fragment_cohort"
    SESSION_SETTINGS = "session_settings"
    TURN_HISTORY = "turn_history"
    TURN_STATE = "turn_state"


class HistoryState(NamedTuple):
    turns: list[tuple[int, int, int, list[tuple[int, int]]]]
    cleared_through: int | None
    dropped: tuple[int, int] | None
    reported_tokens: int
    counted_tokens: int
    window: int | None
    first_call_scale: float | None = None


def _payload_of(event: Event) -> dict[str, Any]:
    return event.payload if isinstance(event.payload, dict) else {}


def _append_payload(payloads: list[dict[str, Any]], event: Event) -> list[dict[str, Any]]:
    payloads.append(event.payload)
    return payloads


def _count_live_message(turns: int, message: Event) -> int:
    is_continued = _payload_of(message).get("slash_source") == CONTINUED_SLASH_SOURCE
    return turns if is_continued else turns + 1


class CountedTurn:
    def __init__(self, message: dict[str, Any]) -> None:
        self._is_driver_turn = is_driver_turn([message])
        self._render = TurnRender()
        self._tools: dict[str, str] = {}
        self._first_seq = message["seq"]
        self._last_seq = message["seq"]
        self._cost = 0 if self._is_driver_turn else turn_header_cost([message])
        self._savings: list[tuple[int, int]] = []
        self.add(message)

    def add(self, event: dict[str, Any]) -> None:
        self._last_seq = event["seq"]
        if not self._is_driver_turn:
            self._cost += event_cost(event, self._render)
        saving = event_saving(event, self._tools)
        if saving is not None:
            self._savings.append(saving)

    def counted(self) -> tuple[int, int, int, list[tuple[int, int]]]:
        return self._first_seq, self._last_seq, self._cost, list(self._savings)


class TurnHistory:
    def __init__(self) -> None:
        self._turns: list[CountedTurn] = []
        self._cleared_through: int | None = None
        self._dropped: tuple[int, int] | None = None
        self._composed_tokens = 0
        self._reported_tokens = 0
        self._counted_tokens = 0
        self._window: int | None = None
        self._first_call_scale: float | None = None

    def prompt_composed(self, payload: dict[str, Any]) -> None:
        self._composed_tokens = int(payload.get("total_tokens") or 0)

    def transcript_compacted(self, payload: dict[str, Any]) -> None:
        cleared = payload.get("cleared_through_seq")
        dropped = payload.get("dropped_seq_range")
        self._cleared_through = int(cleared) if isinstance(cleared, int) else None
        self._dropped = (int(dropped[0]), int(dropped[1])) if dropped else None

    def model_replied(self, payload: dict[str, Any]) -> None:
        usage = payload.get("usage")
        if not isinstance(usage, dict):
            return
        if isinstance(usage.get("context_window"), int):
            self._window = int(usage["context_window"])
        if not usage.get("estimated", True):
            self._reported_tokens = int(usage.get("prompt_tokens") or 0)
            self._counted_tokens = self._composed_tokens
        if isinstance(usage.get("first_call_prompt_tokens"), int):
            self._first_call_scale = measured_scale(
                int(usage["first_call_prompt_tokens"]), self._composed_tokens
            )

    def add_to_a_turn(self, event: Event) -> None:
        shown = {"seq": event.seq, "kind": event.kind, "payload": event.payload}
        if event.kind == UserMessage.__name__:
            self._turns.append(CountedTurn(shown))
        elif self._turns:
            self._turns[-1].add(shown)

    def state(self) -> HistoryState:
        return HistoryState(
            turns=[turn.counted() for turn in self._turns],
            cleared_through=self._cleared_through,
            dropped=self._dropped,
            reported_tokens=self._reported_tokens,
            counted_tokens=self._counted_tokens,
            window=self._window,
            first_call_scale=self._first_call_scale,
        )


_HISTORY_READS: dict[str, Callable[[TurnHistory, dict[str, Any]], None]] = {
    PromptComposed.__name__: TurnHistory.prompt_composed,
    TranscriptCompacted.__name__: TurnHistory.transcript_compacted,
    ModelReply.__name__: TurnHistory.model_replied,
}


def _history_after(history: TurnHistory, event: Event) -> TurnHistory:
    read = _HISTORY_READS.get(event.kind)
    if read is not None:
        read(history, _payload_of(event))
    if event.kind != PromptComposed.__name__:
        history.add_to_a_turn(event)
    return history


class FragmentCohort:
    def __init__(self) -> None:
        self._session_open: list[tuple[int, dict[str, Any]]] = []
        self._of_the_turn: list[tuple[int, dict[str, Any]]] = []

    def add(self, seq: int, fragment: dict[str, Any]) -> None:
        source = parse_prompt_source(str(fragment.get("source")))
        if source in SESSION_OPEN_SOURCES:
            self._session_open.append((seq, dict(fragment)))
        elif source in TURN_SCOPED_SOURCES:
            self._of_the_turn.append((seq, dict(fragment)))

    def end_the_turns_fragments(self) -> None:
        self._of_the_turn.clear()

    def fragments(self) -> list[tuple[int, dict[str, Any]]]:
        held = _newest_generation(self._session_open) + self._of_the_turn
        return sorted(held, key=lambda numbered: numbered[0])


def _generation(payload: dict[str, Any]) -> int:
    provenance = payload.get("provenance")
    raw = provenance.get("generation") if isinstance(provenance, dict) else None
    return int(raw) if isinstance(raw, int) else -1


def _newest_generation(
    entries: list[tuple[int, dict[str, Any]]],
) -> list[tuple[int, dict[str, Any]]]:
    newest: dict[str, int] = {}
    for _seq, payload in entries:
        source = str(payload.get("source", ""))
        newest[source] = max(newest.get(source, -1), _generation(payload))
    return [
        (seq, payload)
        for seq, payload in entries
        if _generation(payload) == newest[str(payload.get("source", ""))]
    ]


def _cohort_after(cohort: FragmentCohort, event: Event) -> FragmentCohort:
    if event.kind == PromptComposed.__name__:
        cohort.end_the_turns_fragments()
    else:
        cohort.add(event.seq, _payload_of(event))
    return cohort


def _settings_at_the_start(settings: dict[str, str], started: dict[str, Any]) -> dict[str, str]:
    baseline = started.get("baseline")
    date = baseline.get("date") if isinstance(baseline, dict) else None
    return {
        "per_turn": "",
        **settings,
        "driver": str(started.get("driver_model") or ""),
        "bundle": str(started.get("bundle") or ""),
        **({"date": str(date)} if date else {}),
        **{
            str(control): str(started.get(control) or default)
            for control, default in CONTROL_DEFAULTS.items()
        },
    }


def _settings_with_the_fragment(
    settings: dict[str, str], fragment: dict[str, Any]
) -> dict[str, str]:
    if parse_prompt_source(str(fragment.get("source", ""))) is not PromptSource.PER_TURN:
        return settings
    return {**settings, "per_turn": str(fragment.get("text", ""))}


def _settings_with_the_change(settings: dict[str, str], change: dict[str, Any]) -> dict[str, str]:
    return {**settings, str(change.get("field", "")): str(change.get("new", ""))}


_SETTINGS_READS: dict[str, Callable[[dict[str, str], dict[str, Any]], dict[str, str]]] = {
    SessionStarted.__name__: _settings_at_the_start,
    PromptFragment.__name__: _settings_with_the_fragment,
    SessionChanged.__name__: _settings_with_the_change,
}


def _settings_after(settings: dict[str, str], event: Event) -> dict[str, str]:
    return _SETTINGS_READS[event.kind](settings, _payload_of(event))


RESULTS: View[list[dict[str, Any]]] = View(
    ViewName(SessionViewName.RESULTS.value), list, list, on=ToolResult, fold=_append_payload
)
USER_TURNS: View[int] = View(
    ViewName(SessionViewName.USER_TURNS.value), int, int, on=UserMessage, fold=_count_live_message
)
USER_MESSAGES: View[list[dict[str, Any]]] = View(
    ViewName(SessionViewName.USER_MESSAGES.value), list, list, on=UserMessage, fold=_append_payload
)
RETURNED_TURNS: View[int] = kind_count(Returned, name=SessionViewName.RETURNED_TURNS)
FRAGMENT_COHORT: View[list[tuple[int, dict[str, Any]]]] = View(
    ViewName(SessionViewName.FRAGMENT_COHORT.value),
    FragmentCohort,
    FragmentCohort.fragments,
    on=(PromptFragment, PromptComposed),
    fold=_cohort_after,
)
SESSION_SETTINGS: View[dict[str, str]] = View(
    ViewName(SessionViewName.SESSION_SETTINGS.value),
    dict,
    dict,
    on=(SessionStarted, PromptFragment, SessionChanged),
    fold=_settings_after,
)
TURN_HISTORY: View[HistoryState] = View(
    ViewName(SessionViewName.TURN_HISTORY.value),
    TurnHistory,
    TurnHistory.state,
    on=(
        PromptComposed,
        UserMessage,
        ModelReply,
        ToolCall,
        ToolResult,
        HarnessToolCall,
        HarnessToolResult,
        FinalAnswer,
        Park,
        Returned,
        SessionChanged,
        BackgroundTaskEnded,
        TopologyRunEnded,
        TranscriptCompacted,
    ),
    fold=_history_after,
)
TURN_STATE: View[TurnState] = View(
    ViewName(SessionViewName.TURN_STATE.value),
    lambda: INITIAL_TURN_STATE,
    lambda state: state,
    on=(
        RunStarted,
        UserMessage,
        ProducerStarted,
        ProducerCompleted,
        ProducerFailed,
        ModelReply,
        ToolResult,
        Returned,
        SessionEnded,
    ),
    fold=advance,
)

SESSION_VIEWS: tuple[View[Any], ...] = (
    RESULTS,
    USER_TURNS,
    USER_MESSAGES,
    RETURNED_TURNS,
    FRAGMENT_COHORT,
    SESSION_SETTINGS,
    TURN_HISTORY,
    TURN_STATE,
)
```

2. **`tests/orchestration/session/test_session_views.py`**. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Each View of the session keeps its name, its flag, the events it listens to, and the value it
gives after each event of two committed records, which stand for earlier versions and are not
written again. A value is pinned by the hash of its JSON after every event."""

from __future__ import annotations

import hashlib
from pathlib import Path

import msgspec
import pytest

from substrate import (
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_STARTED,
    Event,
    read_record,
)
from topologies.session.prompt_assembly.model_prompt import TURN_EVENT_KINDS
from topologies.session.views.projections import SESSION_VIEWS
from topologies.session.views.projections import SessionViewName

ROOT = Path(__file__).resolve().parents[3]
SCRIPTED = ROOT / "harness/fixtures/golden_master/records/scripted-session/record"
PARKED = ROOT / "tests/orchestration/fixtures/parked_session.record"
VIEWS = {view.name: view for view in SESSION_VIEWS}

KINDS = {
    "results": {"ToolResult"},
    "user_turns": {"UserMessage"},
    "user_messages": {"UserMessage"},
    "returned_turns": {"Returned"},
    "fragment_cohort": {"PromptFragment", "PromptComposed"},
    "session_settings": {"SessionStarted", "PromptFragment", "SessionChanged"},
    "turn_history": TURN_EVENT_KINDS | {"PromptComposed"},
    "turn_state": {
        RUN_STARTED,
        PRODUCER_STARTED,
        PRODUCER_COMPLETED,
        PRODUCER_FAILED,
        "UserMessage",
        "ModelReply",
        "ToolResult",
        "Returned",
        "SessionEnded",
    },
}

SCRIPTED_VALUES = {
    "results": "af7998a786cf",
    "user_turns": "a754242a0041",
    "user_messages": "62f047443b46",
    "returned_turns": "c2de14f89365",
    "fragment_cohort": "94cbcce8e528",
    "session_settings": "c38165c1921d",
    "turn_history": "c23489b4d6c8",
    "turn_state": "be9ffcf2d453",
}
PARKED_VALUES = {
    "results": "80f1fc7c3bd1",
    "user_turns": "c37121f29806",
    "user_messages": "b60d5abd9f34",
    "returned_turns": "9661192ffc6c",
    "fragment_cohort": "10c6c1884fb1",
    "session_settings": "b02172cb1f4f",
    "turn_history": "3859582e8e2b",
    "turn_state": "01c0211f17f8",
}


def _values_after_each_event(name: str, record: Path) -> str:
    view = VIEWS[name].for_new_run()
    values = hashlib.sha256()
    for event in msgspec.convert(list(read_record(record, resolve_blobs=True)), list[Event]):
        if event.kind in view.kinds:
            view.update(event)
        values.update(msgspec.json.encode(view.value(), order="deterministic"))
    return values.hexdigest()[:12]


def test_the_session_declares_its_eight_views_in_order() -> None:
    assert [view.name for view in SESSION_VIEWS] == [name.value for name in SessionViewName]
    assert all(view.deterministic for view in SESSION_VIEWS)


@pytest.mark.parametrize("name", KINDS)
def test_a_view_listens_to_the_events_it_listened_to(name: str) -> None:
    assert VIEWS[name].kinds == KINDS[name]
    assert VIEWS[name].producers == frozenset()


@pytest.mark.parametrize(
    ("record", "values"), [(SCRIPTED, SCRIPTED_VALUES), (PARKED, PARKED_VALUES)]
)
@pytest.mark.parametrize("name", KINDS)
def test_a_view_gives_the_values_it_gave(name: str, record: Path, values: dict[str, str]) -> None:
    assert _values_after_each_event(name, record) == values[name]


@pytest.mark.parametrize("name", KINDS)
def test_a_value_already_read_does_not_change_with_the_next_event(name: str) -> None:
    view = VIEWS[name].for_new_run()
    read: list[tuple[object, bytes]] = []
    for event in msgspec.convert(list(read_record(SCRIPTED, resolve_blobs=True)), list[Event]):
        if event.kind in view.kinds:
            view.update(event)
            value = view.value()
            read.append((value, msgspec.json.encode(value)))
    assert read
    assert all(msgspec.json.encode(value) == as_read for value, as_read in read)
```

3. **`scripts/complexity_baseline.json`**, the entry goes:

```json
    {
      "path": "topologies/session/views/projections.py",
      "function": "TurnHistory.update",
      "complexity": 11
    },
```

4. The tests that built a View by its class.

**`tests/orchestration/bundles/test_bundle_style_stack.py`**. Old:

```python
from topologies.session.views.projections import FragmentCohort
```

New:

```python
from topologies.session.views.projections import FRAGMENT_COHORT
```

Old:

```python
    cohort = FragmentCohort()
```

New:

```python
    cohort = FRAGMENT_COHORT.for_new_run()
```

**`tests/orchestration/drivers/test_context_window.py`**. Old:

```python
from topologies.session.prompt_assembly.model_prompt import TURN_EVENT_KINDS
from topologies.session.views.projections import TurnHistory
```

New:

```python
from topologies.session.views.projections import TURN_HISTORY
```

Old:

```python
    view = TurnHistory(TURN_EVENT_KINDS)
```

New:

```python
    view = TURN_HISTORY.for_new_run()
```

**`tests/orchestration/prompts/test_harness_prompt_measured.py`**. Old:

```python
from topologies.session.views.projections import TurnHistory
```

New:

```python
from topologies.session.views.projections import TURN_HISTORY
```

Old:

```python
    view = TurnHistory(frozenset({"UserMessage", "ModelReply"}))
```

New:

```python
    view = TURN_HISTORY.for_new_run()
```

**`tests/orchestration/prompts/test_turn_counted_once.py`**, its docstring. Old:

```python
"""K357: the history view counts each event once.

`TurnHistory.update` re-rendered and re-counted the whole current turn on every event, so a turn
of n events was counted n times; since K352 each count is a tokenizer pass, and on a copy of an
11,882-envelope record it was 5.35 s of an 8.84 s resume (research
`RESEARCH-2026-11-18-bootstrap-time.md`). The view now adds each event's count as it arrives, and
`history_window.turn_cost` is the same sum.
"""
```

New:

```python
"""The history View counts each event once.

Each count is a pass of the tokenizer. A View that counted the whole turn again on every event would
count a turn of n events n times. It adds each event's count as the event arrives, and
`history_window.turn_cost` is the same sum.
"""
```

Old:

```python
from topologies.session.prompt_assembly.model_prompt import TURN_EVENT_KINDS
from topologies.session.views.projections import TurnHistory
```

New:

```python
from topologies.session.views.projections import TURN_HISTORY
from topologies.session.views.projections import HistoryState
```

Old:

```python
def _fold(turns: list[list[dict[str, Any]]]) -> TurnHistory:
    view = TurnHistory(TURN_EVENT_KINDS)
```

New:

```python
def _fold(turns: list[list[dict[str, Any]]]) -> HistoryState:
    view = TURN_HISTORY.for_new_run()
```

Old:

```python
            seq += 1
    return view
```

New:

```python
            seq += 1
    return view.value()
```

Old:

```python
    state = _fold(turns).value()
```

New:

```python
    state = _fold(turns)
```

**`tests/orchestration/session/test_defect_turn_state_view.py`**. Old:

```python
"""Defect: `TurnStateView` stays at TOOL after a tool completes or fails, while `advance` goes on to
MODEL_STEP."""
```

New:

```python
"""The `TURN_STATE` View goes on to MODEL_STEP after a tool completes or fails, as `advance` does,
because it listens to every event that moves the turn."""
```

Old:

```python
from topologies.session.views.projections import TurnStateView
```

New:

```python
from topologies.session.views.projections import TURN_STATE
```

Old:

```python
    view = TurnStateView()
```

New:

```python
    view = TURN_STATE.for_new_run()
```

5. **`WORKING_AGREEMENT.md`**, the row of the Views. Old:

```
| The session topology's Views: `HistoryState`, `LiveUserTurns`, `TurnHistory`, `FragmentCohort`, `SessionSettings`, `TurnStateView`, the eight declarations
```

New:

```
| The session topology's Views: `HistoryState`, the states `TurnHistory` and `FragmentCohort` that two of them fold, the eight declarations
```

### Content assertions

- `sh -c '! grep -nE "piece A|KindBuffer|KindCount|LiveUserTurns|TurnStateView|def update" topologies/session/views/projections.py'`
- `sh -c '! grep -n "views/projections" scripts/complexity_baseline.json'`
- `uv run --project . python -c 'from topologies.session.views import SESSION_VIEWS; assert len(SESSION_VIEWS) == 8 and all(view.fold is not None and view.on for view in SESSION_VIEWS)'`
- `git diff --exit-code -- tests/orchestration/fixtures harness/fixtures`

### Command exit codes

- `uv run --project . ruff check topologies/session/views tests/orchestration` returns 0
- `uv run --project . ruff format --check topologies/session/views tests/orchestration` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,FBT001,SLF001,RUF012,D100,D400 topologies/session/views/projections.py tests/orchestration/session/test_session_views.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/views/projections.py tests/orchestration/session/test_session_views.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session tests/orchestration/prompts tests/orchestration/drivers tests/orchestration/bundles tests/orchestration/skills tests/orchestration/language tests/orchestration/applications/test_golden_master.py tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

No record changes. The new test folds the 164 events of the scripted session and the 22 of the parked one through each View and compares the value after every event with today's. The pinned streams and the golden master compare whole runs, whose Triggers read these Views.

## rules

- 12: `kind_count` is substrate's. `kind_buffer` gives Structs; the readers of `RESULTS` and `USER_MESSAGES` take the recorded fields, so those two append the payload themselves.
- 13: what a kind of event does to the history or the settings is found in a table.
- 14: `TurnHistory.update` did five jobs; each has a method.
- 15: a `CountedTurn` is whole when it is built, and keeps its cost and its savings true. A count and a dict of settings keep nothing, so their folds are functions.

## done criteria

No View of the app is in the form pass 3 replaced.

## notes

The hashes are what the Views of `c8944615` gave for the two records. A probe folded each record event by event and printed them; they were typed in here. The records are named by card 446 as ones that are not written again.

The events of neither record hold `FinalAnswer`, `Park`, `HarnessToolCall`, `HarnessToolResult`, `SessionChanged`, `BackgroundTaskEnded`, `TopologyRunEnded` or a Producer's failure. `test_turn_counted_once.py` folds the harness's events and a change of setting, `test_settings_change.py` the settings, and `test_defect_turn_state_view.py` the failure. The test of the kinds holds the list whole.

`TURN_HISTORY` names the types of the events, and `TURN_EVENT_KINDS` in `model_prompt.py` names the same events as recorded, for the reader of a record. The test of the kinds holds the two equal.

`substrate` exports the other lifecycle events and not `ProducerStarted`, so it comes from `substrate.event`, which `docs/api.md` names and no contract forbids.

Only tests read the old classes by type; the search found no module of the app that does. `TurnHistory` and `FragmentCohort` stay as the states two of the Views fold.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module, its test, and the five tests that built its classes; one concept.
