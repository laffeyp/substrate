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

from msgspec import Struct

from ... import api
from ...adapters import (
    DeterministicResponder,
    DriverMetadata,
    Responder,
    ModelRequest,
    ModelUsage,
    StreamingResponder,
    ToolCallingResponder,
    VisionCapable,
)
from ...adapters.harness_streams import CLAUDE_STREAM_JSON
from ...declaration import Ctx, Initial, Producer, Topology, Trigger, View, ViewName
from ...kernel.policies import TerminationPolicy
from ...lifecycle import ProducerCancelled, ProducerCompleted, ProducerFailed, RunStarted
from ..tool_loop import _tool_factory as _tool_loop_tool_factory
from ..tool_loop.background import TaskStatus
from ..tool_loop.kinds import TOOL_RESULT, ToolCallOrigin
from ..tool_loop.tools import Tool, ollama_tools, parse_tool_call, suite_describe
from ...language.drift import Direction
from ...constants import BLOB_THRESHOLD_BYTES
from .vocabulary import (
    CONTINUED_SLASH_SOURCE,
    Attachment,
    REPORT_WRITTEN,
    RunOutcome,
    RunSession,
    Control,
    LanguagePairing,
    LanguageStream,
    PromptSource,
    COMPACTION_REASON_WINDOW_EXCEEDED,
    COMPACTION_ROLLING_WINDOW,
    COMPACTION_TOOL_OUTPUT_CLEARED,
    END_ON_EXIT_SENTINEL,
    CACHE_LAYOUT_SOURCES,
    SKILL_SLASH_PREFIX,
    DRIVER_SLASH_SOURCE,
    SYSTEM_SOURCES,
    RETURNED,
    PROMPT_STRATEGY_MODEL_INPUT,
    PRODUCER_KIND_FIRST_MESSAGE,
    PRODUCER_KIND_INTERRUPT_FRAGMENT,
    PRODUCER_KIND_SKILL_FRAGMENT,
    PRODUCER_KIND_MODEL,
    PRODUCER_KIND_LANGUAGE,
    PRODUCER_KIND_RETURN,
    PRODUCER_KIND_SESSION_END,
    PRODUCER_KIND_SESSION_PROMPT,
    PRODUCER_KIND_SESSION_STARTED,
    PRODUCER_KIND_TOOL,
    SESSION_ENDED,
    TRIGGER_ID_MODEL_ON_TOOL_RESULT,
    TRIGGER_ID_INTERRUPT_FRAGMENT_ON_INTERRUPT_REQUEST,
    TRIGGER_ID_END_ON_TURN_CAP,
    TRIGGER_ID_END_ON_EXIT,
    TRIGGER_ID_END_ON_END_REQUEST,
    TRIGGER_ID_FIRST_MESSAGE_ON_SESSION_PROMPT,
    TRIGGER_ID_MODEL_ON_SESSION_PROMPT_CHANGE,
    TRIGGER_ID_SESSION_PROMPT_ON_USER_MESSAGE_CHANGE,
    TRIGGER_ID_SKILL_FRAGMENT_ON_SESSION_PROMPT_CHANGE,
    SESSION_CHANGE_FIELDS,
    TRIGGER_ID_MODEL_ON_SKILL_FRAGMENT,
    TRIGGER_ID_SKILL_FRAGMENT_ON_USER_MESSAGE,
    TRIGGER_ID_MODEL_ON_USER_MESSAGE,
    TRIGGER_ID_RETURN_ON_INTERRUPT,
    TRIGGER_ID_RETURN_ON_MODEL_ERROR,
    TRIGGER_ID_LANGUAGE_ON_REPLY,
    TRIGGER_ID_RETURN_ON_LANGUAGE,
    TRIGGER_ID_RETURN_ON_REPLY,
    TRIGGER_ID_TOOL_ON_TOOL_CALL,
    TRIGGER_ID_MODEL_WRAP_UP_ON_TOOL_RESULT,
    USER_MESSAGE,
    ReturnReason,
    StopReason,
    SessionEndReason,
    ToolMode,
    SessionWarningKind,
)


if TYPE_CHECKING:
    from .config import SessionConfig
    from ..runs.hold import RunTable
    from ..tool_loop.background import TaskTable
    from .mcp_channel import McpChannels


def _refuse_all_completed(policy: TerminationPolicy) -> None:
    """Reject a policy that cannot decide across a pause and resume (`all_completed`), at any
    nesting depth. Walks the composed policy's members (lens F097: it used to match the name
    string). See `policies.py::all_completed` for why a pausable topology on it hangs on resume.
    """
    if any(not leaf.resumable for leaf in policy.leaves()):
        raise api.RegistrationError(
            "session_topology termination policy contains `all_completed` "
            f"(name={policy.name!r}). A pausable topology on all_completed hangs on "
            "resume — the paused Producer's ProducerStarted has no durable end, so "
            "started > ended forever. See kernel/policies.py::all_completed. Compose "
            "with quiescence or threshold_count instead."
        )


# Event Structs — the session vocabulary (`substrate/process/signals/session-vocabulary.md`,
# v0.1 of 2026-08-25 through the § O addendum). Every Struct is frozen; every kind name is
# application-scoped (no reserved `substrate.` prefix) and listed in `vocabulary.SESSION_KINDS`.


class SessionStarted(Struct, frozen=True):
    session_id: str
    seed: str
    driver_model: str
    driver_context_tokens: int
    tool_suite: tuple[str, ...]
    workspace_path: str
    workspace_shape: str
    bundle: str | None
    baseline: dict[str, Any]
    parent_session_id: str | None
    parent_seq_at_call: int | None
    # Session vocabulary § P.8: a CLI driver's argv before the system text and prompt.
    driver_command: tuple[str, ...] = ()
    # Session vocabulary § P.7 (K278): harness_agent | large | small; empty before v0.4.
    model_class: str = ""
    # § S.9: where driver_context_tokens came from (probed, fixed, cli_settings, documented,
    # config, default); empty before v0.7.
    driver_context_source: str = ""
    # § T (K296): the Length and Tone positions the session opened with; empty before v0.8.
    length: str = ""
    tone: str = ""
    handoff: str = ""  # v0.15 (§ Y, K334): the Handoff position; empty before it


class UserMessage(Struct, frozen=True, omit_defaults=True):
    text: str
    turn_index: int
    assembled_prompt: str
    slash_source: str | None
    # § AC (K344): left out of the record when empty, so a message with none encodes as before.
    attachments: tuple[Attachment, ...] = ()


class ModelReply(Struct, frozen=True):
    """One per model call (vocabulary § K.1). `stop_reason`: `end_turn` (the model answered),
    `tool_use` (a ToolCall follows; `text` is whatever the model said beside the call) or
    `wrap_up` (the step budget or repeated tool failures forced a plain answer). `usage` is the
    call's ModelUsage (`model`, `prompt_tokens`, `completion_tokens`, `wall_ms`, `estimated`)."""

    text: str
    stop_reason: str
    usage: dict[str, Any]
    turn_index: int
    step: int


class ModelThinking(Struct, frozen=True):
    """The model's separate thinking output, written by the model producer before the step's
    `ModelReply` (session vocabulary § AI, v0.24; sprint 554). A thinking-capable model writes its
    reasoning to `message.thinking` beside `content`; the one-shot call used to drop it. The text
    arrives whole on a single-shot response, so the producer emits one frame when it is under
    `BLOB_THRESHOLD_BYTES`, and splits only when it is larger. `offset` is the running sum of prior
    `chunk` lengths, starting at 0; exactly one frame has `eof: true` and it is last."""

    turn_index: int
    step: int
    chunk: str
    offset: int
    eof: bool


def thinking_frames(thinking: str, turn_index: int, step: int) -> list[ModelThinking]:
    """Split the provider's thinking text into `ModelThinking` frames (§ AI). The text arrives whole
    on a single-shot response: one frame under `BLOB_THRESHOLD_BYTES`, larger text split into
    ≤64 KiB chunks, each carrying its running byte `offset`; the last frame has `eof: true`. An
    empty string yields no frames, so a driver that produced no thinking writes nothing."""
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


class BackgroundTaskEnded(Struct, frozen=True):
    """A bash background task of this session ended without the model stopping it (UI sprint 104).
    Written by the model producer before the step that tells the model, so the record shows what
    the model was told and when."""

    task_id: str
    command: str
    status: str  # a TaskStatus value: exited or stopped (a str on the record)
    exit: int | None
    stopped_because: str | None
    runtime_s: float
    stdout_tail: str
    stderr_tail: str


def background_notice(e: BackgroundTaskEnded) -> str:
    """The one line the model reads about an ended task."""
    how = (
        f"exited {e.exit}"
        if e.status == TaskStatus.EXITED
        else f"was stopped ({e.stopped_because})"
    )
    tail = (e.stdout_tail + e.stderr_tail).strip()[-300:]
    last = f"; last output: {tail}" if tail else ""
    return f"[background task {e.task_id} ({e.command[:120]}) {how} after {e.runtime_s:g} s{last}]"


class Park(Struct, frozen=True):
    """Records before v0.3 ended a turn with Park (vocabulary § K.2); the session now writes
    Returned. Kept so readers and fixtures can build and decode the old shape."""

    awaiting: str
    turn_index: int
    reason: str
    # On an old record's `reason=model_error`, the provider's error text; empty otherwise.
    detail: str = ""


class Returned(Struct, frozen=True):
    """The turn is over and control is back with the user (vocabulary § K.2; replaces Park).
    `reason`: `replied`, `model_error` (with the error in `detail`) or `interrupted`."""

    turn_index: int
    reason: str
    detail: str = ""


class SessionEnded(Struct, frozen=True):
    reason: str
    total_turns: int


class SessionEndRequested(Struct, frozen=True):
    session_id: str
    source: str


# Phase 8 item 6 (2026-09-14): the envelope the daemon writes to the record when
# SessionRegistry.interrupt(tier="soft") is called while a tool runs. The run is not paused, so
# the daemon cannot use Runtime.resume(resume_event=...); it writes this envelope to the live
# record instead. `interrupt-fragment-on-interrupt-request` starts `interrupt_fragment`, whose
# PromptFragment the model reads on its next step, beside the tool result; the model then answers
# rather than starting another tool.
class InterruptRequested(Struct, frozen=True):
    session_id: str
    tier: str  # "soft" — hard cancels a producer and needs no envelope
    source: str  # "daemon:interrupt-soft" or a delegate's caller


# Session vocabulary § AB (v0.17, editor shared item 0(d)): a file a view wrote. The daemon writes it
# through SessionRegistry.append_event, during a turn (Runtime.inject_event) or between turns
# (api.append_at_rest). Recorded only: no trigger subscribes, so the model's turn does not change.
class FileWritten(Struct, frozen=True):
    path: str  # workspace-relative, as the workspace file API names it
    old_text: str | None  # the file before the write; None when the write created it
    new_text: str  # the file after the write
    view: str  # the view that wrote it, e.g. "editor"


# Session vocabulary § P.4 (K274). The model step writes one on the first step of a turn for each
# of the session's driver, bundle, per_turn and date that differs from the last recorded value; the
# daemon rebuilds the topology from the manifest every turn, so a PATCH or `/model` shows here.
class SessionChanged(Struct, frozen=True):
    field: str  # "driver" | "bundle" | "per_turn" | "date"
    old: str
    new: str


# Session vocabulary § Q (K282, K286). A harness driver's call to one of its OWN tools during one
# model step, read from its stream. Substrate's tools, called over MCP, are Substrate's ToolCall.
# Neither kind here starts a producer; the step that wrote them still ends with its ModelReply.
class HarnessToolCall(Struct, frozen=True):
    call_id: str
    tool: str
    args: dict[str, Any]
    step: int
    turn_index: int


class HarnessToolResult(Struct, frozen=True):
    call_id: str
    ok: bool
    output: str


class SessionWarning(Struct, frozen=True):
    """Written by `session_prompt` at session open (vocabulary § E, § J, § N).

    `seed_alone_exceeds` carries `seed_tokens` and `driver_context_tokens`.
    `fragment_source_failed` carries `source_name`, the prompt source that raised (records before
    v0.3.3 name the failed producer kind instead), and `detail`, the error."""

    session_id: str
    kind: str
    seed_tokens: int
    driver_context_tokens: int
    source_name: str | None = None
    detail: str | None = None


# v0.2 additions (session-vocabulary.md § I, sprint 058; § L, K261). `PromptFragment` is written
# by `session_prompt` (one per session-open source) and by `interrupt_fragment`. `PromptComposed`
# is written by the `model` producer once per model call: the exact text the driver reads, and the
# seqs of the fragments it used.


class PromptFragment(Struct, frozen=True):
    source: str  # one of session/vocabulary.py::PROMPT_SOURCES
    text: str
    precedence: int
    provenance: dict[str, Any]


class PromptComposed(Struct, frozen=True):
    text: str
    fragment_seqs: tuple[int, ...]
    total_tokens: int
    strategy: (
        str  # "model_input" since K261 (PROMPT_STRATEGY_MODEL_INPUT); "precedence_join" before
    )
    # Session vocabulary v0.4 (§ P.3): the text sent on the driver's system channel. `system`
    # and `text` together are what the driver read. Records before v0.4 have none.
    system: str = ""


# Session vocabulary v0.11 (§ W.2, K309): one text's measures, or one turn's relation, recorded by the
# `language` producer between a turn's final reply and Returned.
class LanguageProfile(Struct, frozen=True):
    stream: LanguageStream
    turn_index: int
    source_seq: int  # the measured UserMessage or ModelReply; for a relation, the final reply
    step: int | None  # the reply's step (stream "model" only)
    pairing: LanguagePairing | None  # stream "relation" only
    library: str
    preprocessing: str
    instrument_sha256: str  # parameters, window minimums, lexicon versions and compressor
    measures: dict[str, float | None]


# § W.2: a change the Page-Hinkley detector found on the newest value of one stream's series.
class LanguageDrift(Struct, frozen=True):
    stream: LanguageStream
    measure: str  # one of substrate.language.drift.WATCHED
    direction: Direction
    statistic: float  # in warm-up standard deviations
    source_seq: int  # the text whose value raised it
    series_length: int
    delta: float
    threshold: float
    warmup: int


# § Z (v0.14): topology runs. A run session's report, and the run's start and end in its caller's
# record. Their payload part RunSession is in the vocabulary.
class ReportWritten(Struct, frozen=True):
    outcome: RunOutcome
    reply: str  # the session's last words
    files: list[str]  # changed in its worktree since it began, committed or not
    branch: str | None  # null when its worktree is detached
    commits: list[str]


class TopologyRunStarted(Struct, frozen=True):
    run_id: str
    topology: str
    call_seq: int  # the caller's ToolCall
    sessions: list[RunSession]


class TopologyRunEnded(Struct, frozen=True):
    run_id: str
    topology: str
    outcome: RunOutcome
    report_seq: int | None
    report: ReportWritten | None


# The core producer bodies. The model producer reads the just-appended UserMessage /
# ToolResult and yields ModelReply (and a ToolCall after a `tool_use` reply). The tool producer
# is verbatim from `tool_loop` — same tool seam, same error-as-observation discipline.
# return and session_end each yield one Struct and complete; both declared
# `deterministic=True` because the emission depends only on the trigger input.


_MAX_CONSECUTIVE_FAILS = 3

# K274: the sources a SessionChanged of each field writes again.
_REWRITTEN_ON_CHANGE: dict[str, tuple[str, ...]] = {
    "bundle": ("bundle_style", "bundle_methodology", "per_turn"),
    "per_turn": ("per_turn",),
    # § T (K296), § Y (K334): any control changed writes the `control` source again.
    **{control: (PromptSource.CONTROL,) for control in Control},
}


# The model step's two directives. Wrap-up is decided inside the model step (`final=True` from
# `model-wrap-up-on-tool-result`, or _MAX_CONSECUTIVE_FAILS trailing tool failures), where no
# fragment producer can see it, so the text lives here rather than in a fragment.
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
    """Sprint 240 — the SessionStarted instrument's producer body.

    Fires exactly once on `substrate.RunStarted`, yields one SessionStarted
    envelope with every field the topology's caller passed in (the daemon
    at `substrate/session_registry.py::SessionRegistry.turn_sync`, or a
    delegate-side callable). The `session_id`, `seed`, and driver identity
    are all present at topology build time — the closure captures them.

    Closes the gap REVIEW-2026-08-28-piece-g-full SDD-1 named: the SessionStarted Struct existed
    for two months without an emit site. The UI's session controller reads it off the record
    like every other session kind.
    """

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
    """The `first_message` producer (sprint 217a; `session_open` before K263): writes the first
    turn's UserMessage on a fresh record, so `model-on-user-message` starts the first model call
    from `Runtime.run`. (A `Runtime.resume` on an empty record would skip `substrate.RunStarted`:
    `_resume_bootstrap` sees `max_seq == -1` and opens no run.)

    Registered when `session_topology(first_turn_user_message=...)` is set (the daemon path);
    absent on the delegate and CI paths, whose first UserMessage arrives as a resume event.
    """

    async def _first_message(_inp: Any) -> AsyncIterator["UserMessage"]:
        yield user_message

    return lambda: _first_message


def _continued_turns(continued: dict[str, Any] | None) -> list[list[dict[str, Any]]]:
    """§ AH (K353): a continued conversation's turns as the history groups them, for a record
    written under v0.19-v0.20, which holds the conversation as one `continued_session` fragment.
    The events are those § AF writes; the window numbers them from -M (the oldest) to -1 in seq,
    below every seq of the record, as their turns run from -N to -1 in `turn_index`."""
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
    """Model Producer body: build the prompt, record it, send it, record the reply (K261).

    Each firing builds the whole prompt with `transcript.compose_model_prompt` from the turn
    history view, the session's prompt fragments (the reminder line among them) and this step's
    state, writes it as
    `PromptComposed`, and sends exactly that text. Recording where the call happens is what keeps
    the record and the call equal. Then:

      - **wrap-up**: the step budget is spent (`final=True`) or the last `_MAX_CONSECUTIVE_FAILS`
        tool calls failed; the prompt ends with the plain-answer directive and the driver gets no
        tools.
      - **script** (CI): `script[step]` yields a `ToolCall`; on exhaustion, an answer built from
        the tool results. No model is called, so `usage` holds zero counts, `estimated: true`.
      - **native tools** (`achat_tools_metered`), **text-only tools** (the tool list and the
        JSON directive are in the prompt) or **no tools**.

    Every call yields one `ModelReply` (vocabulary § K.1): `stop_reason=tool_use` followed by
    its `ToolCall`, or `end_turn` / `wrap_up` carrying the answer. The session writes no
    FinalAnswer; `return-on-reply` ends the turn.
    """
    native = isinstance(driver, ToolCallingResponder)
    if not tools:
        tool_mode = ToolMode.NONE
    elif native:
        tool_mode = ToolMode.NATIVE
    elif mcp and _streams(driver):
        # K284: a harness driver takes the session's tools as registered MCP tools.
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
    ]:
        step = int(inp.get("step", 0)) if hasattr(inp, "get") else 0
        results = list(inp.get("results", [])) if hasattr(inp, "get") else []
        final = bool(inp.get("final", False)) if hasattr(inp, "get") else False
        turn_index = int(inp.get("turn_index", 0)) if hasattr(inp, "get") else 0
        fragments = list(inp.get("fragments", [])) if hasattr(inp, "get") else []
        driver_text = inp.get("driver_command") if hasattr(inp, "get") else None
        if driver_text:
            # UI sprint 123 (§ P.11): the operator's `//` line goes to the driver as written, with
            # no prompt around it; the record holds exactly that, and the history leaves it out.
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
        # K268: the history is read from the record by the ticket the trigger issued (claim
        # check). The kept seqs were written before this step started, so the read is the same
        # live and on replay.
        history: list[dict[str, Any]] = []
        if ticket:
            from_seq = int(ticket["from_seq"])
            # § AH (K353): a cut inside the imported turns (negative seqs) keeps the rest of them,
            # then reads the record from its first turn.
            imported: list[dict[str, Any]] = []
            if from_seq < 0:
                imported = [
                    env for turn in continued_turns or [] for env in turn if env["seq"] >= from_seq
                ]
                from_seq = int(ticket.get("live_from_seq", 0))
            history = imported + [
                env
                for env in api.read_range(
                    _own_record(), from_seq, ticket["to_seq"], resolve_blobs=True
                )
                if env.get("kind") in TURN_EVENT_KINDS
            ]

        # UI sprint 104: background tasks of this session that ended since the last step. Each is
        # recorded, then told to the model in this step's prompt; later steps read it from the
        # history. (Claude Code notifies its agent when a background command finishes.)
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
            # v0.14 (§ Z.1, K330): this session's runs that ended since the last step, each once.
            from ..runs import hold as _hold

            for run_ended in runs.drain_ended(session_id) if runs is not None else ():
                yield run_ended
                notices.append(_hold.run_notice(run_ended))

        # K299 (§ V): a change is recorded, and its text written, by session_prompt before this
        # step starts; the history draws its line beside the message.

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
        # § S.4: one event per change of cut. A ticket from before v0.7 has no `changed`; it
        # recorded a cut whenever turns dropped.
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
        # K290: this turn's tool results are in the history already, as its TOOL and RESULT lines
        # (the ticket runs to the triggering ToolResult), so the endings no longer repeat them.
        if wrap_up_reason is not None:
            last_err = str(results[-1].get("error", "")) if results else ""
            prompt = (
                f"{prompt_text}\n\n"
                + _WRAP_UP_DIRECTIVE.format(reason=wrap_up_reason)
                + (f"\n\nLast error was: {last_err}" if last_err else "")
            )
        elif script is None and tool_mode == ToolMode.TEXT:
            prompt = (
                f"{prompt_text}\n\nTools you MAY use:\n{suite_describe(tools)}\n"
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
            # CI: the script stands in for the model's choice; the prompt above is what a model
            # would have read on this step.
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
        beside_call = ""  # what the model said beside a native tool call
        thinking_text = (
            ""  # § AI (K-sprint 554): the model's separate thinking, read off the one-shot response
        )
        reported_window: int | None = None  # § S.9: a harness's own report of its window
        first_call: int | None = None  # § S.5 (K350): a harness's first call's whole input
        if wrap_up_reason is None and tool_mode == ToolMode.NATIVE:
            if isinstance(driver, ToolCallingResponder):
                message, usage = await driver.achat_tools_metered(
                    prompt, ollama_tools(tools), **_system_kw(system_text)
                )
            else:
                message = await driver.achat_tools(  # type: ignore[attr-defined]
                    prompt, ollama_tools(tools), **_system_kw(system_text)
                )
                usage = ModelUsage(
                    model=str(driver.name if isinstance(driver, DriverMetadata) else "driver"),
                    prompt_tokens=len(prompt.split()),
                    completion_tokens=len(str(message.get("content", "")).split()),
                    wall_ms=0,
                    estimated=True,
                )
            kind, chosen = parse_tool_call(message, tools)
            beside_call = str(message.get("content", "") or "")
            thinking_text = str(message.get("thinking", "") or "")
        else:
            if _streams(driver):
                # K283: a harness driver's own tool calls go on the record as they happen.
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
    """Whether a ToolResult answers a model step's reply, so the next model step reads it (K286).
    One answering a harness's MCP call goes back over MCP instead."""
    return bool(ctx.event.payload.get("origin", ToolCallOrigin.REPLY) != ToolCallOrigin.MCP)


def _session_tool_factory(
    tools: dict[str, Tool], session_id: str, channels: McpChannels | None
) -> Callable[[], Any]:
    """The tool loop's tool producer, plus one step for an MCP call (K286): once it has written
    the call's ToolResult, the result goes to the harness's waiting MCP request."""
    inner = _tool_loop_tool_factory(tools)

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
    """Whether the driver is a harness CLI that prints its event stream (K283). A `TypeGuard`, so
    `if _streams(driver):` narrows `driver` to `StreamingResponder` at the call sites (card 405)."""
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
) -> AsyncIterator[HarnessToolCall | HarnessToolResult | ToolCall]:
    """One call of a harness driver (session vocabulary § Q). Yields what happens as it happens:
    each of the driver's own tool calls and results, read from its stream, as `HarnessToolCall` /
    `HarnessToolResult` (K283); and, with `mcp_tools`, each call it makes to the session's tools
    over MCP as Substrate's own `ToolCall(origin=mcp)`, which the tool producer runs (K286). Both
    arrive on one queue. Leaves the reply text and the call's usage in `out`. Token counts come from the stream (`estimated=False`); with none
    reported, the counts are the word-count stand-in `respond` uses."""
    import asyncio
    import contextlib
    import time

    from ...adapters.harness_streams import (
        StreamReply,
        StreamToolCall,
        StreamToolResult,
        StreamUsage,
        calls_substrate_mcp,
    )
    from ...adapters.models import joined_prompt
    from ..tool_loop.tools import _named_to_positional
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
        echoed: set[str] = set()  # stream ids of calls the channel already recorded
        try:
            while True:
                item = await merged.get()
                if item is done:
                    break
                if isinstance(item, BaseException):
                    raise item
                if isinstance(item, McpCall):
                    # K286: the call is Substrate's own. Record it as a ToolCall; the tool
                    # producer runs it and writes the ToolResult, which `deliver` hands back to
                    # the waiting MCP request.
                    call_id = f"mcp{step}.{mcp_n}"
                    mcp_n += 1
                    if channel is not None:
                        channel.pending[call_id] = item.reply
                    yield ToolCall(
                        call_id=call_id,
                        tool=item.tool,
                        args=_named_to_positional(item.tool, item.arguments, mcp_tools or {}),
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
    wall_ms = int((time.monotonic() - started) * 1000)
    name = str(driver.name if isinstance(driver, DriverMetadata) else type(driver).__name__)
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
    """`system=` for the native tool call: the native path runs only on a responder with
    `achat_tools`, which takes the system text on its own channel (§ P.3)."""
    return {"system": system_text} if system_text else {}


def _usage_of(
    usage: ModelUsage, context_window: int | None = None, first_call: int | None = None
) -> dict[str, Any]:
    """ModelReply.usage: the call's ModelUsage as a plain dict, plus the model's context window
    when the harness reported it (§ S.9) and its first call's whole input (§ S.5, K350); each absent
    otherwise, so earlier records read the same."""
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
    """The record of the run this model step belongs to (K268: the history ticket is a range of
    it)."""
    root = api.current_record_root()
    if root is None:
        raise RuntimeError("a session model step ran outside a run; it has no record to read")
    return root


def _image_payloads(results: list[dict[str, Any]], record_root: Path) -> tuple[str, ...]:
    """The base64 image payloads for a turn's image-bearing tool results (vision-tools, sprint
    548). A read_image/fetch_url_image result carries {"$blob", "bytes", "width", "height"};
    its bytes live in the record's blob store. Resolve each and base64-encode, so the tuple fits
    ModelRequest.images (V1)."""
    import base64

    from ...record.blobstore import BlobStore
    from ...types import BlobRef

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
    """Every Producer kind, Trigger id and View name the session pins to the committed record.

    Each is a contract: a `PRODUCER_KIND_*` / `TRIGGER_ID_*` constant in `vocabulary.py` that
    `ci.py`, the daemon, `runs/` and the session tests read by name, so a derived (kebab-cased)
    form would move the record AND break those readers. The names carry through the typed
    declaration by pinning to this enum, not by a string literal (the `report` Producer and its
    `report-on-returned` Trigger, built in `runs/run.py`, DO derive — their body and event names
    kebab-case to exactly the committed strings, so no pin is needed there)."""

    # Producer kinds (model and return would also derive to these, but pinning keeps one rule).
    SESSION_STARTED = PRODUCER_KIND_SESSION_STARTED
    MODEL = PRODUCER_KIND_MODEL
    TOOL = PRODUCER_KIND_TOOL
    RETURN = PRODUCER_KIND_RETURN
    SESSION_END = PRODUCER_KIND_SESSION_END
    SESSION_PROMPT = PRODUCER_KIND_SESSION_PROMPT
    FIRST_MESSAGE = PRODUCER_KIND_FIRST_MESSAGE
    INTERRUPT_FRAGMENT = PRODUCER_KIND_INTERRUPT_FRAGMENT
    SKILL_FRAGMENT = PRODUCER_KIND_SKILL_FRAGMENT
    LANGUAGE = PRODUCER_KIND_LANGUAGE
    # Trigger ids.
    T_SESSION_PROMPT_ON_USER_MESSAGE_CHANGE = TRIGGER_ID_SESSION_PROMPT_ON_USER_MESSAGE_CHANGE
    T_FIRST_MESSAGE_ON_SESSION_PROMPT = TRIGGER_ID_FIRST_MESSAGE_ON_SESSION_PROMPT
    T_SKILL_FRAGMENT_ON_USER_MESSAGE = TRIGGER_ID_SKILL_FRAGMENT_ON_USER_MESSAGE
    T_SKILL_FRAGMENT_ON_SESSION_PROMPT_CHANGE = TRIGGER_ID_SKILL_FRAGMENT_ON_SESSION_PROMPT_CHANGE
    T_MODEL_ON_SESSION_PROMPT_CHANGE = TRIGGER_ID_MODEL_ON_SESSION_PROMPT_CHANGE
    T_MODEL_ON_SKILL_FRAGMENT = TRIGGER_ID_MODEL_ON_SKILL_FRAGMENT
    T_TOOL_ON_TOOL_CALL = TRIGGER_ID_TOOL_ON_TOOL_CALL
    T_MODEL_ON_TOOL_RESULT = TRIGGER_ID_MODEL_ON_TOOL_RESULT
    T_MODEL_WRAP_UP_ON_TOOL_RESULT = TRIGGER_ID_MODEL_WRAP_UP_ON_TOOL_RESULT
    T_LANGUAGE_ON_REPLY = TRIGGER_ID_LANGUAGE_ON_REPLY
    T_RETURN_ON_LANGUAGE = TRIGGER_ID_RETURN_ON_LANGUAGE
    T_RETURN_ON_REPLY = TRIGGER_ID_RETURN_ON_REPLY
    T_RETURN_ON_MODEL_ERROR = TRIGGER_ID_RETURN_ON_MODEL_ERROR
    T_RETURN_ON_INTERRUPT = TRIGGER_ID_RETURN_ON_INTERRUPT
    T_MODEL_ON_USER_MESSAGE = TRIGGER_ID_MODEL_ON_USER_MESSAGE
    T_INTERRUPT_FRAGMENT_ON_INTERRUPT_REQUEST = TRIGGER_ID_INTERRUPT_FRAGMENT_ON_INTERRUPT_REQUEST
    T_END_ON_EXIT = TRIGGER_ID_END_ON_EXIT
    T_END_ON_TURN_CAP = TRIGGER_ID_END_ON_TURN_CAP
    T_END_ON_END_REQUEST = TRIGGER_ID_END_ON_END_REQUEST
    # View names (string literals on the record's manifest; the daemon and tests read them by name).
    V_RESULTS = "results"
    V_USER_TURNS = "user_turns"
    V_USER_MESSAGES = "user_messages"
    V_RETURNED_TURNS = "returned_turns"
    V_FRAGMENT_COHORT = "fragment_cohort"
    V_SESSION_SETTINGS = "session_settings"
    V_TURN_HISTORY = "turn_history"
    V_TURN_STATE = "turn_state"


# The seven session Views as typed declaration handles. `make` mints the runtime View per run;
# `decode` is identity — a predicate reads the same value `ctx.views[name].value()` gave the
# builder form (a KindBuffer's payload list, a count, a HistoryState, the cohort's (seq, dict)
# list, the settings dict). The bodies (LiveUserTurns / FragmentCohort / SessionSettings /
# TurnHistory) resolve lazily inside the `make` lambda, so they bind at run time though they are
# imported at the foot of this module.
_RESULTS: View[list[dict[str, Any]]] = View(
    ViewName(_Vocab.V_RESULTS.value), lambda: api.KindBuffer(TOOL_RESULT), lambda raw: list(raw)
)
_USER_TURNS: View[int] = View(
    ViewName(_Vocab.V_USER_TURNS.value), lambda: LiveUserTurns(), lambda raw: int(raw)
)
_USER_MESSAGES: View[list[dict[str, Any]]] = View(
    ViewName(_Vocab.V_USER_MESSAGES.value),
    lambda: api.KindBuffer(USER_MESSAGE),
    lambda raw: list(raw),
)
_RETURNED_TURNS: View[int] = View(
    ViewName(_Vocab.V_RETURNED_TURNS.value), lambda: api.KindCount(RETURNED), lambda raw: int(raw)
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
# The eighth View (stage 7 wave B, card B3a): the turn machine as a reducer, folding `advance`
# (turn.py) from INITIAL_TURN_STATE over the session's events and exposing the current TurnState.
# `decode` is identity, as for _TURN_HISTORY — a predicate reads the same TurnState `value()`
# returns. No Trigger reads it yet (card B4); registering it adds `turn_state` to the manifest's
# `views` list, the one record change this card lands.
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
    """A pure predicate: the `turn_state` View's current phase is `phase` (card B4).

    `advance` (turn.py) folds the phase the Trigger predicates used to reconstruct by hand from the
    just-started/completed Producer and the turn-open count; this reads it back off the View, so a
    Trigger gates on `phase_is(Phase.X)` where it used to carry a `_producer_kind_from_ref` or
    `_turn_open` conjunct. The returned predicate reads `c[_TURN_STATE].phase` — the same TurnState
    `TurnStateView.value()` exposes — and compares by identity, so it is pure (no I/O, no state)."""
    return lambda c: c[_TURN_STATE].phase is phase


# The lifecycle and daemon-written kinds the session's Triggers subscribe to but no Producer
# emits — declared `external` so the frozen Topology validates (a RunStarted opens the run;
# ProducerCompleted/Failed/Cancelled are the kernel's; SessionEndRequested and InterruptRequested
# the daemon injects).
_SESSION_EXTERNAL: tuple[type[Any], ...] = (
    RunStarted,
    ProducerCompleted,
    ProducerFailed,
    ProducerCancelled,
    SessionEndRequested,
    InterruptRequested,
)


def session_topology(config: SessionConfig) -> Topology:
    """Build the session topology.

    The seed is the assembled string from the tech spec, composed by the daemon before this
    call. Producers: `model`, `tool`, `return`, `session_end`, `interrupt_fragment`, the
    `session_started` instrument, `session_prompt` when the session names a prompt source or its
    seed alone passes the driver's headroom, and `first_message` when
    `first_turn_user_message` is set. The `script` kwarg is the CI dispatch hook: a list of
    `(tool_name, args)` the model fires in order, matching `tool_loop`'s script convention;
    omit for the driver-parse path.
    """
    # Stage 7 wave A (card A4, contract phase): the builder takes one SessionConfig. The body
    # below reads its 32 locals from `config`, so there is one source for every field; the
    # keyword-argument path and its TypeError guard are gone now every caller passes `config`.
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
        # v0.14 (§ Z.2): a run session's first message is the topology's, marked `run`.
        if first_turn_user_message is not None:
            raise ValueError("a run session's first message comes from its topology")
        from ..runs.run import first_message as _run_first_message

        first_turn_user_message = _run_first_message(run)
    # `driver_name`, `workspace_path`, `parent_session_id`, `parent_seq_at_call` are
    # placeholders on the daemon's call-site contract; sprint 213/217/225 bind them.
    # They ride the signature so the outer daemon does not shift when they wire up.

    harness_driver = _streams(driver)
    # § AG (K352): a driver that speaks Claude Code's stream is a Claude model.
    claude_driver = (
        isinstance(driver, StreamingResponder) and driver.stream_format == CLAUDE_STREAM_JSON
    )
    # § AH (K353): the imported turns of a v0.19-v0.20 record, priced once.
    continued_turns = _continued_turns(continued_session)
    continued_plan = [(t[0]["seq"], turn_cost(t), output_savings(t)) for t in continued_turns]

    # DeterministicResponder is deterministic on (prompt, seed) by construction; both
    # the scripted path and the driver-parse path are byte-stable when the driver is
    # deterministic. A real OllamaResponder or CliResponder is not — the model producer
    # stays `deterministic=False` on those paths.
    model_is_deterministic = isinstance(driver, DeterministicResponder)

    # § P.3, UI sprint 121: the opt-in layout; None keeps the default (SYSTEM_SOURCES).
    system_sources: frozenset[str] | None = (
        frozenset(SYSTEM_SOURCES | CACHE_LAYOUT_SOURCES) if cache_layout else None
    )

    # K274, K299: what the session runs with now; _pending_changes compares it with the record.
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
    # § T (K296): compared with the record like the bundle; a session that names neither control
    # compares neither.
    if length is not None:
        current_settings[Control.LENGTH] = length
    if tone is not None:
        current_settings[Control.TONE] = tone
    if handoff is not None:
        current_settings[Control.HANDOFF] = handoff

    # Sprint 240: freeze the tool_names tuple at build time so the SessionStarted instrument's
    # closure captures a snapshot even if the `tools` dict is mutated later.
    _tool_names_frozen: tuple[str, ...] = tuple(sorted(tools.keys()))

    tool_is_deterministic = all(t.deterministic for t in tools.values()) if tools else True

    # ── typed-context helpers ───────────────────────────────────────────────────
    # Each reads the typed Trigger context: `c.event` is the decoded event payload, `c.seq` its
    # envelope seq, and `c[view]` a View's typed value — the same reads the builder form made
    # against the raw `ctx.event.payload` / `ctx.views[name].value()`.
    def _field_of(message: Any, field: str, default: Any) -> Any:
        """A field off a UserMessage, whether it arrives as the typed event (`c.event`) or as a
        payload dict from the user_messages view (`_turn_message`)."""
        if isinstance(message, dict):
            return message.get(field, default)
        value = getattr(message, field, default)
        return default if value is None else value

    def _slash_source_of(message: Any) -> str:
        return str(_field_of(message, "slash_source", "") or "")

    def _step_of(c: Ctx[Any]) -> int:
        # `step` rides ToolResult; this is read only on the ToolResult triggers. Absent means the
        # first model call of a turn (step 0).
        return int(getattr(c.event, "step", 0) or 0)

    def _continued(message: Any) -> bool:
        """Whether a UserMessage is a continued session's imported one (§ AF, K351). Takes the
        typed UserMessage event or a payload dict from the user_messages view."""
        return _slash_source_of(message) == CONTINUED_SLASH_SOURCE

    def _turn_index(c: Ctx[Any]) -> int:
        # UserMessage KindCount rides `user_turns`; the count is 1-based right after the
        # just-appended UserMessage lands, so the current turn is count-1.
        return max(int(c[_USER_TURNS]) - 1, 0)

    def _skill_of(message: Any) -> str | None:
        """The skill a UserMessage asks for: `slash_source` "skill:<name>", else None. Takes the
        typed event or its payload dict."""
        source = _slash_source_of(message)
        return source[len(SKILL_SLASH_PREFIX) :] if source.startswith(SKILL_SLASH_PREFIX) else None

    def _driver_command_of(message: Any) -> dict[str, str]:
        """`{"driver_command": text}` for a `//` turn (§ P.11), else nothing. Takes the typed
        UserMessage event or its payload dict (K299: the model can start after a change run)."""
        if _slash_source_of(message) == DRIVER_SLASH_SOURCE:
            return {"driver_command": str(_field_of(message, "text", ""))}
        return {}

    def _pending_changes(c: Ctx[Any]) -> list[dict[str, str]]:
        """K299 (§ V): each setting the turn runs with (`current_settings`) that differs from what
        the record last said (the session_settings view), in SESSION_CHANGE_FIELDS order. A field
        the record never held is not compared."""
        recorded = c[_SESSION_SETTINGS]
        return [
            {"field": str(f), "old": recorded[f], "new": current_settings[f]}
            for f in SESSION_CHANGE_FIELDS
            if f in recorded and f in current_settings and recorded[f] != current_settings[f]
        ]

    def _turn_message(c: Ctx[Any]) -> dict[str, Any]:
        """The payload of the turn's UserMessage (K299: read when the model starts after a
        change run, which is not the message itself)."""
        messages = c[_USER_MESSAGES]
        return dict(messages[-1]) if messages else {}

    def _producer_kind_from_ref(c: Ctx[Any]) -> str | None:
        ref = getattr(c.event, "producer", None)
        return ref.kind if ref is not None else None

    def _prompt_input(c: Ctx[Any]) -> dict[str, Any]:
        """What the model step builds a prompt from (K268): the session's prompt fragments, and a
        ticket to the history it keeps — the seq range of this record's newest turns that fit,
        chosen here from the turn sizes the history view keeps — plus the dropped range, for the
        TranscriptCompacted the model step records. The ticket names no path: it is recorded, and
        a recorded path would tie the record's bytes to where it sits."""
        fragments = list(c[_FRAGMENT_COHORT])
        state = c[_TURN_HISTORY]
        turns = state.turns
        if not turns:
            return {"fragments": fragments, "history_ref": None}
        # § AH (K353): in a record that holds a v0.19 `continued_session` fragment, its turns are
        # the session's oldest history, not head: they clear and drop first, as § S has it.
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
        # § AG (K352): a Claude model's count is the tokenizer's times the measured factor. Another
        # harness's comes from its first call's whole input when it reports one (K350), else 1.0,
        # since its reported totals add every call of its tool loop; any other driver's is § S.5's.
        if claude_driver:
            scale = CLAUDE_FACTOR
        elif harness_driver:
            scale = state.first_call_scale or 1.0
        else:
            scale = state.scale
        # § AG: the head is counted at the same scale as the history.
        head_tokens = int(
            (count_tokens(system_text) + count_tokens(head_text) + count_tokens(reminder)) * scale
        )
        planned = list(imported) + [(a, cost, savings) for a, _b, cost, savings in turns]
        plan = plan_history(
            planned,
            head_tokens,
            state.window or driver_context_tokens,  # § S.9: the harness's live report wins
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
                # § S.4: a cut is recorded only when it differs from the record's last one.
                "changed": (plan.cleared_through, dropped)
                != (state.cleared_through, state.dropped),
            },
        }

    def _continue_input(c: Ctx[Any], *, final: bool) -> dict[str, Any]:
        # Sprint 047: pass this turn's ToolResults only, not the session-wide buffer. The `results`
        # view (KindBuffer of ToolResult) accumulates every result for the life of the session;
        # slice its tail to this turn's count (`_step_of + 1`) so a prior turn's failures do not
        # carry into this turn's anti-spin counter. The buffer is append-order, so the last N are
        # this turn's N.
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
        """Whether a ToolResult answers a model step's reply, so the next model step reads it
        (K286). One answering a harness's MCP call goes back over MCP instead."""
        return getattr(c.event, "origin", ToolCallOrigin.REPLY) != ToolCallOrigin.MCP

    def _turn_open(c: Ctx[Any]) -> bool:
        # K262: one Returned per turn. A hard interrupt can cancel the model and a tool at once,
        # and a failure can race a reply; each return trigger fires only while the turn has none.
        return int(c[_RETURNED_TURNS]) < int(c[_USER_TURNS])

    def _final_reply(c: Ctx[Any]) -> bool:
        # `_turn_open`, not `phase_is(MODEL_STEP)` (card B4): the phase at this ModelReply is not
        # always MODEL_STEP. On the harness MCP path the model runs one long step, and each MCP
        # ToolCall inside it starts the tool producer, so `advance` has moved the phase to TOOL by
        # the harness's final reply. `_turn_open` reads the live-turn count, which the phase does
        # not encode, so the two are not equivalent here and the conjunct stays.
        return getattr(c.event, "stop_reason", "") != StopReason.TOOL_USE and _turn_open(c)

    # ── Producers ───────────────────────────────────────────────────────────────
    # Every Producer body is stateless across its firings EXCEPT `tool`: its `prev_write`
    # anti-spin marker (borrowed with the tool seam from `tool_loop`) persists across the firings
    # of one run, so it uses the `state=` form (card 388 — the state factory runs once per run and
    # its body is shared across that run's firings). All others use `start=body`.

    # Sprint 240: SessionStarted emit on RunStarted (was `b.instrument`). The instrument is a
    # Producer started once per RunStarted; here that is a stateless Producer plus a Trigger on
    # the RunStarted lifecycle kind (declared `external`), the id pinned to the producer kind.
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
                str(a) for a in (driver.command if isinstance(driver, DriverMetadata) else ())
            ),
            baseline=baseline,
            model_class=model_class,
            driver_context_source=driver_context_source,
            length=length or "",
            tone=tone or "",
            handoff=handoff or "",
        )(),
        (SessionStarted,),
        name=_Vocab.SESSION_STARTED,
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
        ),
        name=_Vocab.MODEL,
        deterministic=model_is_deterministic,
    )

    # the `tool` Producer keeps `prev_write` across its firings — the `state=` form (card 388).
    # `_session_tool_factory` mints a fresh (inner state + body) pair per call; calling it once
    # per run and sharing that body across the run's firings reproduces the builder form, where
    # the kernel reused the single factory's inner state on every firing.
    def _tool_state() -> Any:
        return _session_tool_factory(tools, session_id, channels)()

    tool_producer: Producer[Any, Any] = Producer(
        _tool_state(),
        (ToolResult,),
        name=_Vocab.TOOL,
        deterministic=tool_is_deterministic,
        state=_tool_state,
    )
    return_producer: Producer[Any, Any] = Producer(
        _return_factory()(), (Returned,), name=_Vocab.RETURN, deterministic=True
    )
    session_end_producer: Producer[Any, Any] = Producer(
        _session_end_factory()(), (SessionEnded,), name=_Vocab.SESSION_END, deterministic=True
    )

    # K263: one `session_prompt` producer runs every session-open prompt source and the seed-size
    # check. K299: always present, even with no sources, because it records every mid-session
    # change.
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
        # § AF (K351): a continued session's earliest turns are written here too.
        (
            PromptFragment,
            SessionWarning,
            SessionChanged,
            UserMessage,
            ModelReply,
            HarnessToolCall,
            HarnessToolResult,
        ),
        name=_Vocab.SESSION_PROMPT,
        deterministic=True,
    )

    first_message_producer: Producer[Any, Any] | None = None
    if first_turn_user_message is not None:
        first_message_producer = Producer(
            _first_message_factory(first_turn_user_message)(),
            (UserMessage,),
            name=_Vocab.FIRST_MESSAGE,
            deterministic=True,
        )

    interrupt_fragment_producer: Producer[Any, Any] = Producer(
        interrupt_fragment_producer_factory()(),
        (PromptFragment,),
        name=_Vocab.INTERRUPT_FRAGMENT,
        deterministic=True,
    )
    skill_fragment_producer: Producer[Any, Any] = Producer(
        skill_fragment_producer_factory(
            session_id=session_id, repo_root=role_repo_root, model_class=model_class
        )(),
        (PromptFragment, SessionWarning),
        name=_Vocab.SKILL_FRAGMENT,
        deterministic=True,
    )

    language_producer: Producer[Any, Any] | None = None
    if language:
        language_producer = Producer(
            language_producer_factory(_own_record)(),
            (LanguageProfile, LanguageDrift),
            name=_Vocab.LANGUAGE,
            deterministic=True,
        )

    # ── Triggers (same registration order as the builder form, so the manifest's producer_kinds
    # and triggers lists — and the runtime firing order — stay byte-identical) ──────────────────
    triggers: list[Trigger[Any, Any]] = []

    # the instrument's Trigger: start session_started once on RunStarted (seq 0).
    triggers.append(
        Trigger(
            on=RunStarted,
            start=session_started_producer,
            input=lambda c: {},
            name=_Vocab.SESSION_STARTED,
            policy=api.PerEvent(),
        )
    )
    # K299 (§ V): a message that arrives while a setting differs from the record starts
    # session_prompt to record each change and write the text it changes; the model, or a skill's
    # fragment, starts on its completion.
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
            name=_Vocab.T_SESSION_PROMPT_ON_USER_MESSAGE_CHANGE,
            policy=api.PerEvent(),
        )
    )
    if first_message_producer is not None:
        # The first message waits for the session prompt, so the first model call's prompt has its
        # fragments (K261). A failed session_prompt counts as ended. Only on a fresh record: on a
        # resume this must not fire again, or a second UserMessage would split the turn.
        triggers.append(
            Trigger(
                on=(ProducerCompleted, ProducerFailed),
                start=first_message_producer,
                when=lambda c: (
                    _producer_kind_from_ref(c) == PRODUCER_KIND_SESSION_PROMPT
                    and int(c[_USER_TURNS]) == 0
                ),
                input=lambda c: {},
                name=_Vocab.T_FIRST_MESSAGE_ON_SESSION_PROMPT,
                policy=api.Once(),
            )
        )
    # K277 (§ P.10): a `/dellm` UserMessage loads the skill's body as a session-open fragment.
    triggers.append(
        Trigger(
            on=UserMessage,
            start=skill_fragment_producer,
            # K299: after a change, the skill waits for the change run (skill-fragment-on-...).
            when=lambda c: _skill_of(c.event) is not None and not _pending_changes(c),
            input=lambda c: {"name": _skill_of(c.event)},
            name=_Vocab.T_SKILL_FRAGMENT_ON_USER_MESSAGE,
            policy=api.PerEvent(),
        )
    )
    # K299 (§ V): a change run's completion starts the turn's next step: the skill's fragment for a
    # `/dellm` message, else the model. Only while the turn is open and before its first model step.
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
            name=_Vocab.T_SKILL_FRAGMENT_ON_SESSION_PROMPT_CHANGE,
            policy=api.PerEvent(),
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
            name=_Vocab.T_MODEL_ON_SESSION_PROMPT_CHANGE,
            policy=api.PerEvent(),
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
            name=_Vocab.T_MODEL_ON_SKILL_FRAGMENT,
            policy=api.PerEvent(),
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
            name=_Vocab.T_TOOL_ON_TOOL_CALL,
            policy=api.PerEvent(),
        )
    )
    # within budget: each ToolResult re-fires the model with the result appended. K286: an MCP
    # call's result goes back to the harness that is still running; it starts no model step.
    triggers.append(
        Trigger(
            on=ToolResult,
            start=model_producer,
            when=lambda c: _answers_reply(c) and _step_of(c) + 1 < turn_max_steps,
            input=lambda c: _continue_input(c, final=False),
            name=_Vocab.T_MODEL_ON_TOOL_RESULT,
            policy=api.PerEvent(),
        )
    )
    # at the budget: fire the model once more with tools disabled so the run ends on a reply.
    triggers.append(
        Trigger(
            on=ToolResult,
            start=model_producer,
            when=lambda c: _answers_reply(c) and _step_of(c) + 1 >= turn_max_steps,
            input=lambda c: _continue_input(c, final=True),
            name=_Vocab.T_MODEL_WRAP_UP_ON_TOOL_RESULT,
            policy=api.PerEvent(),
        )
    )
    if language and language_producer is not None:
        # v0.11 (§ W.3-W.4): the final reply starts the measurement; its end starts return. The
        # measurement sits in the turn's chain because the session pauses on Returned and a pause
        # cancels every producer still running.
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
                name=_Vocab.T_LANGUAGE_ON_REPLY,
                policy=api.PerEvent(),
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
                name=_Vocab.T_RETURN_ON_LANGUAGE,
                policy=api.PerEvent(),
            )
        )
    triggers.append(
        Trigger(
            on=ModelReply,
            start=return_producer,
            # § W.4: with `language` on, return-on-language returns the turn instead.
            when=lambda c: not language and _final_reply(c),
            input=lambda c: {
                "turn_index": _turn_index(c),
                "reason": ReturnReason.REPLIED,
            },
            name=_Vocab.T_RETURN_ON_REPLY,
            policy=api.PerEvent(),
        )
    )
    triggers.append(
        Trigger(
            on=ProducerFailed,
            start=return_producer,
            # `_producer_kind_from_ref==MODEL`, not `phase_is(MODEL_STEP)` (card B4): on the harness
            # MCP path a nested tool producer has moved the phase to TOOL by the time the model
            # fails, so the phase no longer names the model — not equivalent; the conjunct stays.
            when=lambda c: _producer_kind_from_ref(c) == PRODUCER_KIND_MODEL and _turn_open(c),
            input=lambda c: {
                "turn_index": _turn_index(c),
                "reason": ReturnReason.MODEL_ERROR,
                # ProducerFailed carries the exception text under `error`; it names the cause.
                "detail": str(getattr(c.event, "error", "") or ""),
            },
            name=_Vocab.T_RETURN_ON_MODEL_ERROR,
            policy=api.PerEvent(),
        )
    )
    triggers.append(
        Trigger(
            on=ProducerCancelled,
            start=return_producer,
            # A hard interrupt during a tool call cancels the tool, not the model; the turn ends
            # either way (lens F093: it used to end only when the model was cancelled).
            # `_producer_kind_from_ref in (MODEL, TOOL)`, not `phase_is` (card B4): the phase cannot
            # tell which producer was cancelled — on the harness MCP path it sits at TOOL while the
            # model runs, and an off-path producer cancelled there would read TOOL too; the conjunct
            # stays so a cancel of exactly the model or the tool returns the turn.
            when=lambda c: (
                _producer_kind_from_ref(c) in (PRODUCER_KIND_MODEL, PRODUCER_KIND_TOOL)
                and _turn_open(c)
            ),
            input=lambda c: {
                "turn_index": _turn_index(c),
                "reason": ReturnReason.INTERRUPTED,
            },
            name=_Vocab.T_RETURN_ON_INTERRUPT,
            policy=api.PerEvent(),
        )
    )
    # K261: a UserMessage starts the model, which builds and records its own prompt.
    triggers.append(
        Trigger(
            on=UserMessage,
            start=model_producer,
            # A `/dellm` message waits for its skill (model-on-skill-fragment); a message that
            # follows a change waits for the change run (model-on-session-prompt-change, K299).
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
            name=_Vocab.T_MODEL_ON_USER_MESSAGE,
            policy=api.PerEvent(),
        )
    )
    # Phase 8 item 7: an InterruptRequested the daemon wrote (Runtime.inject_event) starts the
    # interrupt fragment producer; the model reads the fragment on its next step.
    triggers.append(
        Trigger(
            on=InterruptRequested,
            start=interrupt_fragment_producer,
            input=lambda c: {
                "tier": c.event.tier,
                "source": c.event.source,
            },
            name=_Vocab.T_INTERRUPT_FRAGMENT_ON_INTERRUPT_REQUEST,
            policy=api.PerEvent(),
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
            name=_Vocab.T_END_ON_EXIT,
            policy=api.Once(),
        )
    )
    triggers.append(
        Trigger(
            # end-on-turn-cap fires when the (max_turns + 1)th UserMessage arrives: max_turns turns
            # complete, and the next attempt ends the session (tech spec §3). `>= max_turns` would
            # end it before the last allowed turn ran.
            on=UserMessage,
            start=session_end_producer,
            when=lambda c: not _continued(c.event) and int(c[_USER_TURNS]) > max_turns,
            input=lambda c: {
                "reason": SessionEndReason.TURN_CAP,
                "total_turns": int(c[_USER_TURNS]) - 1,
            },
            name=_Vocab.T_END_ON_TURN_CAP,
            policy=api.Once(),
        )
    )
    triggers.append(
        Trigger(
            # Sprint 215d: the SessionEnded reason mirrors the requester's source when it names a
            # distinguishable path (daemon_shutdown / caller_stop); every other maps to user_end.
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
            name=_Vocab.T_END_ON_END_REQUEST,
            policy=api.Once(),
        )
    )

    # ── assemble the Producer and Trigger tuples in the builder's registration order ────────────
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

    termination = config.termination  # the caller's choice is the one set (sprint 453)
    if run is not None:
        # v0.14 (§ Z.2): a run session reports when its turn ends, and finalises on the report
        # instead of pausing for a person. `compose_run` returns the report Producer and its
        # `report-on-returned` Trigger as a Fragment (both names derive to the committed strings).
        from ..runs.run import compose_run

        run_fragment = compose_run(run, own_record=_own_record)
        producers.extend(run_fragment.producers)
        triggers.extend(run_fragment.triggers)
        if termination is None:
            termination = api.any_of(
                api.finalise_on(REPORT_WRITTEN), api.finalise_on(SESSION_ENDED)
            )
    elif termination is None:
        termination = api.any_of(
            api.pause_await_input(
                when=lambda tctx: tctx.event is not None and tctx.event.kind == RETURNED,
                resume_condition=USER_MESSAGE,
            ),
            # Not threshold_count(SESSION_ENDED, 1): a resume restores counts from the whole
            # record, so an ended-then-resumed session would finalise on its next event.
            api.finalise_on(SESSION_ENDED),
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


# `SessionEndRequested` and `InterruptRequested` appear in no `producer_kind(schemas=[...])`
# above: the daemon writes them to the record. A `UserMessage` arrives as a resume event, or
# from `first_message` on a fresh record.

# ToolCall / ToolResult are borrowed from `tool_loop` so the session reuses tool_loop's tool seam
# verbatim (product spec §4). FinalAnswer is re-exported for readers of records written before
# v0.3; the session no longer writes it. The imports live below the
# session Structs so the file reads top-down: session's own vocabulary first, then
# the tool_loop borrow. tool_loop's schemas are already frozen msgspec Structs.
from ..tool_loop import FinalAnswer, ToolCall, ToolResult  # noqa: E402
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
from .token_count import CLAUDE_FACTOR, count_tokens  # noqa: E402
from .turn import Phase  # noqa: E402  # card B4: the phase the Triggers read via phase_is
from .transcript import (  # noqa: E402
    TURN_EVENT_KINDS,
    TranscriptCompacted,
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

# spec-audit: 2026-09-01
