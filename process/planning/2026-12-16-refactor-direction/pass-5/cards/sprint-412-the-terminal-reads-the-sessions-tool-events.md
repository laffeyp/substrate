---
id: 412
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 412 — the terminal reads the session's tool events

*Committed in substrate-ui.*

## scope

`command_line/chat_stream.py` compares the kind of a record line with the names of the session's own `ToolCall`, `ToolResult` and `FinalAnswer`, where it read three strings of the tool loop. `test_kind_names.py` names the tool loop no more.

## prerequisites

- 393 (the session declares the events, and leaves the test this card changes)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `command_line/chat_stream.py`
- `tests/orchestration/session/test_kind_names.py`, as card 393 leaves it
- `tests/orchestration/command_line/test_chat_loop.py`
- `topologies/session/events.py`, as card 393 leaves it
- `scripts/dead_code_baseline.json`, the entries of `kinds.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The three strings compared are `"ToolCall"`, `"ToolResult"` and `"FinalAnswer"`, as today.
- What the terminal prints does not change.

## artifact contract

### Files created

- none

### Files modified

- `command_line/chat_stream.py`
- `tests/orchestration/session/test_kind_names.py`
- one entry of `scripts/dead_code_baseline.json`, for a name this card takes the last use from

### Edits

**`command_line/chat_stream.py`**, lines 13–15 of `c8944615`. Old:

```python
from substrate import RUN_FINALISED
from substrate.topologies.tool_loop.events import FINAL_ANSWER, TOOL_CALL, TOOL_RESULT
from topologies.session.events import MODEL_REPLY
```

New:

```python
from substrate import RUN_FINALISED
from topologies.session.events import MODEL_REPLY, FinalAnswer, ToolCall, ToolResult
```

Line 29. Old:

```python
    elif kind == FINAL_ANSWER:
```

New:

```python
    elif kind == FinalAnswer.__name__:
```

Line 31. Old:

```python
    elif kind == TOOL_CALL:
```

New:

```python
    elif kind == ToolCall.__name__:
```

Line 36. Old:

```python
    elif kind == TOOL_RESULT:
```

New:

```python
    elif kind == ToolResult.__name__:
```

**`tests/orchestration/session/test_kind_names.py`**, the end of its docstring. Old:

```
is the three frozensets in `vocabulary/events.py`: each must enumerate exactly the Structs named
below, and `TOOL_RESULT` and its siblings in `app` must equal their Structs' names.
```

New:

```
is the three frozensets in `events.py`: each must enumerate exactly the Structs named below, and
`MODEL_REPLY` must equal its Struct's name.
```

Its imports. The line goes:

```python
from substrate.topologies.tool_loop.events import FINAL_ANSWER, TOOL_CALL, TOOL_RESULT
```

Lines 33–37 of `c8944615`. Old:

```python
def test_app_kind_strings_are_their_struct_names() -> None:
    assert s.MODEL_REPLY == s.ModelReply.__name__
    assert TOOL_CALL == ToolCall.__name__
    assert TOOL_RESULT == ToolResult.__name__
    assert FINAL_ANSWER == FinalAnswer.__name__
```

New:

```python
def test_the_kind_of_a_model_reply_is_its_struct_name() -> None:
    assert s.MODEL_REPLY == s.ModelReply.__name__
```

**`scripts/dead_code_baseline.json`**, one entry more. Old:

```
      "symbol": "BUNDLE_CHANGED",
      "note": "moved unchanged from substrate, where no dead-code check ran"
    },
```

New:

```
      "symbol": "BUNDLE_CHANGED",
      "note": "moved unchanged from substrate, where no dead-code check ran"
    },
    {
      "file": "topologies/session/session_vocabulary/kinds.py",
      "kind": "unused variable",
      "symbol": "FINAL_ANSWER",
      "note": "the reason a Park of an older record holds; test_session_vocabulary_constants.py pins it"
    },
```

### Content assertions

- `sh -c '! git grep -nE "substrate\.topologies\.tool_loop\.events" -- "*.py" ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`

### Command exit codes

- `uv run --project . ruff check command_line/chat_stream.py tests/orchestration/session/test_kind_names.py` returns 0
- `uv run --project . ruff format --check command_line/chat_stream.py tests/orchestration/session/test_kind_names.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check command_line/chat_stream.py tests/orchestration/session/test_kind_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session/test_kind_names.py tests/orchestration/command_line tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_chat_loop.py` draws a line of each kind, the three among them, and reads both outputs of the terminal.

## rules

- 11: a reader of a session's record depends on the session's events.
- 16: a kind is the name of its Struct; no second string stands beside it.

## done criteria

Nothing in the app reads a name from the tool loop's events.

## notes

Three assertions go (C12). They compared the strings at the path this card moves the app off with the names of the session's Structs. What they held stays held: `test_chat_loop.py` gives the terminal the words `"ToolCall"`, `"ToolResult"` and `"FinalAnswer"`, and `test_a_tool_event_of_an_old_record_reads_as_the_sessions_own`, from card 393, finds the first two by the Structs' names in an old record.

The gate counts a use by its name alone. `FINAL_ANSWER` in `chat_stream.py` was the tool loop's string, and it also kept `ParkReason.FINAL_ANSWER` of `kinds.py` from being reported, which no code of the app reads. The member stays, because older records hold its value, and the baseline holds it with that reason.

The rest of `chat_stream.py`, its imports inside functions and its wide `except` among it, is the work of `app-errors-and-commands`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files and a baseline entry, one concept.
