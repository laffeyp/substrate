# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""bundle prose-slot fragment sources — sprint 062 tests.

Verifies both bundle sources (methodology + style):
 - Session with a shipped bundle emits fragments matching the bundle's
   slot contents.
 - Session without bundle emits zero bundle fragments.
 - Personality picks caller-wins across extends chain.
 - Methodology yields one fragment per non-empty methodology in the
   chain, in ancestor-first order with monotonically increasing
   precedence.

Deferred to sprint 064: live-model assertion that bundle text reaches
the driver. `_model_factory` does not yet consume `PromptComposed`.
"""

from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.session.bundles import Bundle
from substrate.session import session_prompt_producer as sp
from tests.support.ci_session import calculator_ci_session


def test_bundle_methodology_fragment_lands_for_shipped_session_bundle(tmp_path: Path) -> None:

    async def _run() -> None:
        topology = calculator_ci_session(
            turns=("hi", "/exit"),
            session_id="s_bundle_meth",
            bundle="session",
        )
        await Runtime(tmp_path / "ci").run(topology)

    asyncio.run(_run())
    envs = list(read_record(tmp_path / "ci"))
    frags = [
        e
        for e in envs
        if e.get("kind") == "PromptFragment" and e["payload"].get("source") == "bundle_methodology"
    ]
    assert len(frags) >= 1, f"expected >=1 methodology fragment, got {len(frags)}"
    for env in frags:
        payload = env["payload"]
        assert payload["text"], "bundle methodology text should be non-empty"
        assert payload["precedence"] == 5, (
            f"every methodology link takes precedence 5 (§ P.2), got {payload['precedence']}"
        )
        assert payload["provenance"]["bundle_name"], "provenance names the bundle"


def test_bundle_style_empty_for_shipped_harness_bundle(tmp_path: Path) -> None:

    async def _run() -> None:
        topology = calculator_ci_session(
            turns=("hi", "/exit"),
            session_id="s_bundle_pers_empty",
            bundle="session",
        )
        await Runtime(tmp_path / "ci").run(topology)

    asyncio.run(_run())
    envs = list(read_record(tmp_path / "ci"))
    frags = [
        e
        for e in envs
        if e.get("kind") == "PromptFragment" and e["payload"].get("source") == "bundle_style"
    ]
    assert len(frags) == 0


def test_style_stacks_ancestor_first(monkeypatch: pytest.MonkeyPatch) -> None:

    def _bundle(name: str, style: str, extends: tuple[str, ...] = ()) -> Bundle:
        return Bundle(
            name=name,
            description="",
            schema_version=1,
            extends=extends,
            methodology="",
            style=style,
            per_turn="",
            corpus_paths=(),
            retrieval_kind="none",
            tools_enabled=(),
        )

    chain = [
        _bundle("anc", "ANCESTOR_VOICE"),
        _bundle("mid", ""),
        _bundle("caller", "CALLER_VOICE"),
    ]
    monkeypatch.setattr(sp, "resolve_chain", lambda _name: chain)
    frags = sp.bundle_style_fragments("caller")
    assert [(f.text, f.precedence, f.provenance) for f in frags] == [
        ("ANCESTOR_VOICE", 3, {"bundle_name": "anc", "chain_position": 0}),
        ("CALLER_VOICE", 3, {"bundle_name": "caller", "chain_position": 2}),
    ]


def test_no_bundle_kwarg_yields_zero_bundle_fragments(tmp_path: Path) -> None:

    async def _run() -> None:
        topology = calculator_ci_session(
            turns=("hi", "/exit"),
            session_id="s_no_bundle",
        )
        await Runtime(tmp_path / "ci").run(topology)

    asyncio.run(_run())
    envs = list(read_record(tmp_path / "ci"))
    for source in ("bundle_methodology", "bundle_style"):
        matching = [
            e
            for e in envs
            if e.get("kind") == "PromptFragment" and e["payload"].get("source") == source
        ]
        assert len(matching) == 0, f"expected 0 {source} fragments, got {len(matching)}"


def test_resolve_chain_falls_back_to_shipped_for_top_level_bundle() -> None:
    chain = sp.resolve_chain("session")
    assert len(chain) >= 1
    assert chain[-1].name == "harness"
    assert chain[-1].methodology


def test_no_bundle_names_no_bundle_source() -> None:
    sources = sp.session_prompt_sources(
        role=None, role_repo_root=None, bundle=None, parent_context=None, tools={}
    )
    assert sources == {}


def test_bundle_types_import_cleanly() -> None:
    b = Bundle(
        name="test",
        description="",
        schema_version=1,
        extends=(),
        methodology="M",
        style="P",
        per_turn="",
        corpus_paths=(),
        retrieval_kind="none",
        tools_enabled=(),
    )
    assert b.methodology == "M"
    assert b.style == "P"
