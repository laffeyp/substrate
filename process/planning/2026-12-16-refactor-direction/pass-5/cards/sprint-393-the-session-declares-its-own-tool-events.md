---
id: 393
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 393 — the session declares its own tool events

## scope

`topologies/session/events.py` declares `ToolCallOrigin`, `ToolCall`, `ToolResult`, `ToolProgress` and `FinalAnswer` itself, with the names, fields and defaults they have. The four events join `SESSION_KINDS`. After this card nothing in `topologies/` imports the tool loop. A test reads an old record by the session's own classes.

## prerequisites

- 381 (the module gives the names, and its test takes them there)
- 382–388, 390–392 (every importer of the app but `command_line/chat_stream.py` takes the classes from this module)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `topologies/session/events.py`, as card 381 leaves it
- `tests/orchestration/session/test_kind_names.py`, as card 381 leaves it
- `../substrate/src/substrate/topologies/tool_loop/events.py`
- `scripts/baselines/names.json` and `scripts/dead_code_baseline.json`, the entries of `events.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each class has the fields of the tool loop's, in their order, with their defaults.
- `LEGACY_SESSION_KINDS` and `SESSION_EXTERNAL` hold the names they held.
- No committed record and no generated file changes.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/events.py`
- `tests/orchestration/session/test_kind_names.py`
- one entry of `scripts/baselines/names.json` and one of `scripts/dead_code_baseline.json`, for two fields that come into the module

### Edits

**`topologies/session/events.py`**, its imports. Old:

```python
from typing import Any, Final

from msgspec import Struct

from substrate import ProducerCancelled, ProducerCompleted, ProducerFailed, RunStarted
from substrate.topologies.tool_loop.events import (
    FinalAnswer,
    ToolCall,
    ToolCallOrigin,
    ToolProgress,
    ToolResult,
)
from topologies.session.language_analysis.text_measurement.drift import Direction
```

New:

```python
from enum import StrEnum
from typing import Any, Final

from msgspec import Struct

from substrate import ProducerCancelled, ProducerCompleted, ProducerFailed, RunStarted
from topologies.session.language_analysis.text_measurement.drift import Direction
```

Between `SessionChanged` and `HarnessToolCall`. Old:

```python
class SessionChanged(Struct, frozen=True):
    field: str
    old: str
    new: str


class HarnessToolCall(Struct, frozen=True):
```

New:

```python
class SessionChanged(Struct, frozen=True):
    field: str
    old: str
    new: str


class ToolCallOrigin(StrEnum):
    REPLY = "reply"
    MCP = "mcp"


class ToolCall(Struct, frozen=True):
    call_id: str
    tool: str
    args: list[Any]
    step: int
    origin: str = ToolCallOrigin.REPLY


class ToolResult(Struct, frozen=True):
    call_id: str
    tool: str
    output: Any
    step: int
    ok: bool = True
    error: str = ""
    origin: str = ToolCallOrigin.REPLY


class ToolProgress(Struct, frozen=True):
    call_id: str
    tool: str
    step: int
    chunk: str
    offset: int
    eof: bool = False


class FinalAnswer(Struct, frozen=True):
    text: str
    steps: int


class HarnessToolCall(Struct, frozen=True):
```

In `SESSION_KINDS`. Old:

```python
            InterruptRequested,
            SessionChanged,
            HarnessToolCall,
            HarnessToolResult,
            FileWritten,
```

New:

```python
            InterruptRequested,
            SessionChanged,
            ToolCall,
            ToolResult,
            ToolProgress,
            FinalAnswer,
            HarnessToolCall,
            HarnessToolResult,
            FileWritten,
```

**`tests/orchestration/session/test_kind_names.py`**, its imports. Old:

```python
import warnings
from pathlib import Path

from substrate_boundary import DeterministicResponder, RunSpec, session_topology
from substrate.topologies.tool_loop.events import FINAL_ANSWER, TOOL_CALL, TOOL_RESULT
from topologies.session import events as s
from topologies.session.events import FinalAnswer, ToolCall, ToolProgress, ToolResult
```

New:

```python
import warnings
from pathlib import Path

import msgspec
import pytest

from substrate import read_record
from substrate_boundary import DeterministicResponder, RunSpec, session_topology
from substrate.topologies.tool_loop.events import FINAL_ANSWER, TOOL_CALL, TOOL_RESULT
from topologies.session import events as s
from topologies.session.events import FinalAnswer, ToolCall, ToolProgress, ToolResult

_OLD_RECORD = (
    Path(__file__).resolve().parents[3]
    / "harness/fixtures/golden_master/records/scripted-session/record"
)
```

Its last lines. Old:

```python
        tool_kinds = {ToolCall.__name__, ToolProgress.__name__, ToolResult.__name__}
        assert written <= s.SESSION_KINDS | tool_kinds
        assert {ToolCall.__name__, ToolResult.__name__} <= written
        assert ToolProgress in session.external
```

New:

```python
        assert written <= s.SESSION_KINDS
        assert {ToolCall.__name__, ToolProgress.__name__, ToolResult.__name__} <= written
        assert ToolProgress in session.external


@pytest.mark.parametrize("event_type", [ToolCall, ToolResult, ToolProgress])
def test_a_tool_event_of_an_old_record_reads_as_the_sessions_own(
    event_type: type[msgspec.Struct],
) -> None:
    recorded = [
        event["payload"]
        for event in read_record(_OLD_RECORD, resolve_blobs=True)
        if event["kind"] == event_type.__name__
    ]

    read = [msgspec.convert(payload, event_type) for payload in recorded]

    assert recorded
    assert [msgspec.to_builtins(event) for event in read] == recorded
```

**`scripts/baselines/names.json`**, one line. Old:

```
  "substrate-ui/topologies/session/events.py": 2,
```

New:

```
  "substrate-ui/topologies/session/events.py": 3,
```

**`scripts/dead_code_baseline.json`**, one entry more. Old:

```
      "symbol": "source_name",
      "note": "a field of a frozen Struct: set when the event is built and read back from the record by name"
    },
```

New:

```
      "symbol": "source_name",
      "note": "a field of a frozen Struct: set when the event is built and read back from the record by name"
    },
    {
      "file": "topologies/session/events.py",
      "kind": "unused variable",
      "symbol": "steps",
      "note": "a field of a frozen Struct: set when the event is built and read back from the record by name"
    },
```

### Content assertions

- Nothing in `topologies/` imports the tool loop, or any topology of substrate:

```
sh -c '! git grep -nE "^ *(from|import) substrate\.topologies" -- topologies'
```

- The five are the session's own, and are those of the tool loop in every field and default:

```
uv run --project . python -c '
import msgspec
from substrate.topologies.tool_loop import events as loop
from topologies.session import events as session
for name in ("ToolCall", "ToolResult", "ToolProgress", "FinalAnswer"):
    own, old = getattr(session, name), getattr(loop, name)
    assert own is not old and own.__module__ == session.__name__
    assert own.__struct_fields__ == old.__struct_fields__
    assert msgspec.json.schema(own) == msgspec.json.schema(old), name
assert [tuple(m) for m in session.ToolCallOrigin.__members__.items()] == [("REPLY", "reply"), ("MCP", "mcp")]
'
```

- `git diff --exit-code -- web/vocabulary tests/orchestration/fixtures`

### Command exit codes

- `uv run --project . ruff check topologies/session/events.py tests/orchestration/session/test_kind_names.py` returns 0
- `uv run --project . ruff format --check topologies/session/events.py tests/orchestration/session/test_kind_names.py` returns 0
- `uv run --project . mypy --follow-imports=silent topologies` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/events.py tests/orchestration/session/test_kind_names.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python scripts/gen_kinds.py --check` returns 0
- `uv run --project . python -m pytest tests/orchestration/session tests/orchestration/mcp_channel tests/orchestration/prompts/test_prompt_vocabulary.py tests/orchestration/session_runs tests/orchestration/delegation/test_delegate_context_slice.py tests/orchestration/command_line tests/orchestration/language/test_language_producer.py tests/orchestration/prompts/test_fragment_source_failure.py tests/orchestration/applications/test_golden_master.py tests/orchestration/test_modules_import_alone.py tests/test_envelope_kinds_generated_096.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

The test reads `harness/fixtures/golden_master/records/scripted-session/record`, written by an earlier version: five `ToolCall`, five `ToolResult` and 64 `ToolProgress`. `test_golden_master.py` and the five pinned frame streams show that a new run writes what card 388 left.

## rules

- 11: the session's events are one decision, in one module.
- 12: the session and the tool loop each declare these events because they change for different reasons: `origin` serves the session alone, and leaves the loop in the group `example-topologies`.
- 16: `SESSION_KINDS` names every event the module declares, and `test_prompt_vocabulary.py` holds it to that.

## done criteria

The session takes nothing from the tool loop, and an old record reads as before.

## notes

Every emitter and the Producer that declares the kind take the class from this module since cards 386 to 388, so all of them change hands in this one edit. A reader that compares names is not touched.

`SESSION_KINDS` and `is_session_kind` have no user but the tests, so the four new names change nothing the app does. `FinalAnswer` is in `LEGACY_SESSION_KINDS` too, as `Park` is.

The two baselines rise by one each, for `args` and `steps`. Both are the names of fields on every old record, and the entries follow the code from substrate.

`command_line/chat_stream.py` still imports `FINAL_ANSWER`, `TOOL_CALL` and `TOOL_RESULT` from the tool loop, and the test above still compares them. The group `app-imports` takes both off that path.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files and their two baseline entries, one concept.
