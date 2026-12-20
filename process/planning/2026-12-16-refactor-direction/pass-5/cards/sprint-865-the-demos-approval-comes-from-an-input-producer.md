---
id: 865
status: pending
phase: 5
pass_kind: functional
---

# Sprint 865 — the demo's approval comes from an input Producer

*Committed in substrate-ui.*

## scope

In `demo_topologies.py` the approval that resumes the demo comes from an input Producer, and no longer through `Topology.external`, which is deprecated. Its rules are Predicates, and its bodies say what they take and give.

## prerequisites

- 413, 419, 852 (leave the file as this card finds it)
- 857 (writes the records with the script the last assertion runs)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Input from outside"
- `scripts/generate/demo_topologies.py`
- `scripts/generate/gen_demo_records.py`, which imports `resumable_topology` and `scripted_calls_topology`
- `../substrate/src/substrate/producer/input_producer.py`

## signal contract

### Emits

- none; no tag of the trace changes

### Consumes

- the files under `context_files`

### Invariants

- `resumable_topology()` runs its first stage, pauses for `ApprovalGranted`, and runs its second when an approval comes.
- `resumable_topology`, `approval_event`, `scripted_calls_topology` and `ScriptedCalls` keep their names and arguments, and the Trigger keeps its id, `on-approval`.
- `gen_demo_records.py` does not change. Of its eleven records only `demo_resumable` differs, and only in `RunStarted`.

## artifact contract

### Files created

- none

### Files modified

- `scripts/generate/demo_topologies.py`
- `scripts/checks/baselines/names.json`, one entry goes

### Edits

1. The records as they stand, for the last assertion. Both runs use one folder, because a record holds its path:

```
demo="$TMPDIR/demo"; rm -rf "$demo" "$demo.before"
uv run --project . python scripts/generate/gen_demo_records.py "$demo"
mv "$demo" "$demo.before"
```

2. **`scripts/generate/demo_topologies.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Two topologies of the demo records: one waits for an approval, one makes scripted tool calls."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator, Mapping
from enum import StrEnum
from typing import Any

from example_topologies.tool_loop import ToolLoop
from example_topologies.tool_loop.model_step import model_step
from msgspec import Struct
from substrate import (
    Initial,
    PerEvent,
    Predicate,
    Producer,
    Topology,
    Trigger,
    any_of,
    input_producer,
    pause_await_input,
    quiescence,
)
from substrate_language_models.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate_tools.tool import Tool


class Stage1Done(Struct, frozen=True):
    value: int


class Stage2Done(Struct, frozen=True):
    value: int


class ApprovalGranted(Struct, frozen=True):
    approved: bool


class DemoTriggerId(StrEnum):
    ON_APPROVAL = "on-approval"


async def _stage1(_input: None) -> AsyncIterator[Stage1Done]:
    yield Stage1Done(value=1)


async def _stage2(given: Mapping[str, int]) -> AsyncIterator[Stage2Done]:
    yield Stage2Done(value=given["value"] + 1)


APPROVAL = input_producer(ApprovalGranted)

is_approved: Predicate[Any] = Predicate(lambda context: context.event.approved)

waits_for_approval: Predicate[Any] = Predicate(
    lambda context: context.counts("Stage1Done") >= 1 and context.counts("ApprovalGranted") == 0
)


def resumable_topology() -> Topology:
    stage1, stage2 = Producer(_stage1, (Stage1Done,)), Producer(_stage2, (Stage2Done,))
    on_approval: Trigger[ApprovalGranted, Any] = Trigger(
        on=ApprovalGranted,
        start=stage2,
        when=is_approved,
        input=lambda _context: {"value": 1},
        name=DemoTriggerId.ON_APPROVAL,
        policy=PerEvent(),
    )
    return Topology(
        producers=(stage1, stage2, APPROVAL),
        triggers=(on_approval,),
        initial=(Initial(stage1, None),),
        termination=any_of(
            pause_await_input(waits_for_approval, resume_condition="ApprovalGranted"),
            quiescence(),
        ),
    )


def approval_event() -> ApprovalGranted:
    return ApprovalGranted(approved=True)


class ScriptedCalls:
    def __init__(self, calls: list[tuple[str, dict[str, Any]]]) -> None:
        self._replies = [json.dumps({"name": tool, "arguments": named}) for tool, named in calls]
        self._served = 0

    async def respond(self, request: ModelRequest) -> ModelResponse:
        text = self._replies[self._served] if self._served < len(self._replies) else "done"
        self._served += 1
        usage = ModelUsage(
            model="ScriptedCalls", prompt_tokens=0, completion_tokens=0, wall_ms=0, estimated=True
        )
        return ModelResponse(text=text, usage=usage)


def scripted_calls_topology(
    calls: list[tuple[str, dict[str, Any]]], tools: dict[str, Tool]
) -> ToolLoop:
    return ToolLoop(
        model_step=model_step(ScriptedCalls(calls), tools, "make the scripted calls"),
        tools=tools,
        deterministic=False,
        max_steps=4,
    )
```

3. The baseline and the format:

```
perl -ni -e 'print unless m{"substrate-ui/scripts/generate/demo_topologies\.py"}' scripts/checks/baselines/names.json
uv run --project . ruff format scripts/generate/demo_topologies.py
```

### Content assertions

- `sh -c '! grep -nE "external=|ctx" scripts/generate/demo_topologies.py'`
- The demo pauses, its approval resumes it, and its second stage runs. A refused approval starts nothing:

```
PYTHONPATH=scripts/generate uv run --project . python -W error::DeprecationWarning - <<'PY'
import asyncio
import tempfile
from pathlib import Path

from demo_topologies import APPROVAL, ApprovalGranted, approval_event, resumable_topology
from substrate import Initial, read_record


async def kinds_after(answer):
    with tempfile.TemporaryDirectory() as folder:
        record = Path(folder) / "demo.record"
        paused = await resumable_topology().run(record, persistent=True)
        assert str(paused.status) == "paused", paused.status
        await resumable_topology().resume(record, Initial(APPROVAL, answer))
        return [event["kind"] for event in read_record(record) if "." not in event["kind"]]


approved = asyncio.run(kinds_after(approval_event()))
assert approved == ["Stage1Done", "ApprovalGranted", "Stage2Done"], approved
refused = asyncio.run(kinds_after(ApprovalGranted(approved=False)))
assert refused == ["Stage1Done", "ApprovalGranted"], refused
PY
```

- The records are the same but for that one `RunStarted`, in the shell that ran step 1. The torn one has no end, so its events are compared by number:

```
uv run --project . python scripts/generate/gen_demo_records.py "$demo"
uv run --project . python - "$demo.before" "$demo" <<'PY'
import sys
from pathlib import Path

from substrate import all_divergences, read_record

before, after = map(Path, sys.argv[1:])
names = sorted(path.name for path in before.glob("*.record"))
assert names == sorted(path.name for path in after.glob("*.record")) and len(names) == 11, names
for name in names:
    old, new = list(read_record(before / name)), list(read_record(after / name))
    assert old and len(old) == len(new), name
    if name != "demo_torn.record":
        different = {one.kind_a for one in all_divergences(new, old)}
        allowed = {"substrate.RunStarted"} if name == "demo_resumable.record" else set()
        assert different == allowed, (name, different)
PY
```

### Command exit codes

- `uv run --project . ruff check scripts/generate` returns 0
- `uv run --project . ruff format --check scripts/generate` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 scripts/generate/demo_topologies.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/generate/demo_topologies.py` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/test_server.py tests/test_server_records_bundles.py -q -p no:cacheprovider` returns 0

## observation contract

The second assertion pauses the demo and resumes it, once with each answer. `tests/conftest.py` makes the demo records at the start of a test run.

## rules

- 12: existing parts used: `input_producer`, `Predicate`, `Topology.resume`.
- 16: the input and output of each body have a type.
- 17: the enum is named for what it holds, the id of a Trigger.

## done criteria

The demo resumes through its input Producer, and no script of the app passes `external`.

## notes

No committed record changes: the eleven are made for each test run, and git holds none of them. Of those made, `demo_resumable` alone differs. Its `RunStarted` lists the Producer of the approval, where it listed an event from outside.

`approval_event` has no caller in the repository and keeps its entry in the dead-code baseline. It is what a person resumes the demo with.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file and its line in a baseline, one concept.
