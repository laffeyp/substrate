# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The unified session package: the session topology and its service, per r4:932-933.

Holds events, TurnState reducer View, prompts, SessionRecord, SessionConfig, the
session_topology constructor, delegate, application_registry, pair_coding_composite,
templates, runs/, bundles, workspace, mcp_channel, naming, and the SessionRegistry service.
"""

from __future__ import annotations

# Prime the session vocabulary module BEFORE any other session file loads. `vocabulary.py`
# and `structs.py` participate in a late-bound circular reference (vocabulary.py's
# `from .structs import` at module bottom relies on structs being fully loaded; structs
# imports top-of-vocabulary names at its top). Loading vocabulary first ensures structs
# finds a fully-loaded vocabulary and vocabulary finds a fully-loaded structs.
from . import vocabulary as _vocabulary  # noqa: F401 — primes the session import order

from .application_registry import (
    ApplicationRuns,
    ApplicationSpec,
    ManifestError,
    SlotKind,
    SlotSpec,
    load_manifests,
    spec_to_wire,
)
from .delegate import (
    SESSION_ENDED_MID_DELEGATE,
    DelegateArgs,
    make_delegate,
    prefix_context_slice,
)
from .notices import background_notice, run_notice
from .pair_coding_composite import pair_coding_application
from .templates.interpolate import TemplateError, parse_template_header, render
from .topology import (
    Attachment,
    BackgroundTaskEnded,
    FileWritten,
    FinalAnswer,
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
    ToolCall,
    ToolResult,
    TopologyRunEnded,
    TopologyRunStarted,
    TranscriptCompacted,
    UserMessage,
    resolve_driver_context,
    resolve_driver_context_tokens,
    session_topology,
    thinking_frames,
)

__all__ = [
    "Attachment",
    "BackgroundTaskEnded",
    "FileWritten",
    "FinalAnswer",
    "HarnessToolCall",
    "HarnessToolResult",
    "InterruptRequested",
    "LanguageDrift",
    "LanguageProfile",
    "ModelReply",
    "ModelThinking",
    "Park",
    "PromptComposed",
    "PromptFragment",
    "ReportWritten",
    "Returned",
    "SESSION_ENDED_MID_DELEGATE",
    "SessionChanged",
    "SessionEnded",
    "SessionEndRequested",
    "SessionStarted",
    "SessionWarning",
    "ToolCall",
    "ToolResult",
    "TopologyRunEnded",
    "TopologyRunStarted",
    "TranscriptCompacted",
    "UserMessage",
    "ApplicationRuns",
    "ApplicationSpec",
    "DelegateArgs",
    "ManifestError",
    "SlotKind",
    "SlotSpec",
    "TemplateError",
    "load_manifests",
    "make_delegate",
    "pair_coding_application",
    "parse_template_header",
    "prefix_context_slice",
    "render",
    "resolve_driver_context",
    "resolve_driver_context_tokens",
    "background_notice",
    "run_notice",
    "thinking_frames",
    "session_topology",
    "spec_to_wire",
]
