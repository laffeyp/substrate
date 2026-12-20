---
id: 381
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 381 — the session names its tool events

## scope

`topologies/session/events.py` gives `ToolCall`, `ToolResult`, `ToolProgress`, `FinalAnswer` and `ToolCallOrigin` under its own path. They are still the classes of the tool loop. `test_kind_names.py` takes the four events from there.

## prerequisites

- 074 (the installed substrate has `ToolRunner` in the face of `substrate_tools`)
- 137 (the app's commit hook passes again on substrate's moved files)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments" and "Build and verification commands"
- `topologies/session/events.py`
- `tests/orchestration/session/test_kind_names.py`
- `../substrate/src/substrate/topologies/tool_loop/events.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each of the five names is the same object at both paths.
- `SESSION_KINDS`, `LEGACY_SESSION_KINDS` and `SESSION_EXTERNAL` hold what they held.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/events.py`
- `tests/orchestration/session/test_kind_names.py`

### Edits

This card is committed in substrate-ui. Its first step installs the substrate that stands beside it:

```
bash scripts/install-local-substrate.sh
```

Line numbers are those of `c8944615`.

**`topologies/session/events.py`**, line 12. Old:

```python
from substrate.topologies.tool_loop.events import FinalAnswer, ToolProgress
```

New:

```python
from substrate.topologies.tool_loop.events import (
    FinalAnswer,
    ToolCall,
    ToolCallOrigin,
    ToolProgress,
    ToolResult,
)
```

Lines 294–297, in `__all__`. Old:

```python
    "SessionChanged",
    "HarnessToolCall",
    "HarnessToolResult",
    "SessionWarning",
```

New:

```python
    "SessionChanged",
    "ToolCallOrigin",
    "ToolCall",
    "ToolResult",
    "ToolProgress",
    "FinalAnswer",
    "HarnessToolCall",
    "HarnessToolResult",
    "SessionWarning",
```

**`tests/orchestration/session/test_kind_names.py`**, lines 16–25. Old:

```python
from substrate.topologies.tool_loop.events import (
    FINAL_ANSWER,
    TOOL_CALL,
    TOOL_RESULT,
    FinalAnswer,
    ToolCall,
    ToolProgress,
    ToolResult,
)
from topologies.session import events as s
```

New:

```python
from substrate.topologies.tool_loop.events import FINAL_ANSWER, TOOL_CALL, TOOL_RESULT
from topologies.session import events as s
from topologies.session.events import FinalAnswer, ToolCall, ToolProgress, ToolResult
```

Lines 56–60. Old:

```python
        written = {
            event_type.__name__ for producer in session.producers for event_type in producer.emits
        }
        assert written - s.SESSION_KINDS == {ToolCall.__name__, ToolResult.__name__}
        assert ToolProgress in session.external
```

New:

```python
        written = {
            event_type.__name__ for producer in session.producers for event_type in producer.emits
        }
        tool_kinds = {ToolCall.__name__, ToolProgress.__name__, ToolResult.__name__}
        assert written <= s.SESSION_KINDS | tool_kinds
        assert {ToolCall.__name__, ToolResult.__name__} <= written
        assert ToolProgress in session.external
```

### Content assertions

- The five names are one object at both paths:

```
uv run --project . python -c '
from substrate.topologies.tool_loop import events as loop
from topologies.session import events as session
names = ("ToolCall", "ToolResult", "ToolProgress", "FinalAnswer", "ToolCallOrigin")
assert all(getattr(session, name) is getattr(loop, name) for name in names)
assert set(names) <= set(session.__all__)
'
```

- The runner is installed: `uv run --project . python -c 'from substrate_tools import ToolOutcome, ToolOutput, ToolRunner'`

### Command exit codes

- `uv run --project . ruff check topologies/session/events.py tests/orchestration/session/test_kind_names.py` returns 0
- `uv run --project . ruff format --check topologies/session/events.py tests/orchestration/session/test_kind_names.py` returns 0
- `uv run --project . mypy --follow-imports=silent topologies` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/events.py tests/orchestration/session/test_kind_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session/test_kind_names.py tests/orchestration/prompts/test_prompt_vocabulary.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: the five classes exist; nothing is written a second time while they have users at both paths.

## done criteria

Any module of the session can take the five names from `topologies.session.events`.

## notes

The Bus refuses an event that is not an instance of the class its Producer declares (`bus/resolution.py`, `_declared_version`). The modules that yield a `ToolCall` or a `ToolResult` and the one that declares them are four files, so the classes cannot change hands in one of them at a time. Cards 382 to 392 move every importer to this path while the class is still one, and card 393 then puts the declarations here.

mypy as `npm run build` runs it fails at `c8944615`, before any card: `launch/builders.py` imports `examples`, which has no `py.typed`. The command here checks every file of `topologies/` and passes over what they import.

The test's assertion holds before card 388, when the `tool` Producer declares `ToolResult` alone, and after it. Card 393 drops `tool_kinds`.

`FINAL_ANSWER`, `TOOL_CALL` and `TOOL_RESULT` stay at the path of the tool loop, because `command_line/chat_stream.py` reads them there; it is in the group `app-imports`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
