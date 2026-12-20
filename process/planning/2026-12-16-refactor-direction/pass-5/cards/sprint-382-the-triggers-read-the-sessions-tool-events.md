---
id: 382
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 382 — the Triggers read the session's tool events

## scope

`predicates.py` and `triggers/factories.py` take `ToolCallOrigin`, `ToolCall` and `ToolResult` from `topologies.session.events`.

## prerequisites

- 381 (gives the names there)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/predicates.py`
- `topologies/session/triggers/factories.py`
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

- `topologies/session/predicates.py`
- `topologies/session/triggers/factories.py`

### Edits

Line numbers are those of `c8944615`.

**`topologies/session/predicates.py`**, lines 10–12. Old:

```python
from substrate import Ctx
from substrate.topologies.tool_loop.events import ToolCallOrigin
from topologies.session.views.turn_state import Phase
```

New:

```python
from substrate import Ctx
from topologies.session.events import ToolCallOrigin
from topologies.session.views.turn_state import Phase
```

**`topologies/session/triggers/factories.py`**, lines 19–20. Old:

```python
from substrate.topologies.tool_loop.events import ToolCall, ToolResult
from topologies.session.language_analysis.producer import language_input
```

New:

```python
from topologies.session.language_analysis.producer import language_input
```

Lines 44–45. Old:

```python
from topologies.session.events import SessionEndRequested
from topologies.session.events import UserMessage
```

New:

```python
from topologies.session.events import SessionEndRequested
from topologies.session.events import ToolCall
from topologies.session.events import ToolResult
from topologies.session.events import UserMessage
```

### Content assertions

- `sh -c '! grep -n "tool_loop" topologies/session/predicates.py topologies/session/triggers/factories.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/predicates.py topologies/session/triggers/factories.py` returns 0
- `uv run --project . ruff format --check topologies/session/predicates.py topologies/session/triggers/factories.py` returns 0
- `uv run --project . mypy --follow-imports=silent topologies` returns 0
- `uv run --project . python -m pytest tests/orchestration/session/test_session_topology_order.py tests/orchestration/session/test_trigger_names.py tests/orchestration/session/test_session_topology_scripted_turns.py tests/orchestration/mcp_channel/test_mcp_channel.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_mcp_channel.py` shows that the result of an MCP call still starts no model step.

## rules

- 11: a Trigger of the session depends on the session's events alone.

## done criteria

Neither module names the tool loop.

## notes

The comment above `phase_is` in `predicates.py` is comment 30. The group `session-forms` answers it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
