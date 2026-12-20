---
id: 176
status: pending
phase: 5
pass_kind: functional
---

# Sprint 176 — the tool loop runs its tools through the runner

## scope

The `tool` Producer of the tool loop runs a call through `ToolRunner`, declares `ToolProgress` beside `ToolResult`, and yields one for each piece a tool reports, before its `ToolResult`. `src/substrate/topologies/tool_loop/tool_runner.py` goes.

## prerequisites

- 073, 074 (the runner, and its names on the face of the tools)
- 161 (moves the records of the example that includes the loop)
- 388 (the session no longer imports `tool_runner`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the last paragraphs of "The example topologies"
- `process/planning/2026-12-16-refactor-direction/pass-5/DECK-tools.md`, "The two runners, and who moves off the old one"
- `src/substrate_tools/runner.py`
- `src/substrate/topologies/tool_loop/topology.py`, `tool_runner.py` and `events.py`, as card 061 leaves them
- `tests/topologies/tool_loop/test_tool_loop_declared.py` and `test_tool_progress.py`

## signal contract

### Emits

- `ToolProgress`, an event the loop has today; its Producer is now `tool`, where it had none

### Consumes

- the files under `context_files`

### Invariants

- `tool_loop_topology` keeps `model_step`, `tools`, `max_steps` and `deterministic`.
- `ToolProgress` keeps `call_id`, `tool`, `step`, `chunk`, `offset` and `eof`, and `ToolResult` keeps its seven fields.
- Each refusal, the cap of an output, the refusal of a second write of one file, and the hooks of a cancelled tool are the runner's, with the same texts.
- A run makes its own runner, so the last write of one run is not known to another.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/tool_loop/topology.py`
- `src/substrate/topologies/tool_loop/tool_runner.py`, removed
- `tests/topologies/tool_loop/test_tool_runner_write_guard.py`, removed
- `tests/topologies/tool_loop/test_tool_loop_declared.py` and `test_tool_progress.py`
- `example_topologies/tool_loop/records/ci_mode.record` and `scripted.record`, by the script of step 4

### Edits

1. **`topology.py`**. Old:

```python
from enum import StrEnum
from typing import Any

from substrate.predicate.predicate import Predicate
```

New:

```python
from collections.abc import AsyncIterator, Callable
from contextlib import aclosing
from enum import StrEnum
from typing import Any

from msgspec import convert

from substrate.predicate.predicate import Predicate
```

The imports of the tools and of the loop's own modules. Old:

```python
from substrate_tools.tool import Tool
from substrate.topologies.tool_loop.events import FinalAnswer, ToolCall, ToolResult
from substrate.topologies.tool_loop.model_step import ModelStep
from substrate.topologies.tool_loop.tool_runner import tool_runner
from substrate.topology.topology import Initial, Topology
```

New:

```python
from substrate_tools.runner import ToolOutcome, ToolOutput, ToolRunner
from substrate_tools.tool import Tool
from substrate.topologies.tool_loop.events import FinalAnswer, ToolCall, ToolProgress, ToolResult
from substrate.topologies.tool_loop.model_step import ModelStep
from substrate.topology.topology import Initial, Topology
```

In `tool_loop_topology`. Old:

```python
    run_tools = tool_runner(tools)

    def tool_state() -> Any:
        return run_tools()

    tool_producer: Producer[Any, Any] = Producer(
        tool_state(),
        (ToolResult,),
        name=_Vocab.TOOL,
        deterministic=det,
        state=tool_state,
    )
```

New:

```python
    body_of_a_run = _tool_body_for_each_run(tools)
    tool_producer: Producer[Any, Any] = Producer(
        body_of_a_run(),
        (ToolProgress, ToolResult),
        name=_Vocab.TOOL,
        deterministic=det,
        state=body_of_a_run,
    )
```

At the end of the file, added:

```python


def _tool_body_for_each_run(
    tools: dict[str, Tool],
) -> Callable[[], Callable[[Any], AsyncIterator[ToolProgress | ToolResult]]]:
    def body_of_a_run() -> Callable[[Any], AsyncIterator[ToolProgress | ToolResult]]:
        runner = ToolRunner(tools)

        async def run_tool(given: dict[str, object]) -> AsyncIterator[ToolProgress | ToolResult]:
            call = convert(given, ToolCall)
            async with aclosing(runner.run(call.tool, call.args, call.call_id)) as pieces:
                async for piece in pieces:
                    yield _event_of(call, piece)

        return run_tool

    return body_of_a_run


def _event_of(call: ToolCall, piece: ToolOutput | ToolOutcome) -> ToolProgress | ToolResult:
    if isinstance(piece, ToolOutput):
        return ToolProgress(
            call_id=call.call_id,
            tool=call.tool,
            step=call.step,
            chunk=piece.chunk,
            offset=piece.offset,
            eof=piece.eof,
        )
    return ToolResult(
        call_id=call.call_id,
        tool=call.tool,
        output=piece.output,
        step=call.step,
        ok=piece.ok,
        error=piece.error,
    )
```

2. What goes:

```
git rm src/substrate/topologies/tool_loop/tool_runner.py tests/topologies/tool_loop/test_tool_runner_write_guard.py
```

3. **`test_tool_loop_declared.py`**. The import goes:

```python
from substrate.topologies.tool_loop.tool_runner import tool_runner
```

In the imports. Old:

```python
from substrate.topologies.tool_loop.events import FinalAnswer, ToolCall, ToolResult
```

New:

```python
from substrate.topologies.tool_loop.events import ToolProgress, ToolResult
```

Old:

```python
def test_session_imports_still_resolve() -> None:
    assert callable(tool_runner)
    inner = tool_runner({})
    assert callable(inner)
    assert (ToolCall.__name__, ToolResult.__name__, FinalAnswer.__name__) == (
        "ToolCall",
        "ToolResult",
        "FinalAnswer",
    )
```

New:

```python
def test_the_tool_producer_declares_what_a_running_tool_reports() -> None:
    producers = {p.kind: p for p in scripted_loop().producers}

    assert producers["tool"].emits == (ToolProgress, ToolResult)
```

**`test_tool_progress.py`**. Old:

```python
    for e in progress:
        assert e.get("producer") is None
```

New:

```python
    assert {e["producer"]["kind"] for e in progress} == {"tool"}
```

4. The records:

```
uv run --locked --extra dev --python 3.12 python scripts/gen_topology_records.py example_topologies.tool_loop
uv run --locked --extra dev --python 3.12 ruff format src/substrate/topologies/tool_loop tests/topologies/tool_loop
```

### Content assertions

- `sh -c '! git grep -nE "tool_runner|emit_tool_progress|build_tool_context" -- "*.py"'`
- The records differ from the committed ones in their first event alone, and there only in what it says of the `tool` Producer:

```
sh -c 'old="$(mktemp -d)"; git archive HEAD example_topologies/tool_loop/records | tar -x -C "$old"; uv run --locked --extra dev --python 3.12 python - "$old" <<"PY"
import sys
from pathlib import Path
from substrate import all_divergences, read_record
for name in ("ci_mode.record", "scripted.record"):
    new = Path("example_topologies/tool_loop/records") / name
    old = Path(sys.argv[1]) / new
    assert {difference.seq for difference in all_divergences(old, new)} == {0}, name
    (model, tool), (old_model, old_tool) = (
        next(iter(read_record(record)))["payload"]["topology"]["producer_kinds"] for record in (new, old)
    )
    assert model == old_model, name
    assert set(tool["schemas"]) == {"ToolProgress", "ToolResult"}, name
    assert tool["schemas"]["ToolResult"] == old_tool["schemas"]["ToolResult"], name
PY'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies tests/topologies` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies tests/topologies` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel" tests/topologies/tool_loop tests/example_topologies/tool_loop tests/example_topologies/test_committed_records.py tests/substrate_tools/test_runner.py tests/scripts/test_run_tool_agent.py tests/test_structure.py` returns 0

## observation contract

`test_tool_progress.py` runs `bash` in a loop and reads its lines from the record, in order and from the Producer `tool`. `test_tool_context.py` reads what a tool is told of the run it is in, and `test_tool_loop.py` runs real tools and reads each refusal.

## rules

- 12: there is one runner, and this was the last user of the old one.
- 16: a call is read as a `ToolCall`, where it was read from a dict with a default for each key.
- 20: `aclosing` runs the hooks of a tool when its Producer is cancelled while an event is being taken.

## done criteria

No event is sent into a run of the tool loop from outside it.

## notes

Both records of the tool loop are written again by design (C9): their `RunStarted` names the events the `tool` Producer declares, and the body that yields them. The calculator reports nothing while it runs, so no other event changes.

Two tests go. `test_tool_runner_write_guard.py` tests the old module alone (C12), and each of its five has its like in `tests/substrate_tools/test_runner.py`: the same name in two folders, the same path twice and another spelling of it, a refused write that stays refused, and a path the file system refuses. `test_session_imports_still_resolve` asked whether the session could import the runner from here; the session has its own events since card 393.

The names come from the modules of `substrate_tools` and not from its face, because the exception for this old path in the layers contract names the modules. Card 178 reads the face.

A call that is not there, or a step, cannot be missing from the input: the Trigger gives the four fields of the `ToolCall` that started it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module changed and one removed, one concept.
