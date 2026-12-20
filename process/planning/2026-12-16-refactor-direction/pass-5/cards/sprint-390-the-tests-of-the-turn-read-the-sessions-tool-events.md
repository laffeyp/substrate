---
id: 390
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 390 — the tests of the turn read the session's tool events

## scope

`test_turn_state_advance.py` and `test_defect_turn_state_view.py` take `ToolCall` and `ToolResult` from `topologies.session.events`.

## prerequisites

- 383 (the Views take the class there)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/orchestration/session/test_turn_state_advance.py`
- `tests/orchestration/session/test_defect_turn_state_view.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test and no assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/orchestration/session/test_turn_state_advance.py`
- `tests/orchestration/session/test_defect_turn_state_view.py`

### Edits

Line numbers are those of `c8944615`.

**`tests/orchestration/session/test_turn_state_advance.py`**, lines 53–58. Old:

```python
from topologies.session.events import ModelReply
from topologies.session.events import Returned
from topologies.session.events import SessionEnded
from topologies.session.events import UserMessage
from topologies.session.session_vocabulary.kinds import SessionProducerKind
from substrate.topologies.tool_loop.events import ToolCall, ToolResult
```

New:

```python
from topologies.session.events import ModelReply
from topologies.session.events import Returned
from topologies.session.events import SessionEnded
from topologies.session.events import ToolCall
from topologies.session.events import ToolResult
from topologies.session.events import UserMessage
from topologies.session.session_vocabulary.kinds import SessionProducerKind
```

**`tests/orchestration/session/test_defect_turn_state_view.py`**, lines 17–19. Old:

```python
from topologies.session.events import UserMessage
from topologies.session.session_vocabulary.kinds import SessionProducerKind
from substrate.topologies.tool_loop.events import ToolResult
```

New:

```python
from topologies.session.events import ToolResult
from topologies.session.events import UserMessage
from topologies.session.session_vocabulary.kinds import SessionProducerKind
```

### Content assertions

- `sh -c '! grep -n "tool_loop" tests/orchestration/session/test_turn_state_advance.py tests/orchestration/session/test_defect_turn_state_view.py'`

### Command exit codes

- `uv run --project . ruff check tests/orchestration/session/test_turn_state_advance.py tests/orchestration/session/test_defect_turn_state_view.py` returns 0
- `uv run --project . ruff format --check tests/orchestration/session/test_turn_state_advance.py tests/orchestration/session/test_defect_turn_state_view.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session/test_turn_state_advance.py tests/orchestration/session/test_defect_turn_state_view.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 21: a test uses what the code it tests uses.

## done criteria

Neither test names the tool loop.

## notes

The rest of these tests, their docstrings among it, is the work of the group `app-tests-session`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
