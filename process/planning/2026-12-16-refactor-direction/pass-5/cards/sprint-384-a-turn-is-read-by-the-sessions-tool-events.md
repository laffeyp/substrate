---
id: 384
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 384 — a turn is read by the session's tool events

## scope

`prompt_assembly/model_prompt.py` and `session_records/session_record.py`, the two readers of a turn, take `ToolCall`, `ToolResult` and `FinalAnswer` from `topologies.session.events`.

## prerequisites

- 381 (gives the names there)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/prompt_assembly/model_prompt.py`
- `topologies/session/session_records/session_record.py`
- `topologies/session/events.py`, as card 381 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No line changes but the imports.
- A `FinalAnswer` of an old record is still read as its turn's last reply.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/prompt_assembly/model_prompt.py`
- `topologies/session/session_records/session_record.py`

### Edits

Line numbers are those of `c8944615`.

**`topologies/session/prompt_assembly/model_prompt.py`**, lines 16–17. Old:

```python
from substrate.topologies.tool_loop.events import FinalAnswer, ToolCall, ToolResult
from topologies.session.prompt_assembly.guidance_bundles.bundles import LEGACY_BUNDLE_NAMES
```

New:

```python
from topologies.session.prompt_assembly.guidance_bundles.bundles import LEGACY_BUNDLE_NAMES
```

Lines 21–30. Old:

```python
from topologies.session.events import BackgroundTaskEnded
from topologies.session.events import HarnessToolCall
from topologies.session.events import HarnessToolResult
from topologies.session.events import ModelReply
from topologies.session.events import Park
from topologies.session.events import Returned
from topologies.session.events import SessionChanged
from topologies.session.events import TopologyRunEnded
from topologies.session.events import TranscriptCompacted
from topologies.session.events import UserMessage
```

New:

```python
from topologies.session.events import BackgroundTaskEnded
from topologies.session.events import FinalAnswer
from topologies.session.events import HarnessToolCall
from topologies.session.events import HarnessToolResult
from topologies.session.events import ModelReply
from topologies.session.events import Park
from topologies.session.events import Returned
from topologies.session.events import SessionChanged
from topologies.session.events import ToolCall
from topologies.session.events import ToolResult
from topologies.session.events import TopologyRunEnded
from topologies.session.events import TranscriptCompacted
from topologies.session.events import UserMessage
```

**`topologies/session/session_records/session_record.py`**, lines 15–17. Old:

```python
from substrate import Record, resolve_blob_payload
from substrate.topologies.tool_loop.events import FinalAnswer
from topologies.session.events import ModelReply
```

New:

```python
from substrate import Record, resolve_blob_payload
from topologies.session.events import FinalAnswer
from topologies.session.events import ModelReply
```

### Content assertions

- `sh -c '! grep -n "tool_loop" topologies/session/prompt_assembly/model_prompt.py topologies/session/session_records/session_record.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/prompt_assembly/model_prompt.py topologies/session/session_records/session_record.py` returns 0
- `uv run --project . ruff format --check topologies/session/prompt_assembly/model_prompt.py topologies/session/session_records/session_record.py` returns 0
- `uv run --project . mypy --follow-imports=silent topologies` returns 0
- `uv run --project . python -m pytest tests/orchestration/session/test_session_record_turns.py tests/orchestration/session/test_record_shapes_both_read.py tests/orchestration/session/test_harness_tool_calls.py tests/orchestration/prompts/test_prompt_window.py tests/orchestration/prompts/test_transcript_final_once.py tests/orchestration/prompts/test_compaction_clearing.py tests/orchestration/prompts/test_history_by_reference.py tests/orchestration/prompts/test_old_continuation_as_history.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_record_shapes_both_read.py` reads the old and the new shape of a record.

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
