---
id: 383
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 383 — the Views read the session's tool events

## scope

`views/turn_state.py` and `views/projections.py` take `ToolResult` from `topologies.session.events`.

## prerequisites

- 381 (gives the name there)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/views/turn_state.py`
- `topologies/session/views/projections.py`
- `topologies/session/events.py`, as card 381 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No line changes but the imports.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/views/turn_state.py`
- `topologies/session/views/projections.py`

### Edits

Line numbers are those of `c8944615`.

**`topologies/session/views/turn_state.py`**, lines 17–22. Old:

```python
from substrate import PRODUCER_COMPLETED, PRODUCER_FAILED, PRODUCER_STARTED, RUN_STARTED
from substrate.topologies.tool_loop.events import ToolResult
from topologies.session.events import ModelReply
from topologies.session.events import Returned
from topologies.session.events import SessionEnded
from topologies.session.events import UserMessage
```

New:

```python
from substrate import PRODUCER_COMPLETED, PRODUCER_FAILED, PRODUCER_STARTED, RUN_STARTED
from topologies.session.events import ModelReply
from topologies.session.events import Returned
from topologies.session.events import SessionEnded
from topologies.session.events import ToolResult
from topologies.session.events import UserMessage
```

**`topologies/session/views/projections.py`**, lines 29–30. Old:

```python
from substrate.topologies.tool_loop.events import ToolResult
from topologies.session.events import ModelReply
```

New:

```python
from topologies.session.events import ModelReply
```

Lines 36–38. Old:

```python
from topologies.session.events import SessionStarted
from topologies.session.events import TranscriptCompacted
from topologies.session.events import UserMessage
```

New:

```python
from topologies.session.events import SessionStarted
from topologies.session.events import ToolResult
from topologies.session.events import TranscriptCompacted
from topologies.session.events import UserMessage
```

### Content assertions

- `sh -c '! grep -n "tool_loop" topologies/session/views/turn_state.py topologies/session/views/projections.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/views/turn_state.py topologies/session/views/projections.py` returns 0
- `uv run --project . ruff format --check topologies/session/views/turn_state.py topologies/session/views/projections.py` returns 0
- `uv run --project . mypy --follow-imports=silent topologies` returns 0
- `uv run --project . python -m pytest tests/orchestration/session/test_turn_state_advance.py tests/orchestration/session/test_defect_turn_state_view.py tests/orchestration/session/test_session_topology_order.py tests/orchestration/prompts/test_history_by_reference.py tests/orchestration/prompts/test_turn_counted_once.py tests/orchestration/drivers/test_context_window.py tests/orchestration/bundles/test_bundle_style_stack.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: a View of the session depends on the session's events alone.

## done criteria

Neither module names the tool loop.

## notes

Both modules compare the kind of an event with the name of the class, so the class they take it from has no other effect.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
