---
id: 385
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 385 — a slice and a handoff are read by the session's tool events

## scope

`session_records/context_slice.py` and `session_records/handoff_measure.py` take `FinalAnswer` and `ToolCall` from `topologies.session.events`.

## prerequisites

- 381 (gives the names there)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/session_records/context_slice.py`
- `topologies/session/session_records/handoff_measure.py`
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

- `topologies/session/session_records/context_slice.py`
- `topologies/session/session_records/handoff_measure.py`

### Edits

Line numbers are those of `c8944615`.

**`topologies/session/session_records/context_slice.py`**, lines 12–14. Old:

```python
from substrate import read_record
from substrate.topologies.tool_loop.events import FinalAnswer
from topologies.session.session_records.session_record import is_final_reply
```

New:

```python
from substrate import read_record
from topologies.session.events import FinalAnswer
from topologies.session.session_records.session_record import is_final_reply
```

**`topologies/session/session_records/handoff_measure.py`**, lines 11–14. Old:

```python
from substrate.topologies.tool_loop.events import ToolCall
from topologies.session.events import SessionChanged
from topologies.session.events import SessionStarted
from topologies.session.events import UserMessage
```

New:

```python
from topologies.session.events import SessionChanged
from topologies.session.events import SessionStarted
from topologies.session.events import ToolCall
from topologies.session.events import UserMessage
```

### Content assertions

- `sh -c '! grep -n "tool_loop" topologies/session/session_records/context_slice.py topologies/session/session_records/handoff_measure.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/session_records/context_slice.py topologies/session/session_records/handoff_measure.py` returns 0
- `uv run --project . ruff format --check topologies/session/session_records/context_slice.py topologies/session/session_records/handoff_measure.py` returns 0
- `uv run --project . mypy --follow-imports=silent topologies` returns 0
- `uv run --project . python -m pytest tests/orchestration/delegation/test_delegate_context_slice.py tests/orchestration/prompts/test_prompt_fragment_parent_context.py tests/orchestration/session/test_session_producers.py tests/orchestration/session/test_handoff_control.py tests/orchestration/command_line/test_handoff_verb.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_the_parent_slice_takes_v03_replies_for_final_answer` in `test_session_producers.py` asks for the kind `FinalAnswer` by name.

## rules

- 11: a reader of the session's record depends on the session's events alone.

## done criteria

Neither module names the tool loop.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
