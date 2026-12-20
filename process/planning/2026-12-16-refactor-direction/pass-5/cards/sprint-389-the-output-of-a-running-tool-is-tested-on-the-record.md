---
id: 389
status: pending
phase: 5
pass_kind: functional
---

# Sprint 389 — the output of a running tool is tested on the record

## scope

`tests/orchestration/session/test_tool_progress.py` runs a session whose tool reports its output in three pieces. It finds them on the record in their order, from the Producer `tool`, before the result.

## prerequisites

- 388 (the `tool` Producer yields `ToolProgress`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/producers/lifecycle.py`, as card 388 leaves it
- `tests/orchestration/support/session_build.py`
- `../substrate/src/substrate_tools/tool.py`

## signal contract

### Emits

- none; a test

### Consumes

- the files under `context_files`

### Invariants

- The test replaces no part of the session or of substrate. Its tool stands for the outside world.

## artifact contract

### Files created

- `tests/orchestration/session/test_tool_progress.py`

### Files modified

- none

### Edits

**`tests/orchestration/session/test_tool_progress.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the output of a running tool is on the record, in order, before its result."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from substrate import read_record
from substrate.models.deterministic_responder import DeterministicResponder
from substrate_tools import Tool, ToolContext
from support.session_build import session_config
from topologies.session.events import ToolProgress, ToolResult, UserMessage
from topologies.session.topology_definition import session_topology


def _count(arguments: list[Any], context: ToolContext) -> str:
    for number in range(3):
        context.report_progress(str(number), offset=number, eof=number == 2)
    return "counted"


async def test_the_output_of_a_running_tool_stands_before_its_result(tmp_path: Path) -> None:
    session = session_topology(
        config=session_config(
            driver=DeterministicResponder(seed=0),
            tools={"count": Tool("count", "count()", True, _count)},
            script=[("count", [])],
            session_id="s_progress",
            workspace_path=str(tmp_path),
            first_turn_user_message=UserMessage(
                text="count", turn_index=0, assembled_prompt="", slash_source="chat"
            ),
        )
    )

    await session.run(tmp_path / "record", persistent=True)

    call = {"call_id": "c0", "tool": "count", "step": 0}
    result = {**call, "output": "counted", "ok": True, "error": "", "origin": "reply"}
    assert [
        (event["kind"], event["producer"]["kind"], event["payload"])
        for event in read_record(tmp_path / "record")
        if event["kind"] in {ToolProgress.__name__, ToolResult.__name__}
    ] == [
        ("ToolProgress", "tool", {**call, "chunk": "0", "offset": 0, "eof": False}),
        ("ToolProgress", "tool", {**call, "chunk": "1", "offset": 1, "eof": False}),
        ("ToolProgress", "tool", {**call, "chunk": "2", "offset": 2, "eof": True}),
        ("ToolResult", "tool", result),
    ]
```

### Content assertions

- `test -s tests/orchestration/session/test_tool_progress.py`

### Command exit codes

- `uv run --project . ruff check tests/orchestration/session/test_tool_progress.py` returns 0
- `uv run --project . ruff format --check tests/orchestration/session/test_tool_progress.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check tests/orchestration/session/test_tool_progress.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session/test_tool_progress.py -q -p no:cacheprovider` returns 0

## observation contract

The test runs a whole session on a record folder and reads the record back.

## rules

- 12: `session_config` fills the fields the test does not vary.
- 21: one behavior, read from the record as any reader of it does.

## done criteria

The test passes after card 388. Before it, the three pieces have no Producer, and it fails.

## notes

The writer ran this test in the scratch folder against the code of card 388.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
