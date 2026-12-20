---
id: 386
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 386 — an MCP call is the session's own ToolCall

## scope

`model_drivers/response_execution.py`, which records an MCP call, and `build_and_review_runs/run_table.py`, which finds a call on the record, take `ToolCall` and `ToolCallOrigin` from `topologies.session.events`.

## prerequisites

- 381 (gives the names there)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/model_drivers/response_execution.py`
- `topologies/session/build_and_review_runs/run_table.py`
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

- `topologies/session/model_drivers/response_execution.py`
- `topologies/session/build_and_review_runs/run_table.py`

### Edits

Line numbers are those of `c8944615`.

**`topologies/session/model_drivers/response_execution.py`**, lines 34–35. Old:

```python
from substrate.topologies.tool_loop.events import ToolCall, ToolCallOrigin
from substrate.tools.tool import Tool
```

New:

```python
from substrate.tools.tool import Tool
```

Lines 41–43. Old:

```python
from topologies.session.events import ModelReplyFragment
from topologies.session.events import ModelThinking
from topologies.session.session_vocabulary.kinds import ToolMode
```

New:

```python
from topologies.session.events import ModelReplyFragment
from topologies.session.events import ModelThinking
from topologies.session.events import ToolCall
from topologies.session.events import ToolCallOrigin
from topologies.session.session_vocabulary.kinds import ToolMode
```

**`topologies/session/build_and_review_runs/run_table.py`**, lines 29–31. Old:

```python
from substrate import Runtime, Topology, describe_error, read_record, replay
from substrate.topologies.tool_loop.events import ToolCall
from substrate.tools.tool import ToolContext
```

New:

```python
from substrate import Runtime, Topology, describe_error, read_record, replay
from substrate.tools.tool import ToolContext
```

Lines 41–42. Old:

```python
from topologies.session.events import SessionEndRequested
from topologies.session.events import TopologyRunEnded
```

New:

```python
from topologies.session.events import SessionEndRequested
from topologies.session.events import ToolCall
from topologies.session.events import TopologyRunEnded
```

### Content assertions

- `sh -c '! grep -n "tool_loop" topologies/session/model_drivers/response_execution.py topologies/session/build_and_review_runs/run_table.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/model_drivers/response_execution.py topologies/session/build_and_review_runs/run_table.py` returns 0
- `uv run --project . ruff format --check topologies/session/model_drivers/response_execution.py topologies/session/build_and_review_runs/run_table.py` returns 0
- `uv run --project . mypy --follow-imports=silent topologies` returns 0
- `uv run --project . python -m pytest tests/orchestration/mcp_channel/test_mcp_channel.py tests/orchestration/session/test_harness_calls_recorded.py tests/orchestration/session/test_respond_streaming_frames.py tests/orchestration/session/test_model_thinking.py tests/orchestration/session_runs/test_callers_hold.py tests/orchestration/session_runs/test_run_table_ownership.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_mcp_channel.py` runs a harness that calls `write_file` over MCP and reads the call from the record.

## rules

- 11: the session's drivers and its runs depend on the session's events alone.

## done criteria

Neither module names the tool loop.

## notes

`substrate.tools.tool`, `substrate.tools.tool_arguments` and the paths under `substrate.models` stay: they are re-exports, and the group `app-imports` rewrites them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
