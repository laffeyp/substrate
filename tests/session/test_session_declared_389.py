# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 389 — session converted from the builder form to a frozen ``Topology``.

Stage 5, group 8 (the last conversion). ``session_topology`` was a ``topo(b)`` builder with
author-typed string names and a ``b.instrument`` call; it is now a frozen ``Topology`` built from
typed parts. Every Producer kind, Trigger id and View name is pinned to the committed record's
string: View names via ``_Vocab``, Producer kinds and Trigger ids via ``SessionProducerKind`` /
``SessionTriggerId`` (each a contract ``ci.py`` / the daemon / the session tests read, so a derived (kebab-cased) form would move the
record and break those readers. The ``SessionStarted`` instrument becomes a stateless Producer plus
a Trigger on the ``RunStarted`` lifecycle kind (declared ``external``). The ``tool`` Producer keeps
``prev_write`` across its firings, so it uses the declaration's ``state=`` form (card 388); every
other Producer body is stateless (``start=``).

The conversion moves only each Producer's ``fingerprint.qualname`` — every factory ``<lambda>``
becomes the body function the declaration composes from — so a fresh CI run of the converted
declaration equals the committed ci_mode record under a committed old->new map of exactly those
eight qualname renames: zero divergences. The map is committed under
``tests/golden/name_map_session_389.json``.
"""

from __future__ import annotations

import json
from pathlib import Path

from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.record_views.divergence import all_divergences
from substrate.kernel.topology import Topology
from substrate import topologies as bundled
from substrate.session import session_topology
from substrate.session.ci import ci_session_topology
from substrate.agents.tool_loop.events import FinalAnswer, ToolCall, ToolResult
from substrate.topologies.tool_loop import _tool_factory as _tool_loop_tool_factory
from substrate.tools import CALCULATOR
from tests.support.session_build import session_config

_GOLDEN = Path(__file__).parent.parent / "golden"

_PRODUCER_KINDS = [
    "session_started",
    "model",
    "tool",
    "return",
    "session_end",
    "session_prompt",
    "interrupt_fragment",
    "skill_fragment",
]
_TRIGGER_IDS = [
    "session_started",
    "session-prompt-on-user-message-change",
    "skill-fragment-on-user-message",
    "skill-fragment-on-session-prompt-change",
    "model-on-session-prompt-change",
    "model-on-skill-fragment",
    "tool-on-tool-call",
    "model-on-tool-result",
    "model-wrap-up-on-tool-result",
    "return-on-reply",
    "return-on-model-error",
    "return-on-interrupt",
    "model-on-user-message",
    "interrupt-fragment-on-interrupt-request",
    "end-on-exit",
    "end-on-turn-cap",
    "end-on-end-request",
]
_VIEWS = [
    "results",
    "user_turns",
    "user_messages",
    "returned_turns",
    "fragment_cohort",
    "session_settings",
    "turn_history",
    "turn_state",
]


def _name_map() -> dict[str, str]:
    return json.loads((_GOLDEN / "name_map_session_389.json").read_text())


def _ci_base() -> Topology:
    """The exact ``session_topology`` configuration ``ci.py`` wraps (the committed ci_mode record)."""
    return session_topology(
        config=session_config(
            driver=DeterministicResponder(seed=0),
            seed="you are a companion in a terminal session",
            tools=CALCULATOR,
            turn_max_steps=8,
            session_id="s_CI",
            workspace_path="/tmp/session-ci",  # noqa: S108 — a label on the record
        )
    )


def test_session_is_a_topology_built_from_typed_parts() -> None:
    """``session_topology`` returns a frozen ``Topology`` (not a builder callback), carrying the
    committed record's Producer kinds, Trigger ids (the instrument's ``session_started`` first),
    Views and lifecycle ``external`` kinds, in registration order."""
    topo = _ci_base()
    assert isinstance(topo, Topology)
    assert [p.kind for p in topo.producers] == _PRODUCER_KINDS
    assert [t.id for t in topo.triggers] == _TRIGGER_IDS
    assert [v.wire_name for v in topo.views] == _VIEWS
    assert len(topo.initial) == 1 and topo.initial[0].producer.kind == "session_prompt"
    assert {e.__name__ for e in topo.external} == {
        "RunStarted",
        "ProducerCompleted",
        "ProducerFailed",
        "ProducerCancelled",
        "SessionEndRequested",
        "InterruptRequested",
    }


def test_only_the_tool_producer_is_stateful() -> None:
    """``tool`` keeps ``prev_write`` across its firings, so it uses the ``state=`` form (card 388);
    every other Producer body is stateless (``start=``, no ``state``)."""
    producers = {p.kind: p for p in _ci_base().producers}
    assert producers["tool"].state is not None
    for kind, p in producers.items():
        if kind != "tool":
            assert p.state is None, f"{kind} should be stateless"


def test_tool_loop_imports_still_resolve() -> None:
    """session borrows ``_tool_factory`` and the three Structs from ``tool_loop`` byte-identical
    (card 387 kept them); the conversion must leave that import path working."""
    assert callable(_tool_loop_tool_factory)
    assert callable(_tool_loop_tool_factory({}))  # a zero-arg factory returning the run_tool body
    assert (ToolCall.__name__, ToolResult.__name__, FinalAnswer.__name__) == (
        "ToolCall",
        "ToolResult",
        "FinalAnswer",
    )


async def test_declaration_equals_committed_record_under_name_map(tmp_path: Path) -> None:
    """A fresh CI run of the converted session declaration equals the committed ci_mode record
    under the name map — zero divergences; only the eight ``fingerprint.qualname`` strings move."""
    committed = bundled.record_path("session")
    new_root = tmp_path / "session"
    result = await Runtime(new_root).run(ci_session_topology())
    assert result.status == "finalised"

    started = {
        e["payload"]["producer"]["kind"]
        for e in read_record(str(new_root))
        if e["kind"] == "substrate.ProducerStarted"
    }
    # the deterministic CI driver replies without tool calls, so `tool` never starts; the turn
    # machinery (prompt -> model -> return) and the /exit -> session_end path do.
    assert {"session_started", "session_prompt", "model", "return", "session_end"} <= started

    diffs = all_divergences(str(committed), str(new_root), _name_map())
    assert diffs == [], f"session: {diffs}"


async def test_run_is_reproducible(tmp_path: Path) -> None:
    """Two fresh CI runs are identical under an empty map — the ``state=`` body is fresh per run, so
    no ``prev_write`` leaks across runs."""
    roots = []
    for i in range(2):
        root = tmp_path / f"run{i}"
        await Runtime(root).run(ci_session_topology())
        roots.append(root)
    assert all_divergences(str(roots[0]), str(roots[1]), {}) == []
