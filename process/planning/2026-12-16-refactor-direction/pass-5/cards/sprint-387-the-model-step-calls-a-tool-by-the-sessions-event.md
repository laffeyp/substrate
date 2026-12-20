---
id: 387
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 387 — the model step calls a tool by the session's event

## scope

`producers/model_step.py`, which yields a `ToolCall` for a scripted or a native reply, takes the class from `topologies.session.events`.

## prerequisites

- 381 (gives the name there)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/producers/model_step.py`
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

- `topologies/session/producers/model_step.py`

### Edits

Line numbers are those of `c8944615`.

**`topologies/session/producers/model_step.py`**, lines 20–22. Old:

```python
from substrate.models.token_count import count_tokens
from substrate.topologies.tool_loop.events import ToolCall
from substrate.tools.tool import Tool
```

New:

```python
from substrate.models.token_count import count_tokens
from substrate.tools.tool import Tool
```

Lines 39–40. Old:

```python
from topologies.session.events import PromptComposed
from topologies.session.events import TopologyRunEnded
```

New:

```python
from topologies.session.events import PromptComposed
from topologies.session.events import ToolCall
from topologies.session.events import TopologyRunEnded
```

### Content assertions

- `sh -c '! grep -n "tool_loop" topologies/session/producers/model_step.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/producers/model_step.py` returns 0
- `uv run --project . ruff format --check topologies/session/producers/model_step.py` returns 0
- `uv run --project . mypy --follow-imports=silent topologies` returns 0
- `uv run --project . python -m pytest tests/orchestration/session/test_session_topology_scripted_turns.py tests/orchestration/session/test_native_streaming_frames.py tests/orchestration/session/test_session_topology_failure_modes.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: a Producer of the session depends on the session's events alone.

## done criteria

The module does not name the tool loop.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
