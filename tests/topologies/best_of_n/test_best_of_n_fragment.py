# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the best-of-N loop is a Topology of four Producers for another to include."""

from __future__ import annotations

from substrate.topologies.best_of_n.topology import best_of_n_fragment, best_of_n_topology


def test_best_of_n_is_a_part_with_four_producers_and_no_initial_one() -> None:
    async def _draft(_inp: object) -> object:
        yield None

    async def _validate(_inp: object) -> object:
        yield None

    rounds = best_of_n_topology(
        n=2,
        max_rounds=1,
        draft_body=_draft,  # type: ignore[arg-type]
        validate_body=_validate,  # type: ignore[arg-type]
        deterministic=True,
    )
    assert rounds.initial == ()
    assert [p.kind for p in rounds.producers] == ["seeder", "drafter", "validator", "judge"]
    assert [t.id for t in rounds.triggers] == ["draft", "validate", "judge"]
    assert [v.wire_name for v in rounds.views] == ["verdicts"]


def test_the_old_name_gives_the_same_loop() -> None:
    assert best_of_n_fragment is best_of_n_topology
