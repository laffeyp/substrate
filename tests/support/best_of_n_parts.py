# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Scripted draft and validate bodies, and the best-of-N topology the pattern tests run."""

from collections.abc import AsyncIterator
from typing import Any

from substrate.topology.definition import Initial, Topology
from substrate.termination.recipes import any_of, threshold_count
from substrate.termination.policy import quiescence
from substrate.topologies.best_of_n import Candidate, Verdict, best_of_n_fragment


def draft_factory(good_from_round: int):  # type: ignore[no-untyped-def]
    async def draft(inp: Any) -> AsyncIterator[Candidate]:
        rnd, slot = int(inp.get("round", 1)), int(inp.get("slot", 0))
        yield Candidate(
            round=rnd, slot=slot, response=("GOOD" if rnd >= good_from_round else "BAD")
        )

    return lambda: draft


def validate_factory(pass_slots: set[int]):  # type: ignore[no-untyped-def]
    async def validate(inp: Any) -> AsyncIterator[Verdict]:
        rnd, slot, resp = (
            int(inp.get("round", 1)),
            int(inp.get("slot", 0)),
            str(inp.get("response", "")),
        )
        ok = resp == "GOOD" and slot in pass_slots
        yield Verdict(
            round=rnd,
            slot=slot,
            passed=ok,
            returncode=0 if ok else 1,
            summary="ok" if ok else "fail",
        )

    return lambda: validate


def topology(
    *,
    n: int,
    max_rounds: int,
    draft_factory: Any,
    validate_factory: Any,
    validator_schemas: list[type] | None = None,
) -> Topology:
    frag = best_of_n_fragment(
        n=n,
        max_rounds=max_rounds,
        draft_body=draft_factory(),
        validate_body=validate_factory(),
        validator_emits=tuple(validator_schemas or [Verdict]),
    )
    return Topology(
        producers=frag.producers,
        views=frag.views,
        triggers=frag.triggers,
        initial=(Initial(frag.producers[0], None),),
        termination=any_of(
            threshold_count("Solved", 1),
            threshold_count("Exhausted", 1),
            quiescence(),
        ),
    )
