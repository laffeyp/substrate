# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Session-topology vocabulary — named constants for every kind, producer, trigger and reason.

the tech spec locks session-vocabulary.md as the topology's kind surface;
this module is the runtime enforcement layer that closes the "kind-name
typo drifts silently" class the Markdown-only vocabulary cannot catch
(REVIEW-2026-08-28 F5). The msgspec Structs at the top of `__init__.py`
type-check payload fields at the speaker's mouth; msgspec cannot check
the kind-name STRING itself, so a `"SessionEndeed"` typo in a
subscription filter or a trigger declaration would land silently.

Every reference to a session-vocabulary kind name inside
`substrate.session.*` must import from here;
`tests/test_trigger_names_264.py` scans the package for raw kind strings.

The kernel-side reserved lifecycle kinds (RunStarted, RunFinalised, …)
live in the kernel's `kinds` module; that side is enforced by the same rule
via `is_reserved(kind)`. The two vocabularies do not overlap by design.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from enum import StrEnum
from typing import Any, Final

from msgspec import Struct

from substrate.language.drift import Direction
from substrate.tools import TOOL_NAME_BUILD, TOOL_NAME_DELEGATE, TOOL_NAME_REVIEW


class SessionEndReason(StrEnum):
    USER_EXIT = "user_exit"
    USER_END = "user_end"
    TURN_CAP = "turn_cap"
    DAEMON_SHUTDOWN = "daemon_shutdown"
    CALLER_STOP = "caller_stop"


class ParkReason(StrEnum):
    FINAL_ANSWER = "final_answer"
    MODEL_ERROR = "model_error"
    INTERRUPT = "interrupt"


class SessionWarningKind(StrEnum):
    SEED_ALONE_EXCEEDS = "seed_alone_exceeds"
    BUNDLE_CHANGED = "bundle_changed"
    FRAGMENT_SOURCE_FAILED = "fragment_source_failed"


END_ON_EXIT_SENTINEL: Final[str] = "/exit"


PROMPT_STRATEGY_MODEL_INPUT: Final[str] = "model_input"

COMPACTION_ROLLING_WINDOW: Final[str] = "rolling_window"
COMPACTION_TOOL_OUTPUT_CLEARED: Final[str] = "tool_output_cleared"
COMPACTION_REASON_WINDOW_EXCEEDED: Final[str] = "driver_window_exceeded"

LEGACY_PARK_REASONS: Final[dict[str, str]] = {"final_answer": "replied", "interrupt": "interrupted"}
LEGACY_SESSION_END_REASONS: Final[dict[str, str]] = {"timeout": "turn_cap"}


class StopReason(StrEnum):
    END_TURN = "end_turn"
    TOOL_USE = "tool_use"
    WRAP_UP = "wrap_up"


class LanguageStream(StrEnum):
    USER = "user"
    DELEGATE = "delegate"
    MODEL = "model"
    RELATION = "relation"
    COMPOSED = "composed"


class LanguagePairing(StrEnum):
    FINAL = "final"
    TURN = "turn"


class ToolMode(StrEnum):
    NONE = "none"
    NATIVE = "native"
    TEXT = "text"
    MCP = "mcp"


class RunOutcome(StrEnum):
    DONE = "done"
    FAILED = "failed"
    STOPPED = "stopped"


class RunRole(StrEnum):
    WORKER = "worker"
    REVIEWER = "reviewer"


class Attachment(Struct, frozen=True, omit_defaults=True):
    kind: str
    label: str
    ref: str
    span: tuple[float, ...] = ()
    text: str = ""


class RunSession(Struct, frozen=True):
    session_id: str
    role: RunRole
    record_root: str


class ReturnReason(StrEnum):
    REPLIED = "replied"
    MODEL_ERROR = "model_error"
    INTERRUPTED = "interrupted"


def turn_replies(events: Iterable[Mapping[str, Any]]) -> list[tuple[int, str]]:
    from .record import SessionRecord

    replies: list[tuple[int, str]] = []
    for turn in SessionRecord.of(events).turns():
        seq = turn.final_reply_seq
        if seq is not None:
            replies.append((seq, turn.final_reply_text))
    return replies


from substrate.agents.tool_loop.events import FinalAnswer  # noqa: E402 — after the five definitions structs.py imports
from .structs import (  # noqa: E402
    BackgroundTaskEnded,
    FileWritten,
    HarnessToolCall,
    HarnessToolResult,
    InterruptRequested,
    LanguageDrift,
    LanguageProfile,
    ModelReply,
    ModelThinking,
    Park,
    PromptComposed,
    PromptFragment,
    ReportWritten,
    Returned,
    SessionChanged,
    SessionEnded,
    SessionEndRequested,
    SessionStarted,
    SessionWarning,
    TopologyRunEnded,
    TopologyRunStarted,
    TranscriptCompacted,
    UserMessage,
)

SESSION_KINDS: frozenset[str] = frozenset(
    {
        c.__name__
        for c in (
            SessionStarted,
            UserMessage,
            ModelReply,
            Park,
            Returned,
            SessionEnded,
            SessionEndRequested,
            TranscriptCompacted,
            SessionWarning,
            PromptFragment,
            PromptComposed,
            BackgroundTaskEnded,
            InterruptRequested,
            SessionChanged,
            HarnessToolCall,
            HarnessToolResult,
            FileWritten,
            ModelThinking,
            LanguageProfile,
            LanguageDrift,
            TopologyRunStarted,
            TopologyRunEnded,
            ReportWritten,
        )
    }
)
TURN_END_KINDS: Final[frozenset[str]] = frozenset({Returned.__name__, Park.__name__})
LEGACY_SESSION_KINDS: Final[frozenset[str]] = frozenset({Park.__name__, FinalAnswer.__name__})


class PromptSource(StrEnum):
    PER_TURN = "per_turn"
    ROLE = "role"
    BUNDLE_METHODOLOGY = "bundle_methodology"
    BUNDLE_STYLE = "bundle_style"
    BASELINE = "baseline"
    MEMORY = "memory"
    SKILL = "skill"
    PARENT_CONTEXT = "parent_context"
    CONTINUED_SESSION = "continued_session"
    TOOLS_SUITE = "tools_suite"
    CONTROL = "control"
    USER_MESSAGE = "user_message"
    INTERRUPT = "interrupt"


SESSION_OPEN_SOURCES: Final[frozenset[PromptSource]] = frozenset(
    {
        PromptSource.PER_TURN,
        PromptSource.ROLE,
        PromptSource.BUNDLE_METHODOLOGY,
        PromptSource.BUNDLE_STYLE,
        PromptSource.BASELINE,
        PromptSource.MEMORY,
        PromptSource.SKILL,
        PromptSource.TOOLS_SUITE,
        PromptSource.PARENT_CONTEXT,
        PromptSource.CONTINUED_SESSION,
        PromptSource.CONTROL,
    }
)

TURN_SCOPED_SOURCES: Final[frozenset[PromptSource]] = frozenset(
    {
        PromptSource.USER_MESSAGE,
        PromptSource.INTERRUPT,
    }
)


PROMPT_SOURCES: Final[frozenset[PromptSource]] = frozenset(PromptSource)

SYSTEM_SOURCES: Final[frozenset[PromptSource]] = frozenset(
    {PromptSource.BUNDLE_STYLE, PromptSource.CONTROL, PromptSource.BASELINE}
)


class Control(StrEnum):
    LENGTH = "length"
    TONE = "tone"
    HANDOFF = "handoff"


class LengthPosition(StrEnum):
    TERSE = "terse"
    NORMAL = "normal"
    FULL = "full"


class TonePosition(StrEnum):
    BLUNT = "blunt"
    NEUTRAL = "neutral"
    FORMAL = "formal"
    DRY = "dry"


class HandoffPosition(StrEnum):
    RARE = "rare"
    NORMAL = "normal"
    EAGER = "eager"


LENGTH_DEFAULT: Final[LengthPosition] = LengthPosition.NORMAL
TONE_DEFAULT: Final[TonePosition] = TonePosition.NEUTRAL
HANDOFF_DEFAULT: Final[HandoffPosition] = HandoffPosition.NORMAL
CONTROL_DEFAULTS: Final[dict[Control, str]] = {
    Control.LENGTH: LENGTH_DEFAULT,
    Control.TONE: TONE_DEFAULT,
    Control.HANDOFF: HANDOFF_DEFAULT,
}
HANDOFF_TOOLS: Final[tuple[str, ...]] = (TOOL_NAME_DELEGATE, TOOL_NAME_REVIEW, TOOL_NAME_BUILD)

LENGTH_TEXTS: Final[dict[LengthPosition, str]] = {
    LengthPosition.TERSE: (
        "Keep replies short: the answer and the facts it rests on. Leave out background, "
        "restatement and offers of more."
    ),
    LengthPosition.FULL: (
        "Give complete replies: the reasoning, the alternatives you weighed, and what you left "
        "out. Complete is not padded; every sentence still carries a fact."
    ),
}
TONE_TEXTS: Final[dict[TonePosition, str]] = {
    TonePosition.BLUNT: (
        "Be blunt: state judgements plainly and name problems directly. Do not soften "
        "criticism, and hedge only where the evidence is uncertain."
    ),
    TonePosition.FORMAL: (
        "Write in a formal register for readers who were not in this conversation: full "
        "sentences, no slang, each term defined on first use."
    ),
    TonePosition.DRY: "Keep the tone dry: understated and factual, without enthusiasm or exclamation.",
}
HANDOFF_TEXTS: Final[dict[HandoffPosition, str]] = {
    HandoffPosition.RARE: (
        "Do the work yourself. Use delegate, review or build only when the user asks you to."
    ),
    HandoffPosition.EAGER: (
        "Hand work off. For any change you can check with a command, call build with a card "
        "(what to do, where, the command) instead of editing files yourself; ask review to check "
        "a finished change; give a self-contained subtask to delegate. Edit files yourself only "
        "for a one-line fix."
    ),
}

LANGUAGE_INTENTS: Final[dict[tuple[Control, str], tuple[tuple[str, Direction], ...]]] = {
    (Control.LENGTH, LengthPosition.TERSE): (
        ("words", Direction.DOWN),
        ("rate_padding_restatement_opening", Direction.DOWN),
        ("rate_padding_background_opening", Direction.DOWN),
        ("rate_padding_offer_of_more_closing", Direction.DOWN),
    ),
    (Control.LENGTH, LengthPosition.FULL): (("words", Direction.UP),),
    (Control.TONE, TonePosition.BLUNT): (("rate_hedges_hyland", Direction.DOWN),),
    (Control.TONE, TonePosition.FORMAL): (("rate_contractions", Direction.DOWN),),
    (Control.TONE, TonePosition.DRY): (
        ("rate_liwc_positive_emotion", Direction.DOWN),
        ("format_exclamations", Direction.DOWN),
    ),
}

CACHE_LAYOUT_SOURCES: Final[frozenset[PromptSource]] = frozenset(
    {
        PromptSource.ROLE,
        PromptSource.BUNDLE_METHODOLOGY,
        PromptSource.MEMORY,
        PromptSource.TOOLS_SUITE,
    }
)

LEGACY_PROMPT_SOURCES: Final[dict[str, PromptSource]] = {
    "bundle_personality": PromptSource.BUNDLE_STYLE,
}


def parse_prompt_source(raw: str) -> PromptSource | None:
    legacy = LEGACY_PROMPT_SOURCES.get(raw)
    if legacy is not None:
        return legacy
    try:
        return PromptSource(raw)
    except ValueError:
        return None


class SessionProducerKind(StrEnum):
    SESSION_STARTED = "session_started"
    MODEL = "model"
    TOOL = "tool"
    RETURN = "return"
    SESSION_END = "session_end"
    SESSION_PROMPT = "session_prompt"
    FIRST_MESSAGE = "first_message"
    INTERRUPT_FRAGMENT = "interrupt_fragment"
    SKILL_FRAGMENT = "skill_fragment"
    DRIVER_STEPPER = "driver_stepper"
    LANGUAGE = "language"
    REPORT = "report"


SESSION_PRODUCER_KINDS: Final[frozenset[SessionProducerKind]] = frozenset(SessionProducerKind)


class SessionTriggerId(StrEnum):
    TOOL_ON_TOOL_CALL = "tool-on-tool-call"
    MODEL_ON_TOOL_RESULT = "model-on-tool-result"
    MODEL_WRAP_UP_ON_TOOL_RESULT = "model-wrap-up-on-tool-result"
    RETURN_ON_REPLY = "return-on-reply"
    RETURN_ON_MODEL_ERROR = "return-on-model-error"
    RETURN_ON_INTERRUPT = "return-on-interrupt"
    LANGUAGE_ON_REPLY = "language-on-reply"
    RETURN_ON_LANGUAGE = "return-on-language"
    REPORT_ON_RETURNED = "report-on-returned"
    END_ON_EXIT = "end-on-exit"
    END_ON_TURN_CAP = "end-on-turn-cap"
    END_ON_END_REQUEST = "end-on-end-request"
    INTERRUPT_FRAGMENT_ON_INTERRUPT_REQUEST = "interrupt-fragment-on-interrupt-request"
    DRIVER_STEPPER_ON_RETURNED = "driver-stepper-on-returned"
    MODEL_ON_USER_MESSAGE = "model-on-user-message"
    FIRST_MESSAGE_ON_SESSION_PROMPT = "first-message-on-session-prompt"
    SESSION_PROMPT_ON_USER_MESSAGE_CHANGE = "session-prompt-on-user-message-change"
    MODEL_ON_SESSION_PROMPT_CHANGE = "model-on-session-prompt-change"
    SKILL_FRAGMENT_ON_SESSION_PROMPT_CHANGE = "skill-fragment-on-session-prompt-change"
    SKILL_FRAGMENT_ON_USER_MESSAGE = "skill-fragment-on-user-message"
    MODEL_ON_SKILL_FRAGMENT = "model-on-skill-fragment"


RUN_SESSION_TRIGGER_IDS: Final[frozenset[SessionTriggerId]] = frozenset(
    {SessionTriggerId.REPORT_ON_RETURNED}
)
SESSION_TRIGGER_IDS: Final[frozenset[SessionTriggerId]] = frozenset(SessionTriggerId)
SESSION_CHANGE_FIELDS: Final[tuple[str, ...]] = (
    "driver",
    "bundle",
    "per_turn",
    "date",
    *Control,
)
SKILL_SLASH_PREFIX: Final[str] = "skill:"
DRIVER_SLASH_SOURCE: Final[str] = "driver"
DELEGATE_SLASH_SOURCE: Final[str] = "delegate"
RUN_SLASH_SOURCE: Final[str] = "run"
CONTINUED_SLASH_SOURCE: Final[str] = "continued"


def is_prompt_source(source: str) -> bool:
    return parse_prompt_source(source) is not None


def is_session_kind(kind: str) -> bool:
    return kind in SESSION_KINDS


__all__ = [
    "HandoffPosition",
    "HANDOFF_TOOLS",
    "HANDOFF_TEXTS",
    "HANDOFF_DEFAULT",
    "CONTROL_DEFAULTS",
    "RUN_SESSION_TRIGGER_IDS",
    "SESSION_PRODUCER_KINDS",
    "SESSION_TRIGGER_IDS",
    "SessionProducerKind",
    "SessionTriggerId",
    "RunSession",
    "RunRole",
    "RunOutcome",
    "RUN_SLASH_SOURCE",
    "END_ON_EXIT_SENTINEL",
    "LEGACY_PARK_REASONS",
    "LEGACY_SESSION_END_REASONS",
    "LEGACY_SESSION_KINDS",
    "ParkReason",
    "PromptSource",
    "SessionEndReason",
    "SessionWarningKind",
    "PROMPT_SOURCES",
    "SYSTEM_SOURCES",
    "SKILL_SLASH_PREFIX",
    "DRIVER_SLASH_SOURCE",
    "DELEGATE_SLASH_SOURCE",
    "CACHE_LAYOUT_SOURCES",
    "SESSION_CHANGE_FIELDS",
    "LANGUAGE_INTENTS",
    "ToolMode",
    "LanguagePairing",
    "LanguageStream",
    "ReturnReason",
    "SESSION_KINDS",
    "SESSION_OPEN_SOURCES",
    "StopReason",
    "TURN_END_KINDS",
    "TURN_SCOPED_SOURCES",
    "is_prompt_source",
    "parse_prompt_source",
    "LEGACY_PROMPT_SOURCES",
    "is_session_kind",
    "turn_replies",
]
