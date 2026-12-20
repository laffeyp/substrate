---
id: 177
status: pending
phase: 5
pass_kind: functional
---

# Sprint 177 — a call of the tool loop has no origin

## scope

`ToolCallOrigin` and the field `origin` leave `ToolCall` and `ToolResult` of the tool loop for the session, which alone sets them and declares its own. `INJECTED_EVENT_KINDS` goes, because nothing is injected.

## prerequisites

- 176 (the `tool` Producer declares `ToolProgress`, and the old runner, which set the origin, is gone)
- 392, 393 (substrate-ui imports neither `INJECTED_EVENT_KINDS` nor `ToolCallOrigin`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the last paragraphs of "The example topologies"
- `src/substrate/topologies/tool_loop/events.py` and `__init__.py`

## signal contract

### Emits

- `ToolCall` and `ToolResult`, each without `origin`

### Consumes

- the files under `context_files`

### Invariants

- `ToolCall` keeps `call_id`, `tool`, `args` and `step`. `ToolResult` keeps `call_id`, `tool`, `output`, `step`, `ok` and `error`. `FinalAnswer` and `ToolProgress` do not change.
- A record that holds an `origin` still reads: msgspec passes over a field a Struct does not have.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/tool_loop/events.py`
- `src/substrate/topologies/tool_loop/__init__.py`
- `example_topologies/tool_loop/records/ci_mode.record` and `scripted.record`, by the script

### Edits

**`events.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool loop's event kinds; a record names each by its Struct's class name."""

from __future__ import annotations

from typing import Any

from msgspec import Struct


class ToolCall(Struct, frozen=True):
    call_id: str
    tool: str
    args: list[Any]
    step: int


class ToolResult(Struct, frozen=True):
    call_id: str
    tool: str
    output: Any
    step: int
    ok: bool = True
    error: str = ""


class FinalAnswer(Struct, frozen=True):
    text: str
    steps: int


class ToolProgress(Struct, frozen=True):
    call_id: str
    tool: str
    step: int
    chunk: str
    offset: int
    eof: bool = False


FINAL_ANSWER: str = FinalAnswer.__name__
TOOL_CALL: str = ToolCall.__name__
TOOL_RESULT: str = ToolResult.__name__
```

**`__init__.py`**. Four lines go: `INJECTED_EVENT_KINDS` and `ToolCallOrigin` from the import of `.events`, and `"INJECTED_EVENT_KINDS"` and `"ToolCallOrigin"` from `__all__`.

The records:

```
uv run --locked --extra dev --python 3.12 python scripts/gen_topology_records.py example_topologies.tool_loop
```

### Content assertions

- `sh -c '! git grep -nE "ToolCallOrigin|INJECTED_EVENT_KINDS" -- "*.py"'`
- `sh -c '! grep -rn "\"origin\"" example_topologies/tool_loop/records'`
- The old record still reads, and tells the same calls and results as the new one:

```
sh -c 'old="$(mktemp -d)"; git archive HEAD example_topologies/tool_loop/records | tar -x -C "$old"; uv run --locked --extra dev --python 3.12 python - "$old" <<"PY"
import sys
from pathlib import Path
from example_topologies.recorded_events import recorded
from substrate import read_record
from substrate.topologies.tool_loop import FinalAnswer, ToolCall, ToolResult
for name in ("ci_mode.record", "scripted.record"):
    new = Path("example_topologies/tool_loop/records") / name
    old = Path(sys.argv[1]) / new
    for event in (ToolCall, ToolResult, FinalAnswer):
        assert recorded(old, event) == recorded(new, event) != [], (name, event)
    kinds = [[frame["kind"] for frame in read_record(record)] for record in (old, new)]
    assert kinds[0] == kinds[1], name
PY'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel" tests/topologies/tool_loop tests/example_topologies/tool_loop tests/example_topologies/test_committed_records.py tests/test_structure.py research/tests/assay/test_agency.py` returns 0

## observation contract

The script runs the two loops, and the comparison reads their records beside the old ones.

## rules

- 11: the tool loop knows nothing of where a session's call came from.
- 16: the origin has one home, the session's events.

## done criteria

The tool loop's events hold what the tool loop sets.

## notes

This is the one field the plan takes from an example topology: "`ToolCallOrigin` and the `origin` field serve the session alone. They move to `topologies/session/` in substrate-ui and leave the tool loop." Cards 381 to 393 gave them to the session.

Both records are written again by design (C9): each `ToolCall` and `ToolResult` held `"origin": "reply"`, and so did the schemas in `RunStarted` and the results the model was given.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its face, one concept.
