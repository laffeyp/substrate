---
id: 464
status: pending
phase: 5
pass_kind: finish
---

# Sprint 464 — each event that moves a turn has its step

*Committed in substrate-ui.*

## scope

`advance` in `views/turn_state.py` finds what an event does to the turn in a table by the event's kind. It was a chain of nine tests. `_subject_kind` takes a payload, not `Any`.

## prerequisites

- 383 (changes the imports of `turn_state.py`)
- 463 (the View that folds `advance`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/views/turn_state.py`, as card 383 leaves it
- `tests/orchestration/session/test_turn_state_advance.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `advance(state, event)`, `INITIAL_TURN_STATE`, `Phase` and `TurnState` keep their names and what they give.
- An event of any other kind leaves the state as it is.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/views/turn_state.py`

### Edits

**`topologies/session/views/turn_state.py`**, its imports. Old:

```python
from enum import Enum, auto
from typing import TYPE_CHECKING, Any

from msgspec import Struct
```

New:

```python
from collections.abc import Callable
from enum import Enum, auto
from typing import TYPE_CHECKING, Any

from msgspec import Struct
from msgspec.structs import replace
```

Its last part, from `def _subject_kind` to the end of the file. New:

```python
def _subject_kind(payload: dict[str, Any]) -> str:
    producer = payload.get("producer")
    return str(producer.get("kind", "")) if isinstance(producer, dict) else ""


def _start_the_session(_state: TurnState, _payload: dict[str, Any]) -> TurnState:
    return INITIAL_TURN_STATE


def _open_the_turn(state: TurnState, payload: dict[str, Any]) -> TurnState:
    return TurnState(Phase.TURN_OPEN, int(payload.get("turn_index", state.turn_index)))


def _enter_the_producers_phase(state: TurnState, payload: dict[str, Any]) -> TurnState:
    return replace(state, phase=_PHASE_BY_PRODUCER.get(_subject_kind(payload), state.phase))


def _leave_the_tool(state: TurnState, payload: dict[str, Any]) -> TurnState:
    if state.phase is Phase.TOOL and _subject_kind(payload) == SessionProducerKind.TOOL:
        return replace(state, phase=Phase.MODEL_STEP)
    return state


def _note_the_replys_place(state: TurnState, payload: dict[str, Any]) -> TurnState:
    return replace(
        state,
        turn_index=int(payload.get("turn_index", state.turn_index)),
        step=int(payload.get("step", state.step)),
    )


def _note_the_results_step(state: TurnState, payload: dict[str, Any]) -> TurnState:
    return replace(state, step=int(payload.get("step", state.step)))


def _return_the_turn(state: TurnState, _payload: dict[str, Any]) -> TurnState:
    return replace(state, phase=Phase.RETURN)


def _end_the_session(state: TurnState, _payload: dict[str, Any]) -> TurnState:
    return replace(state, phase=Phase.END)


_STEP_BY_KIND: dict[str, Callable[[TurnState, dict[str, Any]], TurnState]] = {
    RUN_STARTED: _start_the_session,
    UserMessage.__name__: _open_the_turn,
    PRODUCER_STARTED: _enter_the_producers_phase,
    PRODUCER_COMPLETED: _leave_the_tool,
    PRODUCER_FAILED: _leave_the_tool,
    ModelReply.__name__: _note_the_replys_place,
    ToolResult.__name__: _note_the_results_step,
    Returned.__name__: _return_the_turn,
    SessionEnded.__name__: _end_the_session,
}


def advance(state: TurnState, event: Event) -> TurnState:
    step = _STEP_BY_KIND.get(event.kind)
    if step is None:
        return state
    return step(state, event.payload if isinstance(event.payload, dict) else {})
```

### Content assertions

- `sh -c '! grep -nE "payload: Any|if kind" topologies/session/views/turn_state.py'`
- The View listens to the events the table holds:

```
uv run --project . python -c '
from substrate import Event
from topologies.session.session_vocabulary.kinds import SessionProducerKind
from topologies.session.views import TURN_STATE, Phase, TurnState
from topologies.session.views.turn_state import advance
given = {"producer": {"kind": SessionProducerKind.TOOL.value}, "turn_index": 9, "step": 9}
def moves(kind):
    event = Event(seq=0, kind=kind, schema="", producer=None, t=0.0, payload=given)
    return any(advance(state, event) != state for state in (TurnState(Phase.TOOL, 1, 1), TurnState(Phase.LANGUAGE, 1, 1)))
assert all(moves(kind) for kind in TURN_STATE.kinds)
assert not moves("PromptComposed")
'
```

### Command exit codes

- `uv run --project . ruff check topologies/session/views` returns 0
- `uv run --project . ruff format --check topologies/session/views` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,FBT001,SLF001,D100,D400 topologies/session/views` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/views/turn_state.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session/test_turn_state_advance.py tests/orchestration/session/test_defect_turn_state_view.py tests/orchestration/session/test_session_views.py tests/orchestration/session/test_session_topology_scripted_turns.py tests/orchestration/session/test_turn_failure_state.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_turn_state_advance.py` folds two committed records and a table of single events, and `test_session_views.py` compares the state after every event of two more.

## rules

- 13: what each kind does is found in a table of functions.
- 14: each step moves the turn in one way, and its name says which.

## done criteria

The module breaks no code of the standard.

## notes

`INITIAL_TURN_STATE` is the state a `RunStarted` gave before: the phase `SESSION_PROMPT`, turn 0, step 0. The table gives it the name it has.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
