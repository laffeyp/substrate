# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Session topology — the daily-driver tool loop, paused between turns.

The session lives for the length of a driver conversation. A UserMessage opens a turn; the
`model` producer builds its prompt from the record and writes one ModelReply per model call
(vocabulary § K.1). A reply with `stop_reason=tool_use` is followed by a ToolCall, and the tool
runs through the same seam as `tool_loop`. A reply that ends the turn (`end_turn`, `wrap_up`),
a model failure, or a cancelled model or tool fires the `return` producer, which writes one
Returned; termination then pauses the run until the next UserMessage. Slash commands and
daemon-injected SessionEndRequested route through the `session_end` producer to a SessionEnded
and finalise the run.

Termination is `any_of(pause_await_input(on Returned, resume_condition="UserMessage"),
finalise_on("SessionEnded"))`. The builder refuses any policy with an `all_completed` member: a
paused Producer's ProducerStarted has no durable end, so a pausable topology on `all_completed`
hangs on resume.
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING, Any, TypeGuard

from substrate.kernel.log.record_reader import read_range
from substrate.kernel.run_result import current_record_root
from substrate.kernel.registration import RegistrationError
from substrate.kernel.trigger import Once, PerEvent
from substrate.termination import any_of, finalise_on, pause_await_input
from substrate.views import KindBuffer, KindCount
from ..agents.deterministic_responder import DeterministicResponder
from ..agents.model_capabilities import (
    CommandMetadata,
    StreamingResponder,
    ToolCallingResponder,
    VisionCapable,
)
from ..agents.model_call import Responder, ModelRequest, ModelUsage
from ..agents.command_line.stream_parsers import CLAUDE_STREAM_JSON
from ..kernel.trigger import Ctx, Trigger
from ..kernel.topology import Initial, Topology
from ..kernel.producer import Producer
from ..kernel.view import View
from ..kernel.names import ViewName
from ..kernel.termination import TerminationPolicy
from ..kernel.lifecycle import ProducerCancelled, ProducerCompleted, ProducerFailed, RunStarted
from substrate.agents.tool_loop.events import ToolCallOrigin
from substrate.agents.tool_loop.tool_runner import tool_runner
from substrate.agents.tools.tool import Tool
from substrate.agents.tools.tool_arguments import describe_suite, ollama_tools, parse_tool_call
from .notices import background_notice, run_notice
from ..kernel.constants import BLOB_THRESHOLD_BYTES
from .vocabulary import (
    SessionProducerKind,
    SessionTriggerId,
    CONTINUED_SLASH_SOURCE,
    Attachment,
    Control,
    PromptSource,
    COMPACTION_REASON_WINDOW_EXCEEDED,
    COMPACTION_ROLLING_WINDOW,
    COMPACTION_TOOL_OUTPUT_CLEARED,
    END_ON_EXIT_SENTINEL,
    CACHE_LAYOUT_SOURCES,
    SKILL_SLASH_PREFIX,
    DRIVER_SLASH_SOURCE,
    SYSTEM_SOURCES,
    PROMPT_STRATEGY_MODEL_INPUT,
    SESSION_CHANGE_FIELDS,
    ReturnReason,
    StopReason,
    SessionEndReason,
    ToolMode,
    SessionWarningKind,
)
from .structs import (
    SessionStarted,
    UserMessage,
    ModelReply,
    ModelReplyFragment,
    ModelThinking,
    BackgroundTaskEnded,
    Park,
    Returned,
    SessionEnded,
    SessionEndRequested,
    InterruptRequested,
    FileWritten,
    SessionChanged,
    HarnessToolCall,
    HarnessToolResult,
    SessionWarning,
    PromptFragment,
    PromptComposed,
    LanguageProfile,
    LanguageDrift,
    ReportWritten,
    TopologyRunStarted,
    TopologyRunEnded,
    TranscriptCompacted,
)


if TYPE_CHECKING:
    from .config import SessionConfig
    from .runs.hold import RunTable
    from substrate.agents.tools.background_tasks import TaskTable
    from .mcp_channel import McpChannels


def _refuse_all_completed(policy: TerminationPolicy) -> None:
    if any(not leaf.resumable for leaf in policy.leaves()):
        raise RegistrationError(
            "session_topology termination policy contains `all_completed` "
            f"(name={policy.name!r}). A pausable topology on all_completed hangs on "
            "resume — the paused Producer's ProducerStarted has no durable end, so "
            "started > ended forever. See kernel/policies.py::all_completed. Compose "
            "with quiescence or threshold_count instead."
        )


def thinking_frames(thinking: str, turn_index: int, step: int) -> list[ModelThinking]:
    frames: list[ModelThinking] = []
    offset = 0
    while offset < len(thinking):
        end = min(offset + BLOB_THRESHOLD_BYTES, len(thinking))
        frames.append(
            ModelThinking(
                turn_index=turn_index,
                step=step,
                chunk=thinking[offset:end],
                offset=offset,
                eof=end == len(thinking),
            )
        )
        offset = end
    return frames


async def _native_stream(
    driver: Any,
    prompt: str,
    tools_spec: list[dict[str, Any]],
    system_text: str,
    *,
    turn_index: int,
    step: int,
    out: dict[str, Any],
    images: tuple[str, ...] = (),
) -> AsyncIterator[ModelThinking | ModelReplyFragment]:
    offsets = {"thinking": 0, "content": 0}
    async for ev in driver.astream_tools(
        prompt, tools_spec, images=images, **_system_kw(system_text)
    ):
        if ev.kind == "thinking":
            yield ModelThinking(
                turn_index=turn_index,
                step=step,
                chunk=ev.text,
                offset=offsets["thinking"],
                eof=False,
            )
            offsets["thinking"] += len(ev.text)
        elif ev.kind == "content":
            yield ModelReplyFragment(
                chunk=ev.text,
                offset=offsets["content"],
                eof=False,
                turn_index=turn_index,
                step=step,
            )
            offsets["content"] += len(ev.text)
        else:
            out["message"], out["usage"] = ev.message, ev.usage
    if offsets["thinking"]:
        yield ModelThinking(
            turn_index=turn_index, step=step, chunk="", offset=offsets["thinking"], eof=True
        )
    if offsets["content"]:
        yield ModelReplyFragment(
            chunk="", offset=offsets["content"], eof=True, turn_index=turn_index, step=step
        )


_MAX_CONSECUTIVE_FAILS = 3

_REWRITTEN_ON_CHANGE: dict[str, tuple[str, ...]] = {
    "bundle": ("bundle_style", "bundle_methodology", "per_turn"),
    "per_turn": ("per_turn",),
    **{control: (PromptSource.CONTROL,) for control in Control},
}


_WRAP_UP_DIRECTIVE = (
    "You cannot call more tools this turn ({reason}). "
    "Answer the user in plain text with what you have. If the tool "
    "failed, explain why in one or two sentences and suggest a "
    "workable next step. Do not emit a tool call — plain text only."
)
_JSON_TOOL_CALL_DIRECTIVE = (
    'Reply with EITHER a single JSON object {"name": "<tool>", "arguments": {...}} to '
    "call a tool, OR your final answer as plain text. Output only one of those."
)


def _return_factory() -> Callable[[], Any]:
    async def _return(inp: Any) -> AsyncIterator[Returned]:
        yield Returned(
            turn_index=int(inp.get("turn_index", 0)),
            reason=str(inp.get("reason", ReturnReason.REPLIED)),
            detail=str(inp.get("detail", "")),
        )

    return lambda: _return


def _session_end_factory() -> Callable[[], Any]:
    async def _session_end(inp: Any) -> AsyncIterator[SessionEnded]:
        reason = (
            str(inp.get("reason", SessionEndReason.USER_EXIT))
            if hasattr(inp, "get")
            else str(SessionEndReason.USER_EXIT)
        )
        total_turns = int(inp.get("total_turns", 0)) if hasattr(inp, "get") else 0
        yield SessionEnded(reason=reason, total_turns=total_turns)

    return lambda: _session_end


def _session_started_factory(
    session_id: str,
    seed: str,
    driver_name: str,
    driver_context_tokens: int,
    tool_names: tuple[str, ...],
    workspace_path: str,
    workspace_shape: str,
    bundle: str | None,
    parent_session_id: str | None,
    parent_seq_at_call: int | None,
    driver_command: tuple[str, ...] = (),
    baseline: dict[str, Any] | None = None,
    model_class: str = "",
    driver_context_source: str = "",
    length: str = "",
    tone: str = "",
    handoff: str = "",
) -> Callable[[], Any]:

    async def _session_started(_inp: Any) -> AsyncIterator[SessionStarted]:
        yield SessionStarted(
            session_id=session_id,
            seed=seed,
            driver_model=driver_name,
            driver_context_tokens=driver_context_tokens,
            tool_suite=tool_names,
            workspace_path=workspace_path,
            workspace_shape=workspace_shape,
            bundle=bundle,
            baseline=dict(baseline or {}),
            parent_session_id=parent_session_id,
            parent_seq_at_call=parent_seq_at_call,
            driver_command=driver_command,
            model_class=model_class,
            driver_context_source=driver_context_source,
            length=length,
            tone=tone,
            handoff=handoff,
        )

    return lambda: _session_started


def _first_message_factory(user_message: "UserMessage") -> Callable[[], Any]:

    async def _first_message(_inp: Any) -> AsyncIterator["UserMessage"]:
        yield user_message

    return lambda: _first_message


def _continued_turns(continued: dict[str, Any] | None) -> list[list[dict[str, Any]]]:
    if not continued:
        return []
    from msgspec.structs import asdict

    from .session_prompt_producer import continued_session_events

    events = continued_session_events(continued)
    return _group_by_turn(
        [
            {"seq": i - len(events), "kind": type(e).__name__, "payload": asdict(e)}
            for i, e in enumerate(events)
        ]
    )


def _model_factory(
    *,
    driver: Responder,
    script: list[tuple[str, list[Any]]] | None,
    system_sources: frozenset[str] | None = None,
    seed: str,
    driver_context_tokens: int,
    driver_headroom_frac: float,
    tools: dict[str, Tool],
    session_id: str = "",
    mcp: bool = False,
    channels: McpChannels | None = None,
    tasks: TaskTable | None = None,
    runs: RunTable | None = None,
    continued_turns: list[list[dict[str, Any]]] | None = None,
) -> Callable[[], Any]:
    native = isinstance(driver, ToolCallingResponder)
    if not tools:
        tool_mode = ToolMode.NONE
    elif native:
        tool_mode = ToolMode.NATIVE
    elif mcp and _streams(driver):
        tool_mode = ToolMode.MCP
    else:
        tool_mode = ToolMode.TEXT

    async def _model(
        inp: Any,
    ) -> AsyncIterator[
        ToolCall
        | ModelReply
        | TranscriptCompacted
        | BackgroundTaskEnded
        | TopologyRunEnded
        | PromptComposed
        | SessionChanged
        | HarnessToolCall
        | HarnessToolResult
        | ModelThinking
        | ModelReplyFragment
    ]:
        step = int(inp.get("step", 0)) if hasattr(inp, "get") else 0
        results = list(inp.get("results", [])) if hasattr(inp, "get") else []
        final = bool(inp.get("final", False)) if hasattr(inp, "get") else False
        turn_index = int(inp.get("turn_index", 0)) if hasattr(inp, "get") else 0
        fragments = list(inp.get("fragments", [])) if hasattr(inp, "get") else []
        driver_text = inp.get("driver_command") if hasattr(inp, "get") else None
        if driver_text:
            yield PromptComposed(
                text=str(driver_text),
                fragment_seqs=(),
                total_tokens=count_tokens(str(driver_text)),
                strategy=PROMPT_STRATEGY_MODEL_INPUT,
                system="",
            )
            reply = await driver.respond(ModelRequest(prompt=str(driver_text)))
            reply_text, usage = reply.text, reply.usage
            yield ModelReply(
                text=reply_text,
                stop_reason=StopReason.END_TURN,
                usage=_usage_of(usage),
                turn_index=int(inp.get("turn_index", 0)),
                step=0,
            )
            return
        ticket = inp.get("history_ref") if hasattr(inp, "get") else None
        history: list[dict[str, Any]] = []
        if ticket:
            from_seq = int(ticket["from_seq"])
            imported: list[dict[str, Any]] = []
            if from_seq < 0:
                imported = [
                    env for turn in continued_turns or [] for env in turn if env["seq"] >= from_seq
                ]
                from_seq = int(ticket.get("live_from_seq", 0))
            history = imported + [
                env
                for env in read_range(_own_record(), from_seq, ticket["to_seq"], resolve_blobs=True)
                if env.get("kind") in TURN_EVENT_KINDS
            ]

        notices: list[str] = []
        if session_id:
            for n in tasks.drain_ended(session_id) if tasks is not None else ():
                ended = BackgroundTaskEnded(
                    task_id=str(n["task_id"]),
                    command=str(n["command"]),
                    status=str(n["status"]),
                    exit=n["exit"],
                    stopped_because=n["stopped_because"],
                    runtime_s=float(n["runtime_s"]),
                    stdout_tail=str(n["stdout_tail"]),
                    stderr_tail=str(n["stderr_tail"]),
                )
                yield ended
                notices.append(background_notice(ended))
            for run_ended in runs.drain_ended(session_id) if runs is not None else ():
                yield run_ended
                notices.append(run_notice(run_ended))

        trailing_fails = 0
        for r in reversed(results):
            if r.get("ok", True):
                break
            trailing_fails += 1
        wrap_up_reason: str | None = None
        if final:
            wrap_up_reason = "budget reached"
        elif trailing_fails >= _MAX_CONSECUTIVE_FAILS:
            wrap_up_reason = f"tool failed {trailing_fails} times in a row"
        cleared_through = ticket.get("cleared_through") if ticket else None
        system_text, prompt_text, fragment_seqs = compose_model_prompt(
            history=history,
            seed=seed,
            fragments=fragments,
            notices=notices,
            after_message=[],
            system_sources=system_sources,
            cleared_through=cleared_through,
        )
        if ticket and ticket.get("changed", bool(ticket.get("dropped"))):
            dropped = ticket.get("dropped")
            yield TranscriptCompacted(
                strategy=COMPACTION_ROLLING_WINDOW if dropped else COMPACTION_TOOL_OUTPUT_CLEARED,
                dropped_seq_range=(int(dropped[0]), int(dropped[1])) if dropped else None,
                cleared_through_seq=cleared_through,
                kept_seq_start=int(ticket["from_seq"]),
                reason=COMPACTION_REASON_WINDOW_EXCEEDED,
                tokens_before=int(ticket["tokens_before"]),
                tokens_after=int(
                    ticket.get(
                        "tokens_after", count_tokens(system_text) + count_tokens(prompt_text)
                    )
                ),
                token_scale=float(ticket.get("scale", 1.0)),
            )
        if wrap_up_reason is not None:
            last_err = str(results[-1].get("error", "")) if results else ""
            prompt = (
                f"{prompt_text}\n\n"
                + _WRAP_UP_DIRECTIVE.format(reason=wrap_up_reason)
                + (f"\n\nLast error was: {last_err}" if last_err else "")
            )
        elif script is None and tool_mode == ToolMode.TEXT:
            prompt = (
                f"{prompt_text}\n\nTools you MAY use:\n{describe_suite(tools)}\n"
                + _JSON_TOOL_CALL_DIRECTIVE
            )
        else:
            prompt = prompt_text

        yield PromptComposed(
            text=prompt,
            fragment_seqs=fragment_seqs,
            total_tokens=count_tokens(system_text) + count_tokens(prompt),
            strategy=PROMPT_STRATEGY_MODEL_INPUT,
            system=system_text,
        )
        if script is not None and wrap_up_reason is None:
            scripted = _usage_of(
                ModelUsage(
                    model="script", prompt_tokens=0, completion_tokens=0, wall_ms=0, estimated=True
                )
            )
            if step < len(script):
                tool, args = script[step]
                yield ModelReply(
                    text="",
                    stop_reason=StopReason.TOOL_USE,
                    usage=scripted,
                    turn_index=turn_index,
                    step=step,
                )
                yield ToolCall(call_id=f"c{step}", tool=tool, args=list(args), step=step)
            else:
                text = _answer_text_from_results(results)
                yield ModelReply(
                    text=text,
                    stop_reason=StopReason.END_TURN,
                    usage=scripted,
                    turn_index=turn_index,
                    step=step,
                )
            return
        beside_call = ""
        thinking_text = ""
        reported_window: int | None = None
        first_call: int | None = None
        streamed: dict[str, Any] = {}
        if wrap_up_reason is None and tool_mode == ToolMode.NATIVE:
            if callable(getattr(driver, "astream_tools", None)):
                async for stream_frame in _native_stream(
                    driver,
                    prompt,
                    ollama_tools(tools),
                    system_text,
                    turn_index=turn_index,
                    step=step,
                    out=streamed,
                ):
                    yield stream_frame
                message, usage = streamed["message"], streamed["usage"]
            elif isinstance(driver, ToolCallingResponder):
                message, usage = await driver.achat_tools_metered(
                    prompt, ollama_tools(tools), **_system_kw(system_text)
                )
            else:
                message = await driver.achat_tools(  # type: ignore[attr-defined]
                    prompt, ollama_tools(tools), **_system_kw(system_text)
                )
                usage = ModelUsage(
                    model=str(driver.name if isinstance(driver, CommandMetadata) else "driver"),
                    prompt_tokens=len(prompt.split()),
                    completion_tokens=len(str(message.get("content", "")).split()),
                    wall_ms=0,
                    estimated=True,
                )
            kind, chosen = parse_tool_call(message, tools)
            beside_call = str(message.get("content", "") or "")
            if not streamed:
                thinking_text = str(message.get("thinking", "") or "")
        else:
            if _streams(driver):
                box: dict[str, Any] = {}
                async for harness_event in _harness_stream(
                    driver,
                    prompt,
                    system_text,
                    step=step,
                    turn_index=turn_index,
                    out=box,
                    session_id=session_id,
                    mcp_tools=tools
                    if tool_mode == ToolMode.MCP and wrap_up_reason is None
                    else None,
                    channels=channels,
                ):
                    yield harness_event
                reply_text, usage = box["text"], box["usage"]
                reported_window = box.get("context_window")
                first_call = box.get("first_call_prompt_tokens")
            else:
                images: tuple[str, ...] = ()
                if isinstance(driver, VisionCapable) and driver.vision_capable():
                    images = _image_payloads(results, _own_record())
                if callable(getattr(driver, "astream_tools", None)):
                    async for stream_frame in _native_stream(
                        driver,
                        prompt,
                        [],
                        system_text,
                        turn_index=turn_index,
                        step=step,
                        out=streamed,
                        images=images,
                    ):
                        yield stream_frame
                    reply_text = str(streamed["message"]["content"]).strip()
                    usage = streamed["usage"]
                else:
                    reply = await driver.respond(
                        ModelRequest(prompt=prompt, system=system_text, images=images)
                    )
                    reply_text, usage = reply.text, reply.usage
                    thinking_text = reply.thinking
            if wrap_up_reason is None and tool_mode == ToolMode.TEXT:
                kind, chosen = parse_tool_call({"content": reply_text, "tool_calls": []}, tools)
            else:
                kind, chosen = "answer", reply_text
        for frame in thinking_frames(thinking_text, turn_index, step):
            yield frame
        if kind == "tool":
            name, call_args = chosen
            yield ModelReply(
                text=beside_call.strip(),
                stop_reason=StopReason.TOOL_USE,
                usage=_usage_of(usage, reported_window, first_call),
                turn_index=turn_index,
                step=step,
            )
            yield ToolCall(call_id=f"c{step}", tool=name, args=list(call_args), step=step)
            return
        stop = StopReason.WRAP_UP if wrap_up_reason is not None else StopReason.END_TURN
        yield ModelReply(
            text=str(chosen),
            stop_reason=stop,
            usage=_usage_of(usage, reported_window, first_call),
            turn_index=turn_index,
            step=step,
        )

    return lambda: _model


def _answers_reply(ctx: Any) -> bool:
    return bool(ctx.event.payload.get("origin", ToolCallOrigin.REPLY) != ToolCallOrigin.MCP)


def _session_tool_factory(
    tools: dict[str, Tool], session_id: str, channels: McpChannels | None
) -> Callable[[], Any]:
    inner = tool_runner(tools)

    def factory() -> Any:
        run = inner()

        async def run_tool(inp: Any) -> AsyncIterator[ToolResult]:
            async for result in run(inp):
                yield result
                if result.origin == ToolCallOrigin.MCP:
                    out = (
                        result.output
                        if isinstance(result.output, str)
                        else _json_text(result.output)
                    )
                    if channels is not None:
                        channels.deliver(
                            session_id,
                            result.call_id,
                            result.ok,
                            out if result.ok else result.error,
                        )

        return run_tool

    return factory


def _json_text(value: Any) -> str:
    import json

    return json.dumps(value, default=str)


def _streams(driver: object) -> TypeGuard[StreamingResponder]:
    return isinstance(driver, StreamingResponder) and bool(driver.stream_format)


async def _harness_stream(
    driver: StreamingResponder,
    prompt: str,
    system_text: str,
    *,
    step: int,
    turn_index: int,
    out: dict[str, Any],
    session_id: str = "",
    mcp_tools: dict[str, Tool] | None = None,
    channels: McpChannels | None = None,
) -> AsyncIterator[
    HarnessToolCall | HarnessToolResult | ToolCall | ModelThinking | ModelReplyFragment
]:
    import asyncio
    import contextlib
    import time

    from ..agents.command_line.stream_parsers import (
        StreamReply,
        StreamText,
        StreamThinking,
        StreamToolCall,
        StreamToolResult,
        StreamUsage,
    )
    from ..models.harness_streams import calls_substrate_mcp
    from ..agents.model_call import joined_prompt
    from substrate.agents.tools.tool_arguments import named_to_positional
    from .mcp_channel import McpCall

    if system_text and driver.system_channel:
        items = driver.astream(prompt, system=system_text)
    else:
        items = driver.astream(joined_prompt(system_text, prompt))
    started = time.monotonic()
    reply = ""
    counts: StreamUsage | None = None
    done = object()
    merged: asyncio.Queue[Any] = asyncio.Queue()
    offsets = {"thinking": 0, "content": 0}

    async def pump() -> None:
        try:
            async for item in items:
                await merged.put(item)
        except BaseException as e:  # noqa: BLE001 — handed to the reader, which re-raises it
            await merged.put(e)
        else:
            await merged.put(done)

    if mcp_tools is not None and channels is None:
        raise ValueError("a session with MCP tools needs SessionConfig.channels")
    channel_cm = (
        channels.open(session_id, mcp_tools)
        if channels is not None and mcp_tools is not None
        else contextlib.nullcontext()
    )
    with channel_cm as channel:
        forward: asyncio.Task[Any] | None = None
        if channel is not None:

            async def forward_calls() -> None:
                while True:
                    await merged.put(await channel.calls.get())

            forward = asyncio.ensure_future(forward_calls())
        reader = asyncio.ensure_future(pump())
        mcp_n = 0
        echoed: set[str] = set()
        try:
            while True:
                item = await merged.get()
                if item is done:
                    break
                if isinstance(item, BaseException):
                    raise item
                if isinstance(item, McpCall):
                    call_id = f"mcp{step}.{mcp_n}"
                    mcp_n += 1
                    if channel is not None:
                        channel.pending[call_id] = item.reply
                    yield ToolCall(
                        call_id=call_id,
                        tool=item.tool,
                        args=named_to_positional(item.tool, item.arguments, mcp_tools or {}),
                        step=step,
                        origin=ToolCallOrigin.MCP,
                    )
                elif isinstance(item, StreamToolCall) and calls_substrate_mcp(item.tool):
                    echoed.add(item.call_id)
                elif isinstance(item, StreamToolResult) and item.call_id in echoed:
                    pass
                elif isinstance(item, StreamToolCall):
                    yield HarnessToolCall(
                        call_id=item.call_id,
                        tool=item.tool,
                        args=item.args,
                        step=step,
                        turn_index=turn_index,
                    )
                elif isinstance(item, StreamToolResult):
                    yield HarnessToolResult(call_id=item.call_id, ok=item.ok, output=item.output)
                elif isinstance(item, StreamThinking):
                    yield ModelThinking(
                        turn_index=turn_index,
                        step=step,
                        chunk=item.text,
                        offset=offsets["thinking"],
                        eof=False,
                    )
                    offsets["thinking"] += len(item.text)
                elif isinstance(item, StreamText):
                    yield ModelReplyFragment(
                        chunk=item.text,
                        offset=offsets["content"],
                        eof=False,
                        turn_index=turn_index,
                        step=step,
                    )
                    offsets["content"] += len(item.text)
                elif isinstance(item, StreamUsage):
                    counts = item
                elif isinstance(item, StreamReply):
                    reply = item.text
        finally:
            for task in (reader, forward):
                if task is not None and not task.done():
                    task.cancel()
                    with contextlib.suppress(BaseException):
                        await task
    if offsets["thinking"]:
        yield ModelThinking(
            turn_index=turn_index, step=step, chunk="", offset=offsets["thinking"], eof=True
        )
    if offsets["content"]:
        yield ModelReplyFragment(
            chunk="", offset=offsets["content"], eof=True, turn_index=turn_index, step=step
        )
    wall_ms = int((time.monotonic() - started) * 1000)
    name = str(driver.name if isinstance(driver, CommandMetadata) else type(driver).__name__)
    if counts is not None:
        usage = ModelUsage(
            model=name,
            prompt_tokens=counts.prompt_tokens,
            completion_tokens=counts.completion_tokens,
            wall_ms=wall_ms,
            estimated=False,
        )
    else:
        usage = ModelUsage(
            model=name,
            prompt_tokens=len(joined_prompt(system_text, prompt).split()),
            completion_tokens=len(reply.split()),
            wall_ms=wall_ms,
            estimated=True,
        )
    out["text"] = reply
    out["usage"] = usage
    out["context_window"] = counts.context_window if counts is not None else None
    out["first_call_prompt_tokens"] = (
        counts.first_call_prompt_tokens if counts is not None else None
    )


def _system_kw(system_text: str) -> dict[str, str]:
    return {"system": system_text} if system_text else {}


def _usage_of(
    usage: ModelUsage, context_window: int | None = None, first_call: int | None = None
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "model": usage.model,
        "prompt_tokens": usage.prompt_tokens,
        "completion_tokens": usage.completion_tokens,
        "wall_ms": usage.wall_ms,
        "estimated": usage.estimated,
    }
    if context_window:
        out["context_window"] = int(context_window)
    if first_call:
        out["first_call_prompt_tokens"] = int(first_call)
    return out


def _own_record() -> Path:
    root = current_record_root()
    if root is None:
        raise RuntimeError("a session model step ran outside a run; it has no record to read")
    return root


def _image_payloads(results: list[dict[str, Any]], record_root: Path) -> tuple[str, ...]:
    import base64

    from ..kernel.log.blobstore import BlobStore
    from ..kernel.envelope import BlobRef

    out: list[str] = []
    for r in results:
        if not r.get("ok", True):
            continue
        o = r.get("output")
        if not (isinstance(o, dict) and o.get("$blob") and o.get("width") and o.get("height")):
            continue
        data = BlobStore(record_root).get(BlobRef(sha256=o["$blob"], bytes=o["bytes"]))
        out.append(base64.b64encode(data).decode("ascii"))
    return tuple(out)


def _answer_text_from_results(results: list[dict[str, Any]]) -> str:
    if not results:
        return "no result"
    last = results[-1]
    if not last.get("ok", True):
        return f"stopped: {last.get('error', 'tool failed')}"
    return str(last.get("output", ""))


class _Vocab(StrEnum):
    V_RESULTS = "results"
    V_USER_TURNS = "user_turns"
    V_USER_MESSAGES = "user_messages"
    V_RETURNED_TURNS = "returned_turns"
    V_FRAGMENT_COHORT = "fragment_cohort"
    V_SESSION_SETTINGS = "session_settings"
    V_TURN_HISTORY = "turn_history"
    V_TURN_STATE = "turn_state"


_RESULTS: View[list[dict[str, Any]]] = View(
    ViewName(_Vocab.V_RESULTS.value),
    lambda: KindBuffer(ToolResult.__name__),
    lambda raw: list(raw),
)
_USER_TURNS: View[int] = View(
    ViewName(_Vocab.V_USER_TURNS.value), lambda: LiveUserTurns(), lambda raw: int(raw)
)
_USER_MESSAGES: View[list[dict[str, Any]]] = View(
    ViewName(_Vocab.V_USER_MESSAGES.value),
    lambda: KindBuffer(UserMessage.__name__),
    lambda raw: list(raw),
)
_RETURNED_TURNS: View[int] = View(
    ViewName(_Vocab.V_RETURNED_TURNS.value),
    lambda: KindCount(Returned.__name__),
    lambda raw: int(raw),
)
_FRAGMENT_COHORT: View[list[tuple[int, dict[str, Any]]]] = View(
    ViewName(_Vocab.V_FRAGMENT_COHORT.value), lambda: FragmentCohort(), lambda raw: list(raw)
)
_SESSION_SETTINGS: View[dict[str, str]] = View(
    ViewName(_Vocab.V_SESSION_SETTINGS.value), lambda: SessionSettings(), lambda raw: dict(raw)
)
_TURN_HISTORY: View[Any] = View(
    ViewName(_Vocab.V_TURN_HISTORY.value), lambda: TurnHistory(TURN_EVENT_KINDS), lambda raw: raw
)
_TURN_STATE: View[Any] = View(
    ViewName(_Vocab.V_TURN_STATE.value), lambda: TurnStateView(), lambda raw: raw
)

_SESSION_VIEWS: tuple[View[Any], ...] = (
    _RESULTS,
    _USER_TURNS,
    _USER_MESSAGES,
    _RETURNED_TURNS,
    _FRAGMENT_COHORT,
    _SESSION_SETTINGS,
    _TURN_HISTORY,
    _TURN_STATE,
)


def phase_is(phase: Phase) -> Callable[[Ctx[Any]], bool]:
    return lambda c: c[_TURN_STATE].phase is phase


_SESSION_EXTERNAL: tuple[type[Any], ...] = (
    RunStarted,
    ProducerCompleted,
    ProducerFailed,
    ProducerCancelled,
    SessionEndRequested,
    InterruptRequested,
)


def session_topology(config: SessionConfig) -> Topology:
    driver = config.driver
    driver_name = config.driver_name
    driver_context_tokens = config.driver_context_tokens
    seed = config.seed
    tools = config.tools
    per_turn = config.per_turn
    max_turns = config.max_turns
    turn_max_steps = config.turn_max_steps
    session_id = config.session_id
    workspace_path = config.workspace_path
    workspace_shape = config.workspace_shape
    bundle = config.bundle
    parent_session_id = config.parent_session_id
    parent_seq_at_call = config.parent_seq_at_call
    script = config.script
    driver_headroom_frac = config.driver_headroom_frac
    first_turn_user_message = config.first_turn_user_message
    role = config.role
    role_repo_root = config.role_repo_root
    parent_context = config.parent_context
    baseline = config.baseline
    cache_layout = config.cache_layout
    memory = config.memory
    model_class = config.model_class
    mcp = config.mcp
    channels = config.channels
    tasks = config.tasks
    runs = config.runs
    driver_context_source = config.driver_context_source
    length = config.length
    tone = config.tone
    handoff = config.handoff
    language = config.language
    run = config.run
    continued_session = config.continued_session

    if run is not None:
        if first_turn_user_message is not None:
            raise ValueError("a run session's first message comes from its topology")
        from .run import first_message as _run_first_message

        first_turn_user_message = _run_first_message(run)

    harness_driver = _streams(driver)
    claude_driver = (
        isinstance(driver, StreamingResponder) and driver.stream_format == CLAUDE_STREAM_JSON
    )
    continued_turns = _continued_turns(continued_session)
    continued_plan = [(t[0]["seq"], turn_cost(t), output_savings(t)) for t in continued_turns]

    model_is_deterministic = isinstance(driver, DeterministicResponder)

    system_sources: frozenset[str] | None = (
        frozenset(SYSTEM_SOURCES | CACHE_LAYOUT_SOURCES) if cache_layout else None
    )

    try:
        resolved_per_turn = resolve_per_turn(per_turn, bundle)[0]
    except Exception:  # noqa: BLE001 — a bad bundle is reported by session_prompt, not here
        resolved_per_turn = per_turn
    current_settings: dict[str, str] = {
        "driver": driver_name,
        "bundle": bundle or "",
        "per_turn": resolved_per_turn,
    }
    if baseline and baseline.get("date"):
        current_settings["date"] = str(baseline["date"])
    if length is not None:
        current_settings[Control.LENGTH] = length
    if tone is not None:
        current_settings[Control.TONE] = tone
    if handoff is not None:
        current_settings[Control.HANDOFF] = handoff

    _tool_names_frozen: tuple[str, ...] = tuple(sorted(tools.keys()))

    tool_is_deterministic = all(t.deterministic for t in tools.values()) if tools else True

    def _field_of(message: Any, field: str, default: Any) -> Any:
        if isinstance(message, dict):
            return message.get(field, default)
        value = getattr(message, field, default)
        return default if value is None else value

    def _slash_source_of(message: Any) -> str:
        return str(_field_of(message, "slash_source", "") or "")

    def _step_of(c: Ctx[Any]) -> int:
        return int(getattr(c.event, "step", 0) or 0)

    def _continued(message: Any) -> bool:
        return _slash_source_of(message) == CONTINUED_SLASH_SOURCE

    def _turn_index(c: Ctx[Any]) -> int:
        return max(int(c[_USER_TURNS]) - 1, 0)

    def _skill_of(message: Any) -> str | None:
        source = _slash_source_of(message)
        return source[len(SKILL_SLASH_PREFIX) :] if source.startswith(SKILL_SLASH_PREFIX) else None

    def _driver_command_of(message: Any) -> dict[str, str]:
        if _slash_source_of(message) == DRIVER_SLASH_SOURCE:
            return {"driver_command": str(_field_of(message, "text", ""))}
        return {}

    def _pending_changes(c: Ctx[Any]) -> list[dict[str, str]]:
        recorded = c[_SESSION_SETTINGS]
        return [
            {"field": str(f), "old": recorded[f], "new": current_settings[f]}
            for f in SESSION_CHANGE_FIELDS
            if f in recorded and f in current_settings and recorded[f] != current_settings[f]
        ]

    def _turn_message(c: Ctx[Any]) -> dict[str, Any]:
        messages = c[_USER_MESSAGES]
        return dict(messages[-1]) if messages else {}

    def _producer_kind_from_ref(c: Ctx[Any]) -> str | None:
        ref = getattr(c.event, "producer", None)
        return ref.kind if ref is not None else None

    def _prompt_input(c: Ctx[Any]) -> dict[str, Any]:
        fragments = list(c[_FRAGMENT_COHORT])
        state = c[_TURN_HISTORY]
        turns = state.turns
        if not turns:
            return {"fragments": fragments, "history_ref": None}
        imported = (
            continued_plan
            if continued_turns
            and any(
                f.get("source") == PromptSource.CONTINUED_SESSION and f.get("text")
                for _q, f in fragments
            )
            else []
        )
        if imported:
            fragments = [
                (q, f) for q, f in fragments if f.get("source") != PromptSource.CONTINUED_SESSION
            ]
        system_text, head_text, reminder, _seqs = head_block(seed, fragments, system_sources)
        if claude_driver:
            scale = CLAUDE_FACTOR
        elif harness_driver:
            scale = state.first_call_scale or 1.0
        else:
            scale = state.scale
        head_tokens = int(
            (count_tokens(system_text) + count_tokens(head_text) + count_tokens(reminder)) * scale
        )
        planned = list(imported) + [(a, cost, savings) for a, _b, cost, savings in turns]
        plan = plan_history(
            planned,
            head_tokens,
            state.window or driver_context_tokens,
            driver_headroom_frac,
            state.cleared_through,
            scale,
        )
        keep = plan.keep_from
        dropped = (planned[0][0], planned[keep][0] - 1) if keep > 0 else None
        return {
            "fragments": fragments,
            "history_ref": {
                "from_seq": planned[keep][0],
                "live_from_seq": turns[0][0],
                "to_seq": int(c.seq),
                "dropped": list(dropped) if dropped else None,
                "cleared_through": plan.cleared_through,
                "tokens_before": plan.tokens_before,
                "tokens_after": plan.tokens_after,
                "scale": scale,
                "changed": (plan.cleared_through, dropped)
                != (state.cleared_through, state.dropped),
            },
        }

    def _continue_input(c: Ctx[Any], *, final: bool) -> dict[str, Any]:
        this_turn_count = _step_of(c) + 1
        session_results = list(c[_RESULTS])
        return {
            "step": _step_of(c) + 1,
            "results": session_results[-this_turn_count:] if this_turn_count > 0 else [],
            "final": final,
            "turn_index": _turn_index(c),
            **_prompt_input(c),
        }

    def _answers_reply(c: Ctx[Any]) -> bool:
        return getattr(c.event, "origin", ToolCallOrigin.REPLY) != ToolCallOrigin.MCP

    def _turn_open(c: Ctx[Any]) -> bool:
        return int(c[_RETURNED_TURNS]) < int(c[_USER_TURNS])

    def _final_reply(c: Ctx[Any]) -> bool:
        return getattr(c.event, "stop_reason", "") != StopReason.TOOL_USE and _turn_open(c)

    session_started_producer: Producer[Any, Any] = Producer(
        _session_started_factory(
            session_id=session_id,
            seed=seed,
            driver_name=driver_name,
            driver_context_tokens=driver_context_tokens,
            tool_names=_tool_names_frozen,
            workspace_path=workspace_path,
            workspace_shape=workspace_shape,
            bundle=bundle,
            parent_session_id=parent_session_id,
            parent_seq_at_call=parent_seq_at_call,
            driver_command=tuple(
                str(a) for a in (driver.command if isinstance(driver, CommandMetadata) else ())
            ),
            baseline=baseline,
            model_class=model_class,
            driver_context_source=driver_context_source,
            length=length or "",
            tone=tone or "",
            handoff=handoff or "",
        )(),
        (SessionStarted,),
        name=SessionProducerKind.SESSION_STARTED,
        deterministic=True,
    )
    model_producer: Producer[Any, Any] = Producer(
        _model_factory(
            driver=driver,
            system_sources=system_sources,
            script=script,
            seed=seed,
            driver_context_tokens=driver_context_tokens,
            driver_headroom_frac=driver_headroom_frac,
            tools=tools,
            session_id=session_id,
            mcp=mcp,
            channels=channels,
            tasks=tasks,
            runs=runs,
            continued_turns=continued_turns,
        )(),
        (
            ToolCall,
            ModelReply,
            TranscriptCompacted,
            BackgroundTaskEnded,
            TopologyRunEnded,
            PromptComposed,
            HarnessToolCall,
            HarnessToolResult,
            ModelThinking,
            ModelReplyFragment,
        ),
        name=SessionProducerKind.MODEL,
        deterministic=model_is_deterministic,
    )

    def _tool_state() -> Any:
        return _session_tool_factory(tools, session_id, channels)()

    tool_producer: Producer[Any, Any] = Producer(
        _tool_state(),
        (ToolResult,),
        name=SessionProducerKind.TOOL,
        deterministic=tool_is_deterministic,
        state=_tool_state,
    )
    return_producer: Producer[Any, Any] = Producer(
        _return_factory()(), (Returned,), name=SessionProducerKind.RETURN, deterministic=True
    )
    session_end_producer: Producer[Any, Any] = Producer(
        _session_end_factory()(),
        (SessionEnded,),
        name=SessionProducerKind.SESSION_END,
        deterministic=True,
    )

    seed_tokens = count_tokens(seed) + count_tokens(resolved_per_turn)
    seed_warning = (
        SessionWarning(
            session_id=session_id,
            kind=SessionWarningKind.SEED_ALONE_EXCEEDS,
            seed_tokens=seed_tokens,
            driver_context_tokens=driver_context_tokens,
        )
        if seed_tokens > int(driver_context_tokens * 0.6)
        else None
    )
    sources = session_prompt_sources(
        role=role,
        role_repo_root=role_repo_root,
        bundle=bundle,
        parent_context=parent_context,
        tools=tools,
        baseline=baseline,
        per_turn=per_turn,
        memory=memory,
        length=length,
        tone=tone,
        handoff=handoff,
    )
    session_prompt_producer: Producer[Any, Any] = Producer(
        session_prompt_producer_factory(
            session_id=session_id,
            sources=sources,
            seed_warning=seed_warning,
            continued_session=continued_session,
        )(),
        (
            PromptFragment,
            SessionWarning,
            SessionChanged,
            UserMessage,
            ModelReply,
            HarnessToolCall,
            HarnessToolResult,
        ),
        name=SessionProducerKind.SESSION_PROMPT,
        deterministic=True,
    )

    first_message_producer: Producer[Any, Any] | None = None
    if first_turn_user_message is not None:
        first_message_producer = Producer(
            _first_message_factory(first_turn_user_message)(),
            (UserMessage,),
            name=SessionProducerKind.FIRST_MESSAGE,
            deterministic=True,
        )

    interrupt_fragment_producer: Producer[Any, Any] = Producer(
        interrupt_fragment_producer_factory()(),
        (PromptFragment,),
        name=SessionProducerKind.INTERRUPT_FRAGMENT,
        deterministic=True,
    )
    skill_fragment_producer: Producer[Any, Any] = Producer(
        skill_fragment_producer_factory(
            session_id=session_id, repo_root=role_repo_root, model_class=model_class
        )(),
        (PromptFragment, SessionWarning),
        name=SessionProducerKind.SKILL_FRAGMENT,
        deterministic=True,
    )

    language_producer: Producer[Any, Any] | None = None
    if language:
        language_producer = Producer(
            language_producer_factory(_own_record)(),
            (LanguageProfile, LanguageDrift),
            name=SessionProducerKind.LANGUAGE,
            deterministic=True,
        )

    triggers: list[Trigger[Any, Any]] = []

    triggers.append(
        Trigger(
            on=RunStarted,
            start=session_started_producer,
            input=lambda c: {},
            name=SessionProducerKind.SESSION_STARTED,
            policy=PerEvent(),
        )
    )
    triggers.append(
        Trigger(
            on=UserMessage,
            start=session_prompt_producer,
            when=lambda c: not _continued(c.event) and bool(_pending_changes(c)),
            input=lambda c: {
                "changes": _pending_changes(c),
                "only": sorted(
                    {
                        str(source)
                        for ch in _pending_changes(c)
                        for source in _REWRITTEN_ON_CHANGE.get(ch["field"], ())
                    }
                ),
                "generation": int(c.seq),
            },
            name=SessionTriggerId.SESSION_PROMPT_ON_USER_MESSAGE_CHANGE,
            policy=PerEvent(),
        )
    )
    if first_message_producer is not None:
        triggers.append(
            Trigger(
                on=(ProducerCompleted, ProducerFailed),
                start=first_message_producer,
                when=lambda c: (
                    _producer_kind_from_ref(c) == SessionProducerKind.SESSION_PROMPT
                    and int(c[_USER_TURNS]) == 0
                ),
                input=lambda c: {},
                name=SessionTriggerId.FIRST_MESSAGE_ON_SESSION_PROMPT,
                policy=Once(),
            )
        )
    triggers.append(
        Trigger(
            on=UserMessage,
            start=skill_fragment_producer,
            when=lambda c: _skill_of(c.event) is not None and not _pending_changes(c),
            input=lambda c: {"name": _skill_of(c.event)},
            name=SessionTriggerId.SKILL_FRAGMENT_ON_USER_MESSAGE,
            policy=PerEvent(),
        )
    )
    triggers.append(
        Trigger(
            on=(ProducerCompleted, ProducerFailed),
            start=skill_fragment_producer,
            when=lambda c: (
                phase_is(Phase.SESSION_PROMPT)(c)
                and int(c[_USER_TURNS]) > 0
                and _skill_of(_turn_message(c)) is not None
            ),
            input=lambda c: {"name": _skill_of(_turn_message(c))},
            name=SessionTriggerId.SKILL_FRAGMENT_ON_SESSION_PROMPT_CHANGE,
            policy=PerEvent(),
        )
    )
    triggers.append(
        Trigger(
            on=(ProducerCompleted, ProducerFailed),
            start=model_producer,
            when=lambda c: (
                phase_is(Phase.SESSION_PROMPT)(c)
                and int(c[_USER_TURNS]) > 0
                and _skill_of(_turn_message(c)) is None
            ),
            input=lambda c: {
                "step": 0,
                "results": [],
                "final": False,
                "turn_index": _turn_index(c),
                **_driver_command_of(_turn_message(c)),
                **_prompt_input(c),
            },
            name=SessionTriggerId.MODEL_ON_SESSION_PROMPT_CHANGE,
            policy=PerEvent(),
        )
    )
    triggers.append(
        Trigger(
            on=(ProducerCompleted, ProducerFailed),
            start=model_producer,
            when=phase_is(Phase.SKILL_FRAGMENT),
            input=lambda c: {
                "step": 0,
                "results": [],
                "final": False,
                "turn_index": _turn_index(c),
                **_prompt_input(c),
            },
            name=SessionTriggerId.MODEL_ON_SKILL_FRAGMENT,
            policy=PerEvent(),
        )
    )
    triggers.append(
        Trigger(
            on=ToolCall,
            start=tool_producer,
            input=lambda c: {
                "call_id": c.event.call_id,
                "tool": c.event.tool,
                "args": list(c.event.args),
                "step": int(c.event.step),
                "origin": c.event.origin,
            },
            name=SessionTriggerId.TOOL_ON_TOOL_CALL,
            policy=PerEvent(),
        )
    )
    triggers.append(
        Trigger(
            on=ToolResult,
            start=model_producer,
            when=lambda c: _answers_reply(c) and _step_of(c) + 1 < turn_max_steps,
            input=lambda c: _continue_input(c, final=False),
            name=SessionTriggerId.MODEL_ON_TOOL_RESULT,
            policy=PerEvent(),
        )
    )
    triggers.append(
        Trigger(
            on=ToolResult,
            start=model_producer,
            when=lambda c: _answers_reply(c) and _step_of(c) + 1 >= turn_max_steps,
            input=lambda c: _continue_input(c, final=True),
            name=SessionTriggerId.MODEL_WRAP_UP_ON_TOOL_RESULT,
            policy=PerEvent(),
        )
    )
    if language and language_producer is not None:
        triggers.append(
            Trigger(
                on=ModelReply,
                start=language_producer,
                when=_final_reply,
                input=lambda c: language_input(
                    _turn_index(c),
                    c[_TURN_HISTORY].turns[-1][0],
                    int(c.seq),
                ),
                name=SessionTriggerId.LANGUAGE_ON_REPLY,
                policy=PerEvent(),
            )
        )
        triggers.append(
            Trigger(
                on=(ProducerCompleted, ProducerFailed),
                start=return_producer,
                when=phase_is(Phase.LANGUAGE),
                input=lambda c: {
                    "turn_index": _turn_index(c),
                    "reason": ReturnReason.REPLIED,
                },
                name=SessionTriggerId.RETURN_ON_LANGUAGE,
                policy=PerEvent(),
            )
        )
    triggers.append(
        Trigger(
            on=ModelReply,
            start=return_producer,
            when=lambda c: not language and _final_reply(c),
            input=lambda c: {
                "turn_index": _turn_index(c),
                "reason": ReturnReason.REPLIED,
            },
            name=SessionTriggerId.RETURN_ON_REPLY,
            policy=PerEvent(),
        )
    )
    triggers.append(
        Trigger(
            on=ProducerFailed,
            start=return_producer,
            when=lambda c: (
                _producer_kind_from_ref(c) == SessionProducerKind.MODEL and _turn_open(c)
            ),
            input=lambda c: {
                "turn_index": _turn_index(c),
                "reason": ReturnReason.MODEL_ERROR,
                "detail": str(getattr(c.event, "error", "") or ""),
            },
            name=SessionTriggerId.RETURN_ON_MODEL_ERROR,
            policy=PerEvent(),
        )
    )
    triggers.append(
        Trigger(
            on=ProducerCancelled,
            start=return_producer,
            when=lambda c: (
                _producer_kind_from_ref(c) in (SessionProducerKind.MODEL, SessionProducerKind.TOOL)
                and _turn_open(c)
            ),
            input=lambda c: {
                "turn_index": _turn_index(c),
                "reason": ReturnReason.INTERRUPTED,
            },
            name=SessionTriggerId.RETURN_ON_INTERRUPT,
            policy=PerEvent(),
        )
    )
    triggers.append(
        Trigger(
            on=UserMessage,
            start=model_producer,
            when=lambda c: (
                not _continued(c.event) and _skill_of(c.event) is None and not _pending_changes(c)
            ),
            input=lambda c: {
                "step": 0,
                "results": [],
                "final": False,
                "turn_index": _turn_index(c),
                **_driver_command_of(c.event),
                **_prompt_input(c),
            },
            name=SessionTriggerId.MODEL_ON_USER_MESSAGE,
            policy=PerEvent(),
        )
    )
    triggers.append(
        Trigger(
            on=InterruptRequested,
            start=interrupt_fragment_producer,
            input=lambda c: {
                "tier": c.event.tier,
                "source": c.event.source,
            },
            name=SessionTriggerId.INTERRUPT_FRAGMENT_ON_INTERRUPT_REQUEST,
            policy=PerEvent(),
        )
    )
    triggers.append(
        Trigger(
            on=UserMessage,
            start=session_end_producer,
            when=lambda c: (
                not _continued(c.event) and str(c.event.text).strip() == END_ON_EXIT_SENTINEL
            ),
            input=lambda c: {
                "reason": SessionEndReason.USER_EXIT,
                "total_turns": _turn_index(c) + 1,
            },
            name=SessionTriggerId.END_ON_EXIT,
            policy=Once(),
        )
    )
    triggers.append(
        Trigger(
            on=UserMessage,
            start=session_end_producer,
            when=lambda c: not _continued(c.event) and int(c[_USER_TURNS]) > max_turns,
            input=lambda c: {
                "reason": SessionEndReason.TURN_CAP,
                "total_turns": int(c[_USER_TURNS]) - 1,
            },
            name=SessionTriggerId.END_ON_TURN_CAP,
            policy=Once(),
        )
    )
    triggers.append(
        Trigger(
            on=SessionEndRequested,
            start=session_end_producer,
            input=lambda c: {
                "reason": (
                    SessionEndReason(str(c.event.source))
                    if c.event.source
                    in (SessionEndReason.DAEMON_SHUTDOWN, SessionEndReason.CALLER_STOP)
                    else SessionEndReason.USER_END
                ),
                "total_turns": int(c[_USER_TURNS]),
            },
            name=SessionTriggerId.END_ON_END_REQUEST,
            policy=Once(),
        )
    )

    producers: list[Producer[Any, Any]] = [
        session_started_producer,
        model_producer,
        tool_producer,
        return_producer,
        session_end_producer,
        session_prompt_producer,
    ]
    if first_message_producer is not None:
        producers.append(first_message_producer)
    producers.append(interrupt_fragment_producer)
    producers.append(skill_fragment_producer)
    if language_producer is not None:
        producers.append(language_producer)

    termination = config.termination
    if run is not None:
        from .run import compose_run

        run_fragment = compose_run(run, own_record=_own_record)
        producers.extend(run_fragment.producers)
        triggers.extend(run_fragment.triggers)
        if termination is None:
            termination = any_of(
                finalise_on(ReportWritten.__name__), finalise_on(SessionEnded.__name__)
            )
    elif termination is None:
        termination = any_of(
            pause_await_input(
                when=lambda tctx: tctx.event is not None and tctx.event.kind == Returned.__name__,
                resume_condition=UserMessage.__name__,
            ),
            finalise_on(SessionEnded.__name__),
        )
    _refuse_all_completed(termination)

    return Topology(
        producers=tuple(producers),
        views=_SESSION_VIEWS,
        triggers=tuple(triggers),
        initial=(Initial(session_prompt_producer, {}),),
        termination=termination,
        baseline=baseline or {},
        external=_SESSION_EXTERNAL,
    )


from substrate.agents.tool_loop.events import FinalAnswer, ToolCall, ToolResult  # noqa: E402
from .language_producer import language_input, language_producer_factory  # noqa: E402  # K310
from .interrupt_fragment_producer import (  # noqa: E402  # phase 8 item 7
    interrupt_fragment_producer_factory,
)
from .session_prompt_producer import (  # noqa: E402
    resolve_per_turn,
    session_prompt_producer_factory,
    session_prompt_sources,
)
from .skills import skill_fragment_producer_factory  # noqa: E402
from ..agents.token_count import CLAUDE_FACTOR, count_tokens  # noqa: E402
from .turn import Phase  # noqa: E402  # the phase the Triggers read via phase_is
from .transcript import (  # noqa: E402
    TURN_EVENT_KINDS,
    _group_by_turn,
    compose_model_prompt,
    head_block,
    output_savings,
    plan_history,
    resolve_driver_context,
    resolve_driver_context_tokens,
    turn_cost,
)
from .views import (  # noqa: E402
    FragmentCohort,
    LiveUserTurns,
    SessionSettings,
    TurnHistory,
    TurnStateView,
)

__all__ = [
    "Attachment",
    "BackgroundTaskEnded",
    "ReportWritten",
    "TopologyRunEnded",
    "TopologyRunStarted",
    "LanguageDrift",
    "LanguageProfile",
    "FinalAnswer",
    "ModelReply",
    "ModelThinking",
    "Park",
    "Returned",
    "PromptComposed",
    "PromptFragment",
    "SessionEnded",
    "SessionEndRequested",
    "InterruptRequested",
    "FileWritten",
    "SessionChanged",
    "HarnessToolCall",
    "HarnessToolResult",
    "SessionStarted",
    "SessionWarning",
    "ToolCall",
    "ToolResult",
    "TranscriptCompacted",
    "UserMessage",
    "resolve_driver_context",
    "resolve_driver_context_tokens",
    "session_topology",
]
