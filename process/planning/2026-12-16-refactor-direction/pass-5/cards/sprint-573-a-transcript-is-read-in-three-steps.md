---
id: 573
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 573 — a transcript is read in three steps

*Committed in substrate-ui.*

## scope

`claude_code_continuation` in `topologies/session/session_management/session_creation/claude_code_transcript.py`, one function of complexity 21, reads the lines, takes those after the last compaction, and turns each message into events. Each step is a function. The turns and the provenance it gives are those of today.

## prerequisites

- 553

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/session_management/session_creation/claude_code_transcript.py`
- `topologies/session/prompt_assembly/continued_session.py`, which reads what it gives
- `tests/orchestration/opening/test_claude_code_transcript.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A line that is no JSON, or no object, is passed over; its number still counts.
- Thinking, attachments and side chains give no event.
- The results of tools stand before the text of the message that carries them.
- The dict it gives keeps its keys: `continued_session.json` is written from it, and older ones are read by the same reader.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/session_management/session_creation/claude_code_transcript.py`
- `tests/orchestration/opening/test_claude_code_transcript.py`, two tests more
- `scripts/complexity_baseline.json`, one entry goes

### Edits

1. **`claude_code_transcript.py`**, the whole file below its two license lines. New:

```python
"""A Claude Code transcript read into the turns a new session continues."""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from topologies.session.events import HarnessToolCall
from topologies.session.events import HarnessToolResult
from topologies.session.events import ModelReply
from topologies.session.events import UserMessage

type NumberedEntry = tuple[int, dict[str, Any]]


def _entries(path: Path) -> Iterator[NumberedEntry]:
    with path.open(encoding="utf-8") as file:
        for number, line in enumerate(file, start=1):
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(entry, dict):
                yield number, entry


def _messages_since_compaction(path: Path) -> list[NumberedEntry]:
    messages: list[NumberedEntry] = []
    for number, entry in _entries(path):
        if entry.get("type") == "system" and entry.get("subtype") == "compact_boundary":
            messages = []
        elif entry.get("type") in ("user", "assistant") and not entry.get("isSidechain"):
            messages.append((number, entry))
    return messages


def _blocks(entry: dict[str, Any]) -> list[dict[str, Any]]:
    content = (entry.get("message") or {}).get("content")
    if isinstance(content, str):
        return [{"type": "text", "text": content}]
    return [block for block in content or [] if isinstance(block, dict)]


def _result_text(content: object) -> str:
    if isinstance(content, str):
        return content
    parts: list[str] = []
    for block in content if isinstance(content, list) else []:
        if isinstance(block, dict) and block.get("type") == "text":
            parts.append(str(block.get("text", "")))
        elif isinstance(block, dict) and block.get("type") == "image":
            parts.append("[image]")
    return "\n".join(parts)


def _event(event_type: type, **payload: object) -> dict[str, Any]:
    return {"kind": event_type.__name__, "payload": payload}


def _tool_results(blocks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        _event(
            HarnessToolResult,
            call_id=str(block.get("tool_use_id", "")),
            output=_result_text(block.get("content")),
            ok=not block.get("is_error"),
        )
        for block in blocks
        if block.get("type") == "tool_result"
    ]


def _model_events(blocks: list[dict[str, Any]]) -> Iterator[dict[str, Any]]:
    for block in blocks:
        if block.get("type") == "text" and block.get("text"):
            yield _event(ModelReply, text=str(block["text"]), stop_reason="end_turn")
        elif block.get("type") == "tool_use":
            yield _event(
                HarnessToolCall,
                call_id=str(block.get("id", "")),
                tool=str(block.get("name", "?")),
                args=block.get("input") or {},
            )


def claude_code_continuation(path: Path) -> dict[str, Any]:
    messages = _messages_since_compaction(path)
    events: list[dict[str, Any]] = []
    turn_index = 0
    for _, entry in messages:
        blocks = _blocks(entry)
        if entry["type"] == "assistant":
            events.extend(_model_events(blocks))
            continue
        events.extend(_tool_results(blocks))
        texts = [str(block.get("text", "")) for block in blocks if block.get("type") == "text"]
        if texts:
            events.append(_event(UserMessage, text="\n".join(texts), turn_index=turn_index))
            turn_index += 1
    if not turn_index:
        raise ValueError(f"{path} holds no message")
    summaries = (
        number
        for number, entry in messages
        if entry["type"] == "user" and entry.get("isCompactSummary")
    )
    return {
        "turns": events,
        "provenance": {
            "tool": "claude_code",
            "path": str(path),
            "summary_line": next(summaries, None),
            "messages": len(messages),
        },
    }
```

2. **`tests/orchestration/opening/test_claude_code_transcript.py`**, at the end of the file:

```python


def _transcript(tmp_path: Path, *lines: object) -> Path:
    path = tmp_path / "transcript.jsonl"
    written = [line if isinstance(line, str) else json.dumps(line) for line in lines]
    path.write_text("\n".join(written), encoding="utf-8")
    return path


def test_a_broken_line_is_passed_over_and_a_result_stands_before_the_text(tmp_path: Path) -> None:
    image_and_text = [{"type": "image"}, {"type": "text", "text": "one pixel"}]
    content = [
        {"type": "text", "text": "Look."},
        {"type": "tool_result", "tool_use_id": "t1", "content": image_and_text},
        "no block",
    ]
    path = _transcript(
        tmp_path, "{broken", "[1]", "", {"type": "user", "message": {"content": content}}
    )

    turns = claude_code_transcript.claude_code_continuation(path)["turns"]

    assert turns == [
        {
            "kind": "HarnessToolResult",
            "payload": {"call_id": "t1", "output": "[image]\none pixel", "ok": True},
        },
        {"kind": "UserMessage", "payload": {"text": "Look.", "turn_index": 0}},
    ]


def test_a_transcript_with_no_message_is_refused(tmp_path: Path) -> None:
    path = _transcript(tmp_path, {"type": "assistant", "message": {"content": "Alone."}})

    with pytest.raises(ValueError, match="holds no message"):
        claude_code_transcript.claude_code_continuation(path)
```

and in its imports. Old:

```python
from pathlib import Path

from topologies.session.session_management.session_creation import claude_code_transcript
```

New:

```python
from pathlib import Path

import pytest

from topologies.session.session_management.session_creation import claude_code_transcript
```

3. `uv run --project . python scripts/check_complexity.py --prune`. The entry of `claude_code_continuation` goes, and no other.

### Content assertions

- `sh -c '! grep -n "claude_code_transcript.py" scripts/complexity_baseline.json'`

### Command exit codes

- `uv run --project . ruff check topologies/session/session_management/session_creation tests/orchestration/opening` returns 0
- `uv run --project . ruff format --check topologies/session/session_management/session_creation tests/orchestration/opening` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806 topologies/session/session_management/session_creation/claude_code_transcript.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_management/session_creation/claude_code_transcript.py tests/orchestration/opening/test_claude_code_transcript.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/opening tests/test_continue_from_494.py tests/orchestration/prompts/test_continued_session_source.py tests/orchestration/prompts/test_continued_as_history.py tests/orchestration/session/test_session_continued.py -q -p no:cacheprovider` returns 0

## observation contract

`test_claude_code_transcript.py` reads a transcript two compactions deep, with thinking, attachments and a side chain. `test_continue_from_494.py` opens a session from one through the daemon.

## rules

- 14: reading, choosing and turning into events are three functions at one level each.
- 16: the kinds of the events are the names of their classes, and no word stands for them.

## done criteria

No function of the module is over the complexity limit.

## notes

An empty line is no JSON, so it is passed over with the broken ones. The summary is the first message of a person after the last compaction that is marked as one, as today.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module, its test and its baseline, one concept.
