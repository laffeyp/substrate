# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from substrate.kernel.topology import Fragment


def test_best_of_n_fragment_returns_a_fragment_of_bodies() -> None:
    """``best_of_n_fragment`` is a declaration ``Fragment`` built from bodies: the four loop
    Producer kinds (pinned) and the three Triggers, no initial and no termination (the caller sets
    both)."""
    from substrate.agents.patterns.best_of_n import best_of_n_fragment

    async def _draft(_inp: object) -> object:  # a throwaway body — only the shape is under test
        yield None

    async def _validate(_inp: object) -> object:
        yield None

    frag = best_of_n_fragment(
        n=2,
        max_rounds=1,
        draft_body=_draft,  # type: ignore[arg-type]
        validate_body=_validate,  # type: ignore[arg-type]
        deterministic=True,
    )
    assert isinstance(frag, Fragment)
    assert [p.kind for p in frag.producers] == ["seeder", "drafter", "validator", "judge"]
    assert [t.id for t in frag.triggers] == ["draft", "validate", "judge"]
    assert [v.wire_name for v in frag.views] == ["verdicts"]
