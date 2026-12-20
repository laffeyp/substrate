---
id: 517
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 517 — a driver is heard item by item

*Committed in substrate-ui.*

## scope

In `model_drivers/response_execution.py` `harness_stream` is cut into its jobs: which stream is opened, which tools are offered, how the stream and the MCP calls become one, what Event each item makes, and what the call used. `native_stream` gives its reply as its last item and fills no dict. Every Event, its order, every failure and every clean-up stay.

## prerequisites

- 386, 407, 408, 452 (change the imports of the module)
- 460, 461 (the callers of what keeps its name)
- 506 (leaves `McpChannels` as this card uses it)
- 513 (changes `scripts/complexity_baseline.json`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/model_drivers/response_execution.py`, as card 452 leaves it
- `topologies/session/model_drivers/mcp_channel.py`, as card 506 leaves it
- `topologies/session/producers/model_step.py`, as card 460 leaves it
- `../substrate/src/substrate/models/command_line/stream_parsers.py` and `responder.py`, `astream`; `models/ollama/responder.py`, `astream_tools` (in `substrate_language_models` since card 407)
- `tests/orchestration/mcp_channel/test_mcp_channel.py`
- `tests/orchestration/session/test_harness_reasoning_frames.py`, `test_harness_calls_recorded.py`, `test_native_streaming_frames.py`, `test_respond_streaming_frames.py`, `test_model_thinking.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The Events of a step come in the order they come in today, with the same fields. The last, empty frame of the thinking comes before that of the reply, and each only if there was text.
- The future of an MCP call is kept on the channel before its `ToolCall` is yielded.
- An error of the stream, a timeout of the program among them, reaches the caller as it was raised, with no group around it.
- When a step ends, fails or is cancelled, the reader of the stream is cancelled and waited for, then the reader of the calls, and only then does the channel close and answer the calls left on it.
- `DriverAnswer`, `DriverCall`, `native_call`, `text_or_harness_call`, `streams_events`, `thinking_frames`, `usage_of` and `image_payloads` keep their names, their parameters and their fields.

## artifact contract

### Files created

- `tests/orchestration/session/test_driver_call_outcomes.py`

### Files modified

- `topologies/session/model_drivers/response_execution.py`
- `scripts/complexity_baseline.json`, one entry goes
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`topologies/session/model_drivers/response_execution.py`**, the whole file below its two license lines. New:

```python
"""Asks a driver for its reply, and gives what it says on the way as the Events of the model step.

A driver answers in one of three ways: by native tool calls, as plain text, or as the stream of a
program that calls tools of its own and, over MCP, those of the session. Each fills a
`DriverAnswer` as it ends.
"""

from __future__ import annotations

import asyncio
import base64
import contextlib
import time
from collections.abc import AsyncGenerator, AsyncIterator
from contextlib import AbstractContextManager, aclosing
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any, Protocol, TypeGuard

from substrate import BLOB_THRESHOLD_BYTES, BlobRef, BlobStore
from topologies.session.session_records.current_record import own_record
from substrate_language_models.command_line.stream_parsers import (
    StreamReply,
    StreamText,
    StreamThinking,
    StreamToolCall,
    StreamToolResult,
    StreamUsage,
)
from substrate_language_models.model_call import ModelRequest, ModelUsage, joined_prompt
from substrate_language_models.model_capabilities import (
    CommandMetadata,
    StreamingResponder,
    ToolCallingResponder,
    VisionCapable,
)
from substrate_tools.tool_arguments import named_to_positional, ollama_tools, parse_tool_call
from topologies.session.model_drivers.mcp_channel import McpCall
from topologies.session.model_drivers.mcp_channel import McpChannel
from topologies.session.model_drivers.mcp_channel import calls_substrate_mcp
from topologies.session.events import HarnessToolCall
from topologies.session.events import HarnessToolResult
from topologies.session.events import ModelReplyFragment
from topologies.session.events import ModelThinking
from topologies.session.events import ToolCall
from topologies.session.events import ToolCallOrigin
from topologies.session.session_vocabulary.kinds import ToolMode

if TYPE_CHECKING:
    from substrate_language_models.ollama.responder import ToolStreamEvent
    from topologies.session.configuration import SessionConfig

type ReplyFrame = ModelThinking | ModelReplyFragment
type HarnessEvent = HarnessToolCall | HarnessToolResult | ToolCall | ReplyFrame
type StreamItem = (
    StreamToolCall
    | StreamToolResult
    | StreamThinking
    | StreamText
    | StreamUsage
    | StreamReply
    | McpCall
)


class NativeStreamer(Protocol):
    def astream_tools(
        self,
        prompt: str,
        tools: list[dict[str, Any]],
        *,
        system: str = "",
        images: tuple[str, ...] = (),
    ) -> AsyncIterator[ToolStreamEvent]: ...


def unmeasured() -> ModelUsage:
    return ModelUsage(model="", prompt_tokens=0, completion_tokens=0, wall_ms=0, estimated=True)


@dataclass
class DriverAnswer:
    kind: str = "answer"
    chosen: Any = ""
    usage: ModelUsage = field(default_factory=unmeasured)
    beside_call: str = ""
    thinking_text: str = ""
    reported_window: int | None = None
    first_call: int | None = None


@dataclass(frozen=True)
class DriverCall:
    config: SessionConfig
    prompt: str
    system_text: str
    turn_index: int
    step: int
    results: list[dict[str, Any]]
    wrap_up_reason: str | None
    tool_mode: ToolMode


def streams_events(driver: object) -> TypeGuard[StreamingResponder]:
    return isinstance(driver, StreamingResponder) and bool(driver.stream_format)


def streams_natively(driver: object) -> TypeGuard[NativeStreamer]:
    return callable(getattr(driver, "astream_tools", None))


def system_keywords(system_text: str) -> dict[str, str]:
    return {"system": system_text} if system_text else {}


def thinking_frames(thinking: str, turn_index: int, step: int) -> list[ModelThinking]:
    return [
        ModelThinking(
            turn_index=turn_index,
            step=step,
            chunk=thinking[offset : offset + BLOB_THRESHOLD_BYTES],
            offset=offset,
            eof=offset + BLOB_THRESHOLD_BYTES >= len(thinking),
        )
        for offset in range(0, len(thinking), BLOB_THRESHOLD_BYTES)
    ]


def usage_of(
    usage: ModelUsage, context_window: int | None = None, first_call: int | None = None
) -> dict[str, Any]:
    recorded: dict[str, Any] = {
        "model": usage.model,
        "prompt_tokens": usage.prompt_tokens,
        "completion_tokens": usage.completion_tokens,
        "wall_ms": usage.wall_ms,
        "estimated": usage.estimated,
    }
    if context_window:
        recorded["context_window"] = int(context_window)
    if first_call:
        recorded["first_call_prompt_tokens"] = int(first_call)
    return recorded


def image_payloads(results: list[dict[str, Any]], record_root: Path) -> tuple[str, ...]:
    payloads: list[str] = []
    for result in results:
        output = result.get("output")
        if not result.get("ok", True) or not isinstance(output, dict):
            continue
        if output.get("$blob") and output.get("width") and output.get("height"):
            blob = BlobRef(sha256=output["$blob"], bytes=output["bytes"])
            payloads.append(base64.b64encode(BlobStore(record_root).get(blob)).decode("ascii"))
    return tuple(payloads)


class ReplyFrames:
    def __init__(self, turn_index: int, step: int) -> None:
        self._turn_index = turn_index
        self._step = step
        self._thinking_length = 0
        self._reply_length = 0

    def thinking(self, text: str, *, eof: bool = False) -> ModelThinking:
        frame = ModelThinking(
            turn_index=self._turn_index,
            step=self._step,
            chunk=text,
            offset=self._thinking_length,
            eof=eof,
        )
        self._thinking_length += len(text)
        return frame

    def reply(self, text: str, *, eof: bool = False) -> ModelReplyFragment:
        frame = ModelReplyFragment(
            chunk=text,
            offset=self._reply_length,
            eof=eof,
            turn_index=self._turn_index,
            step=self._step,
        )
        self._reply_length += len(text)
        return frame

    def ends(self) -> list[ReplyFrame]:
        ends: list[ReplyFrame] = []
        if self._thinking_length:
            ends.append(self.thinking("", eof=True))
        if self._reply_length:
            ends.append(self.reply("", eof=True))
        return ends


class NativeReply:
    def __init__(self, message: dict[str, Any], usage: ModelUsage) -> None:
        self.message = message
        self.usage = usage


async def native_stream(
    driver: NativeStreamer,
    call: DriverCall,
    tools_spec: list[dict[str, Any]],
    images: tuple[str, ...] = (),
) -> AsyncIterator[ReplyFrame | NativeReply]:
    frames = ReplyFrames(call.turn_index, call.step)
    ended: dict[str, Any] = {}
    async for event in driver.astream_tools(
        call.prompt, tools_spec, images=images, **system_keywords(call.system_text)
    ):
        if event.kind == "thinking":
            yield frames.thinking(event.text)
        elif event.kind == "content":
            yield frames.reply(event.text)
        else:
            ended = {"message": event.message, "usage": event.usage}
    for frame in frames.ends():
        yield frame
    yield NativeReply(ended["message"], ended["usage"])


class StreamEnd:
    def __init__(self, error: BaseException | None) -> None:
        self.error = error


async def _read_stream(
    items: AsyncIterator[StreamItem], merged: asyncio.Queue[StreamItem | StreamEnd]
) -> None:
    try:
        async for item in items:
            await merged.put(item)
    except BaseException as error:  # noqa: BLE001 — handed to the step, which raises it
        await merged.put(StreamEnd(error))
    else:
        await merged.put(StreamEnd(None))


async def _read_calls(channel: McpChannel, merged: asyncio.Queue[StreamItem | StreamEnd]) -> None:
    while True:
        await merged.put(await channel.calls.get())


async def _merged_items(
    items: AsyncIterator[StreamItem], channel: McpChannel | None
) -> AsyncGenerator[StreamItem, None]:
    merged: asyncio.Queue[StreamItem | StreamEnd] = asyncio.Queue()
    readers = [asyncio.create_task(_read_stream(items, merged))]
    if channel is not None:
        readers.append(asyncio.create_task(_read_calls(channel, merged)))
    try:
        while True:
            item = await merged.get()
            if not isinstance(item, StreamEnd):
                yield item
            elif item.error is None:
                return
            else:
                raise item.error
    finally:
        for reader in readers:
            if not reader.done():
                reader.cancel()
                with contextlib.suppress(BaseException):
                    await reader


class HarnessStep:
    def __init__(self, turn_index: int, step: int, channel: McpChannel | None) -> None:
        self.frames = ReplyFrames(turn_index, step)
        self.reply = ""
        self.counts: StreamUsage | None = None
        self._turn_index = turn_index
        self._step = step
        self._channel = channel
        self._mcp_calls = 0
        self._echoed_calls: set[str] = set()

    def event_of(self, item: StreamItem) -> HarnessEvent | None:
        match item:
            case McpCall():
                return self._mcp_call(item)
            case StreamToolCall():
                return self._tool_call(item)
            case StreamToolResult():
                return self._tool_result(item)
            case StreamThinking():
                return self.frames.thinking(item.text)
            case StreamText():
                return self.frames.reply(item.text)
            case StreamUsage():
                self.counts = item
            case StreamReply():
                self.reply = item.text
        return None

    def _mcp_call(self, call: McpCall) -> ToolCall:
        call_id = f"mcp{self._step}.{self._mcp_calls}"
        self._mcp_calls += 1
        if self._channel is not None:
            self._channel.pending[call_id] = call.reply
        tools = {} if self._channel is None else self._channel.tools
        return ToolCall(
            call_id=call_id,
            tool=call.tool,
            args=named_to_positional(call.tool, call.arguments, tools),
            step=self._step,
            origin=ToolCallOrigin.MCP,
        )

    def _tool_call(self, call: StreamToolCall) -> HarnessToolCall | None:
        if calls_substrate_mcp(call.tool):
            self._echoed_calls.add(call.call_id)
            return None
        return HarnessToolCall(
            call_id=call.call_id,
            tool=call.tool,
            args=call.args,
            step=self._step,
            turn_index=self._turn_index,
        )

    def _tool_result(self, result: StreamToolResult) -> HarnessToolResult | None:
        if result.call_id in self._echoed_calls:
            return None
        return HarnessToolResult(call_id=result.call_id, ok=result.ok, output=result.output)


def _opened_stream(driver: StreamingResponder, call: DriverCall) -> AsyncIterator[StreamItem]:
    if call.system_text and driver.system_channel:
        return driver.astream(call.prompt, system=call.system_text)
    return driver.astream(joined_prompt(call.system_text, call.prompt))


def _offered_tools(call: DriverCall) -> AbstractContextManager[McpChannel | None]:
    config = call.config
    if call.tool_mode != ToolMode.MCP or call.wrap_up_reason is not None:
        return contextlib.nullcontext()
    if config.channels is None:
        raise ValueError("a session with MCP tools needs SessionConfig.channels")
    return config.channels.open(config.session_id, config.tools)


def _harness_usage(
    driver: StreamingResponder, call: DriverCall, step: HarnessStep, wall_ms: int
) -> ModelUsage:
    model = str(driver.name if isinstance(driver, CommandMetadata) else type(driver).__name__)
    if step.counts is not None:
        return ModelUsage(
            model=model,
            prompt_tokens=step.counts.prompt_tokens,
            completion_tokens=step.counts.completion_tokens,
            wall_ms=wall_ms,
            estimated=False,
        )
    return ModelUsage(
        model=model,
        prompt_tokens=len(joined_prompt(call.system_text, call.prompt).split()),
        completion_tokens=len(step.reply.split()),
        wall_ms=wall_ms,
        estimated=True,
    )


async def harness_call(
    driver: StreamingResponder, call: DriverCall, answer: DriverAnswer
) -> AsyncIterator[HarnessEvent]:
    items = _opened_stream(driver, call)
    started = time.monotonic()
    with _offered_tools(call) as channel:
        step = HarnessStep(call.turn_index, call.step, channel)
        async with aclosing(_merged_items(items, channel)) as merged:
            async for item in merged:
                event = step.event_of(item)
                if event is not None:
                    yield event
    for frame in step.frames.ends():
        yield frame
    answer.chosen = step.reply
    answer.usage = _harness_usage(driver, call, step, int((time.monotonic() - started) * 1000))
    if step.counts is not None:
        answer.reported_window = step.counts.context_window
        answer.first_call = step.counts.first_call_prompt_tokens


async def _whole_native_reply(call: DriverCall) -> NativeReply:
    driver: Any = call.config.driver
    tools_spec = ollama_tools(call.config.tools)
    system = system_keywords(call.system_text)
    if isinstance(driver, ToolCallingResponder):
        return NativeReply(*await driver.achat_tools_metered(call.prompt, tools_spec, **system))
    message = await driver.achat_tools(call.prompt, tools_spec, **system)
    usage = ModelUsage(
        model=str(driver.name if isinstance(driver, CommandMetadata) else "driver"),
        prompt_tokens=len(call.prompt.split()),
        completion_tokens=len(str(message.get("content", "")).split()),
        wall_ms=0,
        estimated=True,
    )
    return NativeReply(message, usage)


def _answer_natively(answer: DriverAnswer, reply: NativeReply, call: DriverCall) -> None:
    answer.usage = reply.usage
    answer.kind, answer.chosen = parse_tool_call(reply.message, call.config.tools)
    answer.beside_call = str(reply.message.get("content", "") or "")


async def native_call(call: DriverCall, answer: DriverAnswer) -> AsyncIterator[ReplyFrame]:
    driver = call.config.driver
    if not streams_natively(driver):
        whole = await _whole_native_reply(call)
        _answer_natively(answer, whole, call)
        answer.thinking_text = str(whole.message.get("thinking", "") or "")
        return
    async for item in native_stream(driver, call, ollama_tools(call.config.tools)):
        if isinstance(item, NativeReply):
            _answer_natively(answer, item, call)
        else:
            yield item


async def plain_call(call: DriverCall, answer: DriverAnswer) -> AsyncIterator[ReplyFrame]:
    driver = call.config.driver
    images: tuple[str, ...] = ()
    if isinstance(driver, VisionCapable) and driver.vision_capable():
        images = image_payloads(call.results, own_record())
    if streams_natively(driver):
        async for item in native_stream(driver, call, [], images):
            if isinstance(item, NativeReply):
                answer.chosen = str(item.message["content"]).strip()
                answer.usage = item.usage
            else:
                yield item
        return
    reply = await call.config.driver.respond(
        ModelRequest(prompt=call.prompt, system=call.system_text, images=images)
    )
    answer.chosen, answer.usage = reply.text, reply.usage
    answer.thinking_text = reply.thinking


async def text_or_harness_call(
    call: DriverCall, answer: DriverAnswer
) -> AsyncIterator[HarnessEvent]:
    driver = call.config.driver
    if streams_events(driver):
        async for event in harness_call(driver, call, answer):
            yield event
    else:
        async for frame in plain_call(call, answer):
            yield frame
    if call.wrap_up_reason is None and call.tool_mode == ToolMode.TEXT:
        answer.kind, answer.chosen = parse_tool_call(
            {"content": answer.chosen, "tool_calls": []}, call.config.tools
        )
    else:
        answer.kind = "answer"
```

2. **`tests/orchestration/session/test_driver_call_outcomes.py`**. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What a call of a driver gives when its stream fails, is cancelled, counts nothing or offers no
tools, what the program is sent, and the answer of a native driver that does not stream."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

import pytest

from substrate_language_models.command_line.stream_parsers import (
    CLAUDE_STREAM_JSON,
    StreamReply,
    StreamText,
    StreamThinking,
)
from substrate_language_models.model_call import ModelUsage
from substrate_tools.calculator import CALCULATOR
from support.session_build import session_config
from topologies.session.events import ModelReplyFragment
from topologies.session.events import ModelThinking
from topologies.session.events import ToolCall
from topologies.session.model_drivers.mcp_channel import McpChannels
from topologies.session.model_drivers.response_execution import DriverAnswer
from topologies.session.model_drivers.response_execution import DriverCall
from topologies.session.model_drivers.response_execution import native_call
from topologies.session.model_drivers.response_execution import text_or_harness_call
from topologies.session.session_vocabulary.kinds import ToolMode

SESSION_ID = "s_outcomes"
ADD_CALL = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {"name": "add", "arguments": {"a": 2, "b": 3}},
}


class _Program:
    stream_format = CLAUDE_STREAM_JSON

    def __init__(
        self, *items: object, system_channel: bool = True, error: Exception | None = None
    ) -> None:
        self.system_channel = system_channel
        self.asked: list[tuple[str, str]] = []
        self._items = items
        self._error = error

    async def astream(self, prompt: str, *, system: str = "") -> AsyncIterator[object]:
        self.asked.append((system, prompt))
        for item in self._items:
            yield item
        if self._error is not None:
            raise self._error


class _ProgramThatCallsAndWaits:
    stream_format = CLAUDE_STREAM_JSON
    system_channel = True

    def __init__(self, channels: McpChannels) -> None:
        self.answer: asyncio.Task[dict[str, Any] | None] | None = None
        self.call_was_open_at_the_end = False
        self._channels = channels

    async def astream(self, prompt: str, *, system: str = "") -> AsyncIterator[object]:
        self.answer = asyncio.create_task(
            asyncio.to_thread(self._channels.handle_jsonrpc, SESSION_ID, ADD_CALL)
        )
        try:
            yield StreamText("working")
            await asyncio.Event().wait()
        finally:
            self.call_was_open_at_the_end = not self.answer.done()


class _WholeNative:
    async def achat_tools(
        self, prompt: str, tools: list[dict[str, object]], *, system: str = ""
    ) -> dict[str, object]:
        calls = [{"function": {"name": "add", "arguments": {"a": 2, "b": 3}}}]
        return {"content": "adding them", "thinking": "two and three", "tool_calls": calls}


class _MeteredNative(_WholeNative):
    async def achat_tools_metered(
        self, prompt: str, tools: list[dict[str, object]], *, system: str = ""
    ) -> tuple[dict[str, object], ModelUsage]:
        return await self.achat_tools(prompt, tools, system=system), ModelUsage("native", 7, 4, 9)


def _call(
    driver: object,
    tmp_path: Path,
    *,
    tool_mode: ToolMode = ToolMode.NONE,
    channels: McpChannels | None = None,
    wrap_up_reason: str | None = None,
) -> DriverCall:
    config = session_config(
        driver=driver,
        tools=dict(CALCULATOR),
        session_id=SESSION_ID,
        workspace_path=str(tmp_path),
        channels=channels,
    )
    return DriverCall(config, "three words here", "be brief", 0, 0, [], wrap_up_reason, tool_mode)


async def _ended(call: DriverCall) -> DriverAnswer:
    answer = DriverAnswer()
    async for _event in text_or_harness_call(call, answer):
        pass
    return answer


@pytest.mark.asyncio
async def test_a_stream_that_fails_raises_its_own_error_after_the_frames_it_gave(
    tmp_path: Path,
) -> None:
    program = _Program(
        StreamThinking("so"), StreamText("half"), error=RuntimeError("timed out after 5s")
    )
    answer = DriverAnswer()
    events: list[object] = []

    with pytest.raises(RuntimeError, match="^timed out after 5s$"):
        async for event in text_or_harness_call(_call(program, tmp_path), answer):
            events.append(event)

    assert events == [
        ModelThinking(turn_index=0, step=0, chunk="so", offset=0, eof=False),
        ModelReplyFragment(chunk="half", offset=0, eof=False, turn_index=0, step=0),
    ]
    assert answer == DriverAnswer()


@pytest.mark.asyncio
async def test_a_cancelled_step_stops_the_program_and_then_answers_its_open_call(
    tmp_path: Path,
) -> None:
    channels = McpChannels()
    program = _ProgramThatCallsAndWaits(channels)
    call = _call(program, tmp_path, tool_mode=ToolMode.MCP, channels=channels)
    events: list[object] = []
    has_called = asyncio.Event()

    async def step() -> None:
        async for event in text_or_harness_call(call, DriverAnswer()):
            events.append(event)
            if isinstance(event, ToolCall):
                has_called.set()

    running = asyncio.create_task(step())
    await asyncio.wait_for(has_called.wait(), 30)
    running.cancel()
    with pytest.raises(asyncio.CancelledError):
        await running

    assert program.call_was_open_at_the_end
    assert program.answer is not None
    refused = await asyncio.wait_for(program.answer, 30)
    assert refused is not None
    assert refused["result"] == {
        "content": [
            {"type": "text", "text": "the session's model step ended before the call returned"}
        ],
        "isError": True,
    }
    assert [event.eof for event in events if isinstance(event, ModelReplyFragment)] == [False]


@pytest.mark.asyncio
async def test_mcp_tools_without_channels_are_refused_before_the_program_runs(
    tmp_path: Path,
) -> None:
    program = _Program(StreamReply("done"))

    with pytest.raises(ValueError, match=r"needs SessionConfig\.channels"):
        await _ended(_call(program, tmp_path, tool_mode=ToolMode.MCP))

    assert program.asked == []


@pytest.mark.asyncio
async def test_a_step_that_wraps_up_offers_no_tools(tmp_path: Path) -> None:
    program = _Program(StreamReply("done"))
    call = _call(program, tmp_path, tool_mode=ToolMode.MCP, wrap_up_reason="budget reached")

    answer = await _ended(call)

    assert (answer.kind, answer.chosen) == ("answer", "done")


@pytest.mark.asyncio
async def test_a_stream_that_counts_nothing_is_counted_by_its_words(tmp_path: Path) -> None:
    answer = await _ended(_call(_Program(StreamReply("two words")), tmp_path))

    assert (answer.usage.model, answer.usage.estimated) == ("_Program", True)
    assert (answer.usage.prompt_tokens, answer.usage.completion_tokens) == (5, 2)
    assert (answer.reported_window, answer.first_call) == (None, None)


@pytest.mark.parametrize(
    ("system_channel", "asked"),
    [(True, ("be brief", "three words here")), (False, ("", "be brief\n\nthree words here"))],
)
@pytest.mark.asyncio
async def test_the_system_text_goes_on_its_channel_or_before_the_prompt(
    tmp_path: Path, *, system_channel: bool, asked: tuple[str, str]
) -> None:
    program = _Program(StreamReply("done"), system_channel=system_channel)

    await _ended(_call(program, tmp_path))

    assert program.asked == [asked]


@pytest.mark.parametrize(
    ("driver", "usage"),
    [
        (_MeteredNative(), ModelUsage("native", 7, 4, 9)),
        (_WholeNative(), ModelUsage("driver", 3, 2, 0, estimated=True)),
    ],
)
@pytest.mark.asyncio
async def test_a_native_driver_that_does_not_stream_answers_whole(
    tmp_path: Path, driver: object, usage: ModelUsage
) -> None:
    answer = DriverAnswer()

    frames = [frame async for frame in native_call(_call(driver, tmp_path), answer)]

    assert frames == []
    assert (answer.kind, answer.chosen) == ("tool", ("add", [2, 3]))
    assert (answer.beside_call, answer.thinking_text) == ("adding them", "two and three")
    assert answer.usage == usage
```

3. **`scripts/complexity_baseline.json`**, the entry goes:

```json
    {
      "path": "topologies/session/model_drivers/response_execution.py",
      "function": "harness_stream",
      "complexity": 28
    },
```

4. **`WORKING_AGREEMENT.md`**, the row of a driver's reply, its first cell. Old:

```
| A driver's reply: `native_stream`, `harness_stream` (the MCP calls of a harness driver), `thinking_frames`, `native_call`, `harness_call`, `plain_call`, `text_or_harness_call`, `DriverCall`, `DriverAnswer`, `usage_of`, `image_payloads`, `own_record`, `streams_events`, `system_keywords` |
```

New:

```
| A driver's reply: `native_call`, `plain_call`, `harness_call` and `text_or_harness_call`, given a `DriverCall` and filling a `DriverAnswer`; `native_stream`; `HarnessStep`, the Event of each item a program sends, its MCP calls among them; `ReplyFrames`, `thinking_frames`, `usage_of`, `image_payloads`, `streams_events`, `streams_natively`, `system_keywords` |
```

### Content assertions

- The new test passes on the module as the last card left it. This runs after edit 2 and before edit 1: `uv run --project . python -m pytest tests/orchestration/session/test_driver_call_outcomes.py -q -p no:cacheprovider` returns 0
- `sh -c '! grep -nE "harness_stream|out: dict|type: ignore" topologies/session/model_drivers/response_execution.py'`
- `sh -c '! grep -n "response_execution" scripts/complexity_baseline.json'`
- `git diff --exit-code -- tests/orchestration/fixtures harness/fixtures`

### Command exit codes

- `uv run --project . ruff check topologies/session/model_drivers tests/orchestration/session` returns 0
- `uv run --project . ruff format --check topologies/session/model_drivers tests/orchestration/session` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,E722,BLE001,S110,B904,RUF006 topologies/session/model_drivers/response_execution.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/model_drivers/response_execution.py tests/orchestration/session/test_driver_call_outcomes.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session tests/orchestration/mcp_channel tests/orchestration/prompts tests/orchestration/drivers tests/orchestration/applications/test_golden_master.py tests/orchestration/test_modules_import_alone.py tests/test_server_session_interrupt.py tests/test_harness_drivers_129.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

Each branch that moves has the test that pins it:

| Branch | Test |
| --- | --- |
| thinking and reply frames, their offsets, their last frames; none without text | `test_harness_reasoning_frames.py`, both tests |
| a tool of the program: its call, then its result, before the reply | `test_harness_calls_recorded.py`, `test_harness_reasoning_frames.py` |
| an MCP call, its id, its arguments, its record | `test_mcp_channel.py`: the file written, the pinned stream, the three bad calls |
| the program's own copy of an MCP call, and its result | `test_the_streams_copy_of_a_substrate_mcp_call_is_not_recorded_twice` |
| usage the program counted; its first call | `test_harness_reasoning_frames.py`, `test_harness_prompt_measured.py` |
| usage it did not count | new |
| the stream fails, as it does when the program's time is up | new |
| the step is cancelled: the program, then the channel | new |
| MCP tools and no channels | new |
| a step that wraps up | new |
| the system text, on its channel or before the prompt | new, for a program; `test_system_channel.py` for a plain driver |
| a native stream, with a tool call and without | `test_native_streaming_frames.py` |
| a plain stream; images, sent or not | `test_respond_streaming_frames.py` |
| a native driver that does not stream, with counts and without | new |
| a plain driver that does not stream, and its thinking | `test_model_thinking.py`, `test_turn_returns_once_under_streaming_guard.py` |

## rules

- 12: `contextlib.aclosing` closes the inner generator; `nullcontext` stands for no channel, as before.
- 13: what an item makes is chosen by its type in one `match`, whose cases each name a step.
- 14: `harness_stream` did seven jobs in 146 lines, with three functions inside it.
- 15: the lengths of the thinking and the reply are kept by the class that counts them, and a `HarnessStep` keeps the count of its MCP calls and the ids it has seen echoed.
- 16: the items and the Events have types; `native_stream` gives a `NativeReply`.
- 20: `_merged_items` starts the two readers, and cancels and waits for both before it ends.

## done criteria

No function of the module fills a dict for its caller, and none is in the complexity baseline.

## notes

`asyncio.TaskGroup` is not used. It raises what its tasks and its body raise inside an `ExceptionGroup`, so a program that timed out would be told on the record as a group and not as its own error; and its body would hold a `yield`, where a generator closed early leaves the group in another task.

`_read_stream` catches every exception, a cancellation among them, as today. A driver whose stream ended in `CancelledError` would otherwise leave the step waiting for an end that does not come.

`aclosing` closes the inner generator when the outer one is closed at a `yield`. Without it the readers would be cancelled after the channel closed.

A native stream that ends without its reply still fails with `KeyError: 'message'`. `OllamaResponder.astream_tools` always ends with one.

`DriverAnswer` and `DriverCall` keep their annotation, their fields and their order: card 460 builds both, and the annotations come out after pass 6. `DriverAnswer` is still built empty and filled by the call that ends, because its Events are yielded on the way.

`ToolStreamEvent` is imported for its type alone, so the module loads nothing it did not load.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its test, one concept.
