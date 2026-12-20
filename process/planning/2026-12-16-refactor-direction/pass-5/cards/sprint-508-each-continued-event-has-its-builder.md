---
id: 508
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 508 — each event of a continued conversation has its builder

*Committed in substrate-ui.*

## scope

In `prompt_assembly/continued_session.py` a table gives each kind of a continued turn the function that builds its event, in place of a chain of tests on the kind. The docstrings of that module and of `resource_names.py` tell no history.

## prerequisites

- 384 (leaves `group_by_turn` where this module finds it)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/prompt_assembly/continued_session.py`, `resource_names.py`
- `topologies/session/events.py`, the four events
- `tests/orchestration/prompts/test_continued_as_history.py`, `test_old_continuation_as_history.py`, `test_continued_session_source.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The events, their order and their numbers, -N to -1, stay. What stands before the first message is left out, and so is a kind that is none of the four.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/prompt_assembly/continued_session.py`
- `topologies/session/prompt_assembly/resource_names.py`, its docstring

### Edits

1. **`topologies/session/prompt_assembly/continued_session.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The turns of an earlier session as the events of the one that continues it.

They are numbered -N to -1 and marked `continued`, so that no Trigger acts on them.
`continued_turns` groups them by turn for the history window, with sequence numbers below zero.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from msgspec.structs import asdict

from topologies.session.events import HarnessToolCall
from topologies.session.events import HarnessToolResult
from topologies.session.events import ModelReply
from topologies.session.events import UserMessage
from topologies.session.prompt_assembly.model_prompt import group_by_turn
from topologies.session.session_vocabulary.kinds import CONTINUED_SLASH_SOURCE

type ContinuedEvent = UserMessage | ModelReply | HarnessToolCall | HarnessToolResult


def _message(payload: dict[str, Any], turn_index: int, _tool: str) -> UserMessage:
    text = str(payload.get("text", ""))
    return UserMessage(
        text=text,
        turn_index=turn_index,
        assembled_prompt=text,
        slash_source=CONTINUED_SLASH_SOURCE,
    )


def _reply(payload: dict[str, Any], turn_index: int, tool: str) -> ModelReply:
    return ModelReply(
        text=str(payload.get("text", "")),
        stop_reason=str(payload.get("stop_reason", "end_turn")),
        usage={
            "model": tool,
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "wall_ms": 0,
            "estimated": True,
        },
        turn_index=turn_index,
        step=0,
    )


def _tool_call(payload: dict[str, Any], turn_index: int, _tool: str) -> HarnessToolCall:
    return HarnessToolCall(
        call_id=str(payload.get("call_id", "")),
        tool=str(payload.get("tool", "?")),
        args=dict(payload.get("args") or {}),
        step=0,
        turn_index=turn_index,
    )


def _tool_result(payload: dict[str, Any], _turn_index: int, _tool: str) -> HarnessToolResult:
    return HarnessToolResult(
        call_id=str(payload.get("call_id", "")),
        ok=bool(payload.get("ok", True)),
        output=str(payload.get("output", "")),
    )


_BUILDERS: dict[str, Callable[[dict[str, Any], int, str], ContinuedEvent]] = {
    UserMessage.__name__: _message,
    ModelReply.__name__: _reply,
    HarnessToolCall.__name__: _tool_call,
    HarnessToolResult.__name__: _tool_result,
}


def continued_session_events(continued: dict[str, Any]) -> list[ContinuedEvent]:
    recorded = [event for event in continued.get("turns") or [] if isinstance(event, dict)]
    tool = str((continued.get("provenance") or {}).get("tool", "continued"))
    messages = sum(1 for event in recorded if event.get("kind") == UserMessage.__name__)
    turn_index = before_the_first = -messages - 1
    events: list[ContinuedEvent] = []
    for event in recorded:
        kind = str(event.get("kind"))
        if kind == UserMessage.__name__:
            turn_index += 1
        if kind in _BUILDERS and turn_index > before_the_first:
            events.append(_BUILDERS[kind](event.get("payload") or {}, turn_index, tool))
    return events


def continued_turns(continued: dict[str, Any] | None) -> list[list[dict[str, Any]]]:
    if not continued:
        return []
    events = continued_session_events(continued)
    return group_by_turn(
        [
            {"seq": place - len(events), "kind": type(event).__name__, "payload": asdict(event)}
            for place, event in enumerate(events)
        ]
    )


__all__ = ["continued_session_events", "continued_turns"]
```

2. **`topologies/session/prompt_assembly/resource_names.py`**, lines 1–6. Old:

```python
"""Names that become one path component.

A bundle name or a role name is joined onto a directory (`<bundles_root>/<name>/`,
`<prompts>/<role>.md`). Each must name one entry in that directory: a name with a separator or a
`..` would reach outside it ( F110: `PATCH /api/session {bundle: "../x"}`).
"""
```

New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Refuses a name of a bundle, a role or a skill that would reach outside the folder it is looked up
in: each must name one entry there, so it holds no separator and no `..`."""
```

### Content assertions

- `sh -c '! grep -nE "K[0-9]{3}|F110" topologies/session/prompt_assembly/continued_session.py topologies/session/prompt_assembly/resource_names.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/prompt_assembly` returns 0
- `uv run --project . ruff format --check topologies/session/prompt_assembly` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,E722,BLE001,S110,B904 topologies/session/prompt_assembly/continued_session.py topologies/session/prompt_assembly/resource_names.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/prompt_assembly/continued_session.py topologies/session/prompt_assembly/resource_names.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/prompts/test_continued_as_history.py tests/orchestration/prompts/test_old_continuation_as_history.py tests/orchestration/prompts/test_continued_session_source.py tests/orchestration/session/test_session_continued.py tests/test_continue_from_494.py tests/orchestration/bundles/test_bundles.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_continue_from_494.py` opens a session from the transcript of another program.

## rules

- 8 and 9: the docstrings say what is there, and `asdict` is imported at the top.
- 13: one builder for each kind is Strategy, a table of functions.

## done criteria

A kind that a continued conversation may hold is one line of the table.

## notes

`args` stays a key of the recorded event, which the file does not name.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
