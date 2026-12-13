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

from substrate.language.drift import Direction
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
    driver_command: tuple[str, ...] = ()
    model_class: str = ""
    driver_context_source: str = ""
    length: str = ""
    tone: str = ""
    handoff: str = ""


class UserMessage(Struct, frozen=True, omit_defaults=True):
    text: str
    turn_index: int
    assembled_prompt: str
    slash_source: str | None
    attachments: tuple[Attachment, ...] = ()


class ModelReply(Struct, frozen=True):
    text: str
    stop_reason: str
    usage: dict[str, Any]
    turn_index: int
    step: int


class ModelThinking(Struct, frozen=True):
    turn_index: int
    step: int
    chunk: str
    offset: int
    eof: bool


class ModelReplyFragment(Struct, frozen=True):
    chunk: str
    offset: int
    eof: bool
    turn_index: int
    step: int


class BackgroundTaskEnded(Struct, frozen=True):
    task_id: str
    command: str
    status: str
    exit: int | None
    stopped_because: str | None
    runtime_s: float
    stdout_tail: str
    stderr_tail: str


class Park(Struct, frozen=True):
    awaiting: str
    turn_index: int
    reason: str
    detail: str = ""


class Returned(Struct, frozen=True):
    turn_index: int
    reason: str
    detail: str = ""


class SessionEnded(Struct, frozen=True):
    reason: str
    total_turns: int


class SessionEndRequested(Struct, frozen=True):
    session_id: str
    source: str


class InterruptRequested(Struct, frozen=True):
    session_id: str
    tier: str
    source: str


class FileWritten(Struct, frozen=True):
    path: str
    old_text: str | None
    new_text: str
    view: str


class SessionChanged(Struct, frozen=True):
    field: str
    old: str
    new: str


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
    session_id: str
    kind: str
    seed_tokens: int
    driver_context_tokens: int
    source_name: str | None = None
    detail: str | None = None


class PromptFragment(Struct, frozen=True):
    source: str
    text: str
    precedence: int
    provenance: dict[str, Any]


class PromptComposed(Struct, frozen=True):
    text: str
    fragment_seqs: tuple[int, ...]
    total_tokens: int
    strategy: str
    system: str = ""


class LanguageProfile(Struct, frozen=True):
    stream: LanguageStream
    turn_index: int
    source_seq: int
    step: int | None
    pairing: LanguagePairing | None
    library: str
    preprocessing: str
    instrument_sha256: str
    measures: dict[str, float | None]


class LanguageDrift(Struct, frozen=True):
    stream: LanguageStream
    measure: str
    direction: Direction
    statistic: float
    source_seq: int
    series_length: int
    delta: float
    threshold: float
    warmup: int


class ReportWritten(Struct, frozen=True):
    outcome: RunOutcome
    reply: str
    files: list[str]
    branch: str | None
    commits: list[str]


class TopologyRunStarted(Struct, frozen=True):
    run_id: str
    topology: str
    call_seq: int
    sessions: list[RunSession]


class TopologyRunEnded(Struct, frozen=True):
    run_id: str
    topology: str
    outcome: RunOutcome
    report_seq: int | None
    report: ReportWritten | None


class TranscriptCompacted(Struct, frozen=True):
    strategy: str
    kept_seq_start: int
    reason: str
    tokens_before: int
    tokens_after: int
    dropped_seq_range: tuple[int, int] | None = None
    cleared_through_seq: int | None = None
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


MODEL_REPLY: str = ModelReply.__name__
