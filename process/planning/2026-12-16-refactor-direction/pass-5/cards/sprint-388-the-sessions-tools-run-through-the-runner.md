---
id: 388
status: pending
phase: 5
pass_kind: functional
---

# Sprint 388 — the session's tools run through the runner

## scope

The session's `tool` Producer runs its tools through one `ToolRunner` for each run. It declares `ToolProgress` beside `ToolResult`, and yields one for each `ToolOutput`, before the `ToolResult`. The origin of a call stays on its result, and the answer of an MCP call still goes to its channel after the result is yielded. Seven committed fixtures are written again, because each holds the declaration of that Producer.

## prerequisites

- 029 (a cancelled body is closed at once, so that a tool that floods the record stops with its cancel)
- 073, 074 (`ToolRunner`, `ToolOutput` and `ToolOutcome`, in the face of `substrate_tools`)
- 381 (gives the names of the events; installs that substrate; its test of the kinds takes both declarations)
- 382–387 (the other modules of the topology take the classes from one path)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Build and verification commands"
- `topologies/session/producers/lifecycle.py`
- `topologies/session/producers/registrations.py`
- `topologies/session/model_drivers/mcp_channel.py`, `McpChannels.deliver`
- `../substrate/src/substrate_tools/runner.py`
- `../substrate/src/substrate/topologies/tool_loop/tool_runner.py`, the old form

## signal contract

### Emits

- none; no tag of the trace changes. On the record, the kinds are those of today: `ToolProgress` and `ToolResult`

### Consumes

- the files under `context_files`

### Invariants

- Each run has its own runner, so a run remembers its own last write and no other's.
- Every `ToolResult` has the fields it has today, `origin` among them.
- An MCP call is answered once, after its `ToolResult` is yielded, with the text it has today.
- The name of the Producer's body, `session_tool_factory.<locals>.factory.<locals>.run_tool`, stays, and the records keep it.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/producers/lifecycle.py`
- `topologies/session/producers/registrations.py`
- one entry of `scripts/dead_code_baseline.json`, for a name this card brings the first use of
- written again by their own commands, step 3: `tests/orchestration/fixtures/records/session/ci_mode.record/`, `tests/orchestration/fixtures/records/daily/ci_mode.record/`, and in `tests/orchestration/fixtures/characterization/` the files `fragment_source_failure.frames.json`, `interrupt_e2e.frames.json`, `language_producer.frames.json`, `mcp_write_file.frames.json` and `settings_change.frames.json`

### Edits

Line numbers are those of `c8944615`.

1. **`topologies/session/producers/lifecycle.py`**, lines 8–18. Old:

```python
import json
from collections.abc import AsyncIterator, Callable
from typing import TYPE_CHECKING, Any

from substrate.models.model_capabilities import CommandMetadata
from substrate.topologies.tool_loop.events import ToolCallOrigin, ToolResult
from substrate.topologies.tool_loop.tool_runner import tool_runner
from topologies.session.events import Returned
from topologies.session.events import SessionEnded
from topologies.session.events import SessionStarted
from topologies.session.events import UserMessage
```

New:

```python
import json
from collections.abc import AsyncIterator, Callable, Mapping
from contextlib import aclosing
from typing import TYPE_CHECKING, Any

from substrate.models.model_capabilities import CommandMetadata
from substrate_tools import ToolOutcome, ToolOutput, ToolRunner
from topologies.session.events import Returned
from topologies.session.events import SessionEnded
from topologies.session.events import SessionStarted
from topologies.session.events import ToolCall
from topologies.session.events import ToolCallOrigin
from topologies.session.events import ToolProgress
from topologies.session.events import ToolResult
from topologies.session.events import UserMessage
```

Lines 88–120, from `def session_tool_factory` to the end of the file. Old:

```python
def session_tool_factory(config: SessionConfig) -> Callable[[], Any]:
    inner = tool_runner(config.tools)

    def factory() -> Any:
        run = inner()

        async def run_tool(inp: Any) -> AsyncIterator[ToolResult]:
            async for result in run(inp):
                yield result
                if result.origin == ToolCallOrigin.MCP:
                    out = (
                        result.output
                        if isinstance(result.output, str)
                        else json.dumps(result.output, default=str)
                    )
                    if config.channels is not None:
                        config.channels.deliver(
                            config.session_id,
                            result.call_id,
                            result.ok,
                            out if result.ok else result.error,
                        )

        return run_tool

    return factory


def tool_state_factory(config: SessionConfig) -> Callable[[], Any]:
    def tool_state() -> Any:
        return session_tool_factory(config)()

    return tool_state
```

New:

```python
def tool_call_of(given: object) -> ToolCall:
    asked: Mapping[str, Any] = given if isinstance(given, Mapping) else {}
    return ToolCall(
        call_id=str(asked.get("call_id", "?")),
        tool=str(asked.get("tool", "")),
        args=list(asked.get("args", [])),
        step=int(asked.get("step", 0)),
        origin=str(asked.get("origin", ToolCallOrigin.REPLY)),
    )


def tool_event_of(call: ToolCall, piece: ToolOutput | ToolOutcome) -> ToolProgress | ToolResult:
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
        origin=call.origin,
    )


def answer_text(result: ToolResult) -> str:
    if not result.ok:
        return result.error
    if isinstance(result.output, str):
        return result.output
    return json.dumps(result.output, default=str)


def deliver_to_channel(config: SessionConfig, result: ToolResult) -> None:
    if result.origin != ToolCallOrigin.MCP or config.channels is None:
        return
    config.channels.deliver(config.session_id, result.call_id, result.ok, answer_text(result))


type ToolBody = Callable[[object], AsyncIterator[ToolProgress | ToolResult]]


def session_tool_factory(config: SessionConfig) -> Callable[[], ToolBody]:
    def factory() -> ToolBody:
        runner = ToolRunner(config.tools)

        async def run_tool(given: object) -> AsyncIterator[ToolProgress | ToolResult]:
            call = tool_call_of(given)
            async with aclosing(runner.run(call.tool, call.args, call.call_id)) as pieces:
                async for piece in pieces:
                    event = tool_event_of(call, piece)
                    yield event
                    if isinstance(event, ToolResult):
                        deliver_to_channel(config, event)

        return run_tool

    return factory
```

2. **`topologies/session/producers/registrations.py`**, lines 11–13. Old:

```python
from substrate.models.token_count import count_tokens
from substrate.topologies.tool_loop.events import ToolCall, ToolResult
from topologies.session.topology_configuration import SessionConfig
```

New:

```python
from substrate.models.token_count import count_tokens
from topologies.session.topology_configuration import SessionConfig
```

Lines 29–31. Old:

```python
from topologies.session.events import SessionWarning
from topologies.session.events import TopologyRunEnded
from topologies.session.events import TranscriptCompacted
```

New:

```python
from topologies.session.events import SessionWarning
from topologies.session.events import ToolCall
from topologies.session.events import ToolProgress
from topologies.session.events import ToolResult
from topologies.session.events import TopologyRunEnded
from topologies.session.events import TranscriptCompacted
```

Lines 37–38. Old:

```python
from topologies.session.producers.lifecycle import session_started_factory
from topologies.session.producers.lifecycle import tool_state_factory
```

New:

```python
from topologies.session.producers.lifecycle import session_started_factory
from topologies.session.producers.lifecycle import session_tool_factory
```

Line 88. Old:

```python
    tool_state = tool_state_factory(config)
```

New:

```python
    tool_state = session_tool_factory(config)
```

Lines 114–117. Old:

```python
    tool: Producer[Any, Any] = Producer(
        tool_state(),
        (ToolResult,),
        name=SessionProducerKind.TOOL,
```

New:

```python
    tool: Producer[Any, Any] = Producer(
        tool_state(),
        (ToolProgress, ToolResult),
        name=SessionProducerKind.TOOL,
```

**`scripts/dead_code_baseline.json`**. This entry goes:

```
    {
      "file": "topologies/session/events.py",
      "kind": "unused variable",
      "symbol": "eof",
      "note": "a field of a frozen Struct: set when the event is built and read back from the record by name"
    },
```

3. The fixtures, after these edits:

```
uv run --project . python scripts/gen_ci_records.py
SUBSTRATE_REGENERATE_FIXTURES=1 uv run --project . python -m pytest -q -p no:cacheprovider \
  tests/orchestration/mcp_channel/test_mcp_channel.py::test_mcp_frame_stream_is_pinned \
  tests/orchestration/session/test_interrupt_end_to_end.py::test_interrupt_frame_stream_is_pinned \
  tests/orchestration/session/test_settings_change.py::test_settings_change_frame_stream_is_pinned \
  tests/orchestration/language/test_language_producer.py::test_language_frame_stream_is_pinned \
  tests/orchestration/prompts/test_fragment_source_failure.py::test_fragment_failure_frame_stream_is_pinned
```

### Content assertions

- `sh -c '! grep -nE "tool_loop|tool_runner|tool_state_factory" topologies/session/producers/lifecycle.py topologies/session/producers/registrations.py'`
- The seven fixtures differ from the committed ones in one thing, the schema of `ToolProgress` in the declaration of the `tool` Producer. This runs before the commit:

```
before=$(mktemp -d)
git archive HEAD tests/orchestration/fixtures | tar -x -C "$before"
uv run --project . python - "$before" <<'PY'
import json
import sys
from pathlib import Path

from substrate import all_divergences, read_record

FIXTURES = Path("tests/orchestration/fixtures")


def events_of(path):
    return list(read_record(path)) if path.is_dir() else json.loads(path.read_text())


paths = sorted(
    [*FIXTURES.glob("records/*/ci_mode.record"), *FIXTURES.glob("characterization/*.frames.json")]
)
assert len(paths) == 7, paths
for path in paths:
    written = events_of(path)
    (started,) = [event for event in written if event["kind"] == "substrate.RunStarted"]
    declared = started["payload"]["topology"]["producer_kinds"]
    (tool,) = [producer for producer in declared if producer["kind"] == "tool"]
    del tool["schemas"]["ToolProgress"]
    assert all_divergences(written, events_of(Path(sys.argv[1]) / path)) == [], path
PY
```

### Command exit codes

- `uv run --project . ruff check topologies/session/producers/lifecycle.py topologies/session/producers/registrations.py` returns 0
- `uv run --project . ruff format --check topologies/session/producers/lifecycle.py topologies/session/producers/registrations.py` returns 0
- `uv run --project . mypy --follow-imports=silent topologies` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/producers/lifecycle.py topologies/session/producers/registrations.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/gen_kinds.py --check` returns 0
- `uv run --project . python -m pytest tests/orchestration/mcp_channel tests/orchestration/session tests/orchestration/background_work tests/orchestration/inputs tests/orchestration/language/test_language_producer.py tests/orchestration/prompts/test_fragment_source_failure.py tests/orchestration/applications/test_golden_master.py tests/test_server_session_interrupt.py tests/test_end_interrupts_running_turn_107.py tests/test_envelope_kinds_generated_096.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

`test_mcp_channel.py` plays a harness that calls the session's tools over MCP. It reads the answer of a good call, of an unknown tool, of a missing and of an unknown argument, and of a second write of one file. `test_interrupt_end_to_end.py` interrupts a session whose tool is running. `tests/orchestration/background_work/` runs `bash`.

On the record, a `ToolProgress` now names its Producer, `tool`, where it had none, and stands before the `ToolResult` of its call. The Stream view of the window shows that name beside the row, where it said `runtime`.

## rules

- 12: `ToolRunner` runs the tool, and `ToolCall` is the call; nothing is written for either.
- 14: reading the input, building an event, the text of an answer and its delivery are each one function; the body says the order.
- 16: the input of the Producer becomes a `ToolCall` where it enters, and the code after it trusts the type. `ToolBody` names the type of the body the factory gives.
- 18: `tool_call_of`, `tool_event_of` and `answer_text` take values and return values; the body runs the tool and hands over the answer.
- 20: the body owns the runner's generator, and `aclosing` ends the tool when the body is closed while one of its events is being taken.

## done criteria

The session runs its tools without the tool loop's runner, and everything on its record but the Producer of a `ToolProgress` is as before.

## notes

The committed records change by design (C9). A `RunStarted` holds the schemas of every event a Producer declares, and the `tool` Producer declares one more. None of the seven runs reports progress, so no other event of them changes.

The entry of `eof` held the field of `ModelThinking` and `ModelReplyFragment`, which nothing read by name. The gate counts a use by its name alone, so `piece.eof` in `tool_event_of` ends the finding, and an entry that matches none fails the gate.

`parked_session.record` is not written again: it stands for a record of an earlier version, which must still resume (`WORKING_AGREEMENT.md`, its row). The records under `harness/fixtures/golden_master/` are old ones too, and no gate runs them anew.

`tool_state_factory` only called `session_tool_factory(config)()`, because the old runner kept its last write outside the body. `factory` now makes the runner, so `session_tool_factory(config)` is itself the state of the Producer.

The defaults of `tool_call_of` are those of `tool_runner.py`. The Trigger `tool-on-tool-call` sets all five fields.

`SESSION_EXTERNAL` still lists `ToolProgress`. The group `session-forms` takes the whole tuple out.

The writer ran this code in the scratch folder, with the text of card 073 as the runner, against the tests of the last command. The ten that failed were nine comparisons with the seven fixtures, each at the field `topology` of the `RunStarted`, and the assertion that card 381 changes; 226 passed.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, a baseline entry, the fixtures their tests write, one concept.
