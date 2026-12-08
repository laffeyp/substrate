# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Event Structs — the session vocabulary (`substrate/process/signals/session-vocabulary.md`,
v0.1 of 2026-08-25 through the § O addendum). Every Struct is frozen; every kind name is
application-scoped (no reserved `substrate.` prefix) and listed in `vocabulary.SESSION_KINDS`.

This module holds the 23 session event Structs so a leaf module can import them without loading
`session/__init__.py`, which imports those leaves at its foot. `session/__init__.py` re-exports
every name, so `substrate.session.SessionStarted` is the same class object as
`substrate.session.structs.SessionStarted`.
"""

from __future__ import annotations

from typing import Any

from msgspec import Struct

from ..language.drift import Direction
from .vocabulary import Attachment, LanguagePairing, LanguageStream, RunOutcome, RunSession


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
    `ModelReply` (session vocabulary § AI, v0.24). A thinking-capable model writes its
    reasoning to `message.thinking` beside `content`; the one-shot call used to drop it. The text
    arrives whole on a single-shot response, so the producer emits one frame when it is under
    `BLOB_THRESHOLD_BYTES`, and splits only when it is larger. `offset` is the running sum of prior
    `chunk` lengths, starting at 0; exactly one frame has `eof: true` and it is last."""

    turn_index: int
    step: int
    chunk: str
    offset: int
    eof: bool


class ModelReplyFragment(Struct, frozen=True):
    """One slice of a model call's reply text, written by the model producer before the step's
    `ModelReply` (session vocabulary § AJ, v0.25). Non-terminal by construction: no `stop_reason`
    and no `usage`, and no trigger subscribes to it, so it cannot start, return or end a turn;
    `ModelReply` stays one per call and carries the whole text. Same shape as `ModelThinking`:
    `offset` is the running sum of prior `chunk` lengths over the same `(turn_index, step)`,
    starting at 0; exactly one frame has `eof: true` and it is last."""

    chunk: str
    offset: int
    eof: bool
    turn_index: int
    step: int


class BackgroundTaskEnded(Struct, frozen=True):
    """A bash background task of this session ended without the model stopping it ().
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


# v0.2 additions (session-vocabulary.md § I; § L, K261). `PromptFragment` is written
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


class TranscriptCompacted(Struct, frozen=True):
    """Vocabulary lock at `substrate/process/signals/session-vocabulary.md` §D.

    Canonical Python home for the Struct. `session/__init__.py` imports it from here
    and registers it under the `model` producer's schema list, so exactly one Python
    type carries the wire name. `transcript.py` re-imports it.
    """

    strategy: str
    kept_seq_start: int
    reason: str
    tokens_before: int
    tokens_after: int
    # v0.7 (§ S.4): None when no whole turn dropped; every record before v0.7 carries a range.
    dropped_seq_range: tuple[int, int] | None = None
    # v0.7: tool-output bodies at or below this seq, outside the newest kept whole, render as
    # placeholders. None: nothing cleared.
    cleared_through_seq: int | None = None
    # v0.7 (§ S.5): the factor the count was multiplied by (§ AG: 1.5 for a Claude Code session).
    token_scale: float = 1.0


__all__ = [
    "SessionStarted",
    "UserMessage",
    "ModelReply",
    "ModelThinking",
    "ModelReplyFragment",
    "BackgroundTaskEnded",
    "Park",
    "Returned",
    "SessionEnded",
    "SessionEndRequested",
    "InterruptRequested",
    "FileWritten",
    "SessionChanged",
    "HarnessToolCall",
    "HarnessToolResult",
    "SessionWarning",
    "PromptFragment",
    "PromptComposed",
    "LanguageProfile",
    "LanguageDrift",
    "ReportWritten",
    "TopologyRunStarted",
    "TopologyRunEnded",
    "TranscriptCompacted",
]


# MODEL_REPLY — the kind string the ModelReply Struct carries on the wire. Inlined here
# when substrate.app was removed (r4:600-606); before that it was derived at module load
# in app.py as `ModelReply.__name__`.
MODEL_REPLY: str = ModelReply.__name__
