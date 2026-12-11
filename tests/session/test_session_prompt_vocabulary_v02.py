# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Session-vocabulary v0.2 lock — PromptFragment + PromptComposed + PromptSource StrEnum.

Locks the Struct field shape, msgspec round-trip, and the kind-name/enum
integrity. The composer at `session/composer.py` emits PromptComposed;
the six fragment producers under `session/*_producer.py` emit PromptFragment.
"""

from __future__ import annotations

import msgspec

from substrate.session import PromptComposed, PromptFragment
from substrate.session.structs import (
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
from substrate.session.vocabulary import (
    PROMPT_SOURCES,
    SESSION_KINDS,
    SESSION_OPEN_SOURCES,
    TURN_SCOPED_SOURCES,
    PromptSource,
    is_prompt_source,
    is_session_kind,
)


def test_prompt_fragment_round_trips_through_msgspec() -> None:
    """A PromptFragment survives msgspec.to_builtins + msgspec.convert with
    every field intact. Provenance carries arbitrary jsonable dicts. A
    StrEnum member in the `source` field serialises as its string value."""
    f = PromptFragment(
        source=PromptSource.ROLE,
        text="You are a code reviewer.",
        precedence=0,
        provenance={"role_name": "reviewer", "resolved_from": "/tmp/prompts/reviewer.md"},
    )
    raw = msgspec.to_builtins(f)
    assert raw == {
        "source": "role",
        "text": "You are a code reviewer.",
        "precedence": 0,
        "provenance": {"role_name": "reviewer", "resolved_from": "/tmp/prompts/reviewer.md"},
    }
    rebuilt = msgspec.convert(raw, PromptFragment)
    assert rebuilt == f


def test_prompt_composed_round_trips_through_msgspec() -> None:
    """A PromptComposed survives msgspec.to_builtins + msgspec.convert.
    msgspec preserves the tuple in the builtins form; JSON encoding
    (msgspec.json.encode) lands it as an array; convert reads either
    shape back to a tuple. Round-trip via encode/decode keeps every
    field intact."""
    c = PromptComposed(
        text="alpha\n\nbravo\n\ncharlie",
        fragment_seqs=(3, 7, 12),
        total_tokens=6,
        strategy="precedence_join",
    )
    encoded = msgspec.json.encode(c)
    rebuilt = msgspec.json.decode(encoded, type=PromptComposed)
    assert rebuilt == c
    # to_builtins keeps the tuple; convert accepts tuple or list.
    raw = msgspec.to_builtins(c)
    assert raw["text"] == "alpha\n\nbravo\n\ncharlie"
    assert tuple(raw["fragment_seqs"]) == (3, 7, 12)
    assert raw["total_tokens"] == 6
    assert raw["strategy"] == "precedence_join"


def test_prompt_composed_empty_cohort_shape() -> None:
    """An empty cohort composes to empty text and empty fragment_seqs.
    The composer emits this rather than skipping — the record shows the
    turn had no fragments (see sprint 059's observation contract)."""
    c = PromptComposed(text="", fragment_seqs=(), total_tokens=0, strategy="precedence_join")
    raw = msgspec.to_builtins(c)
    assert tuple(raw["fragment_seqs"]) == ()
    assert raw["text"] == ""
    assert raw["total_tokens"] == 0
    # JSON round-trip lands empty list; decode restores empty tuple.
    encoded = msgspec.json.encode(c)
    rebuilt = msgspec.json.decode(encoded, type=PromptComposed)
    assert rebuilt.fragment_seqs == ()


def test_kind_name_constants_match_struct_qualnames() -> None:
    """Each kind name in SESSION_KINDS, written here as a literal, equals its msgspec
    Struct's class name, and the literals are exactly SESSION_KINDS. A drift here would let the topology declare a
    subscription filter on one string and the Struct emit under a different
    name — the exact silent-typo class this constants module exists to
    catch (see the vocabulary.py module docstring)."""
    expected = {
        "SessionStarted": SessionStarted,
        "UserMessage": UserMessage,
        "ModelReply": ModelReply,
        "Park": Park,
        "Returned": Returned,
        "SessionEnded": SessionEnded,
        "SessionEndRequested": SessionEndRequested,
        "TranscriptCompacted": TranscriptCompacted,
        "SessionWarning": SessionWarning,
        "PromptFragment": PromptFragment,
        "PromptComposed": PromptComposed,
        "BackgroundTaskEnded": BackgroundTaskEnded,
        "InterruptRequested": InterruptRequested,
        "SessionChanged": SessionChanged,
        "HarnessToolCall": HarnessToolCall,
        "HarnessToolResult": HarnessToolResult,
        "FileWritten": FileWritten,
        "ModelThinking": ModelThinking,
        "LanguageProfile": LanguageProfile,
        "LanguageDrift": LanguageDrift,
        "TopologyRunStarted": TopologyRunStarted,
        "TopologyRunEnded": TopologyRunEnded,
        "ReportWritten": ReportWritten,
    }
    for kind, struct in expected.items():
        assert kind == struct.__name__
        assert kind in SESSION_KINDS
    assert set(expected) == SESSION_KINDS


def test_session_kinds_frozenset_includes_the_two_v02_names() -> None:
    """SESSION_KINDS covers the v0.2 prompt kinds; is_session_kind returns True for each."""
    assert PromptFragment.__name__ in SESSION_KINDS
    assert PromptComposed.__name__ in SESSION_KINDS
    assert is_session_kind(PromptFragment.__name__)
    assert is_session_kind(PromptComposed.__name__)
    assert "SessionStarted" in SESSION_KINDS
    assert "UserMessage" in SESSION_KINDS


def test_session_kinds_is_exactly_the_session_structs() -> None:
    """K266: SESSION_KINDS names every event Struct the session package exports, and nothing
    else, so a new Struct cannot ship unlisted (BackgroundTaskEnded and InterruptRequested were
    missing until K266). ToolCall and ToolResult are tool_loop's, borrowed."""
    import msgspec

    import substrate.session as session
    from substrate.session import vocabulary

    structs = {
        name
        for name, obj in vars(session).items()
        if isinstance(obj, type)
        and issubclass(obj, msgspec.Struct)
        and obj.__module__.startswith(session.__name__)
        # v0.14 (§ Z.1): RunSession, a payload part of a run's events, is defined in the
        # vocabulary module, which defines no events.
        and obj.__module__ != vocabulary.__name__
        # Service-side Structs that arrived when session unified at top level per r4:932-933
        # (DelegateArgs, ApplicationSpec, SlotSpec, etc.). Not session event kinds.
        and not obj.__module__.endswith(".delegate")
        and not obj.__module__.endswith(".application_registry")
        and not obj.__module__.endswith(".bundles")
    }
    assert structs == set(SESSION_KINDS)
    assert is_session_kind("BackgroundTaskEnded")


def test_prompt_source_enum_has_all_v02_plus_interrupt_values() -> None:
    """PromptSource is the StrEnum. Every v0.2 source name plus the
    Phase-8 interrupt member is present; is_prompt_source returns True
    for each; a bogus name returns False."""
    expected = {
        PromptSource.PER_TURN,
        PromptSource.ROLE,
        PromptSource.BUNDLE_METHODOLOGY,
        PromptSource.BUNDLE_STYLE,
        PromptSource.BASELINE,
        PromptSource.MEMORY,
        PromptSource.SKILL,
        PromptSource.PARENT_CONTEXT,
        PromptSource.CONTINUED_SESSION,  # v0.19 § AD (K346): a conversation held elsewhere
        PromptSource.TOOLS_SUITE,
        PromptSource.CONTROL,  # v0.8 § T (K296): the Length and Tone texts
        PromptSource.USER_MESSAGE,
        PromptSource.INTERRUPT,
    }
    assert PROMPT_SOURCES == expected
    for source in expected:
        assert is_prompt_source(source)
    assert not is_prompt_source("bogus_source_name")
    assert not is_prompt_source("")


def test_prompt_source_string_values_are_the_documented_values() -> None:
    """The wire representation of a PromptSource member is the string,
    not an enum ordinal. Session-vocabulary.md § I documents each
    string; a drift here would silently rename the source on the wire
    and break every downstream reader keying on the value."""
    assert PromptSource.PER_TURN == "per_turn"
    assert PromptSource.ROLE == "role"
    assert PromptSource.BUNDLE_METHODOLOGY == "bundle_methodology"
    assert PromptSource.BUNDLE_STYLE == "bundle_style"
    # § P.1: records before v0.4 name the style source `bundle_personality`.
    assert is_prompt_source("bundle_personality")
    assert PromptSource.PARENT_CONTEXT == "parent_context"
    assert PromptSource.TOOLS_SUITE == "tools_suite"
    assert PromptSource.USER_MESSAGE == "user_message"


def test_session_open_and_turn_scoped_partition_prompt_sources() -> None:
    """SESSION_OPEN_SOURCES and TURN_SCOPED_SOURCES together cover every
    PromptSource member exactly once — the split FragmentCohort enforces.
    role, bundle_methodology, bundle_style, tools_suite,
    parent_context fire once at RunStarted and appear in every turn's
    PromptComposed. Since v0.4 (§ P.2) per_turn is session-open too: written
    once, placed after every message. user_message (records before K261) and
    interrupt reach one prompt only."""
    assert SESSION_OPEN_SOURCES == {
        PromptSource.PER_TURN,
        PromptSource.ROLE,
        PromptSource.BUNDLE_METHODOLOGY,
        PromptSource.BUNDLE_STYLE,
        PromptSource.BASELINE,
        PromptSource.MEMORY,
        PromptSource.SKILL,
        PromptSource.TOOLS_SUITE,
        PromptSource.PARENT_CONTEXT,
        PromptSource.CONTINUED_SESSION,  # v0.19 § AD (K346): written once at session open
        PromptSource.CONTROL,  # v0.8 § T (K296): written at session open, like the style
    }
    assert TURN_SCOPED_SOURCES == {
        PromptSource.USER_MESSAGE,
        PromptSource.INTERRUPT,
    }
    assert SESSION_OPEN_SOURCES.isdisjoint(TURN_SCOPED_SOURCES)
    assert SESSION_OPEN_SOURCES | TURN_SCOPED_SOURCES == PROMPT_SOURCES
