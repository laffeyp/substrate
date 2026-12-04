"""UI sprint 107, repurposed in sprint 513: a kind is its event struct's class name.

The per-kind string constants are gone; consumers compare `Struct.__name__`. What stays pinned here
is the three frozensets in `session/vocabulary.py`: each must enumerate exactly the Structs named
below, and `TOOL_RESULT` and its siblings in `app` must equal their Structs' names.
"""

from __future__ import annotations

from substrate import app
from substrate.topologies import session as s
from substrate.topologies import tool_loop as tl
from substrate.topologies.session import vocabulary as sv


def test_session_kinds_enumerate_the_session_structs() -> None:
    structs = (
        s.SessionStarted,
        s.UserMessage,
        s.ModelReply,
        s.Park,
        s.Returned,
        s.SessionEnded,
        s.SessionEndRequested,
        s.TranscriptCompacted,
        s.SessionWarning,
        s.PromptFragment,
        s.PromptComposed,
        s.BackgroundTaskEnded,
        s.InterruptRequested,
        s.SessionChanged,
        s.HarnessToolCall,
        s.HarnessToolResult,
        s.FileWritten,
        s.ModelThinking,
        s.LanguageProfile,
        s.LanguageDrift,
        s.TopologyRunStarted,
        s.TopologyRunEnded,
        s.ReportWritten,
    )
    assert sv.SESSION_KINDS == frozenset({c.__name__ for c in structs})
    assert len(sv.SESSION_KINDS) == 23


def test_turn_end_and_legacy_kinds_enumerate_their_structs() -> None:
    assert sv.TURN_END_KINDS == frozenset({s.Returned.__name__, s.Park.__name__})
    assert sv.LEGACY_SESSION_KINDS == frozenset({s.Park.__name__, tl.FinalAnswer.__name__})


def test_app_kind_strings_are_their_struct_names() -> None:
    assert app.MODEL_REPLY == s.ModelReply.__name__
    assert app.TOOL_CALL == tl.ToolCall.__name__
    assert app.TOOL_RESULT == tl.ToolResult.__name__
    assert app.FINAL_ANSWER == tl.FinalAnswer.__name__
