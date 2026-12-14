# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 360 — the Golden Master over the committed CI-mode records of the examples.

A fresh `ci_mode` run is `first_divergence`-equivalent to the record committed under its
`examples/<name>/records/ci_mode.record/`. The committed records are the master; a change to an
example's frames fails this test until `uv run python scripts/gen_topology_records.py`
regenerates and re-commits that record.

The list is DRAWN FROM DISK, not hand-typed, so a dropped example is caught two ways: the count
assertion (exactly ten) and the directory-vs-factory cross-check (every record directory has a
CI configuration and vice versa). `tool_loop` keeps its record under `examples/` too, and is
checked by the agent library's own golden master.

Equivalence is 359's comparator with an empty name map; the card's invariant that it agrees with
`first_divergence` is asserted alongside every comparison.
"""

from __future__ import annotations

from pathlib import Path

import pytest

import substrate.examples

from substrate.examples.ci_configurations import CI_CONFIGURATIONS, record_path
from substrate.testing_support.time_budget import run_as_recorded
from substrate.record.projections.divergence import all_divergences, first_divergence

_EXPECTED = frozenset(
    {
        "adversarial_pair",
        "debate",
        "game_of_life",
        "game_of_life_glider",
        "intel_asymmetry",
        "natural_conversation",
        "natural_conversation_bare",
        "pair_coding",
        "prisoners_dilemma",
        "recursive_decomposition",
    }
)

_EXAMPLES_ROOT = Path(substrate.examples.__file__).resolve().parent
_RECORDED_ELSEWHERE = frozenset({"tool_loop"})


def _record_directories() -> list[str]:
    dirs = [p.parent.parent.name for p in _EXAMPLES_ROOT.glob("*/records/ci_mode.record")]
    return sorted(set(dirs) - _RECORDED_ELSEWHERE)


_RECORD_DIRS: list[str] = _record_directories()


def test_exactly_ten_examples_with_committed_records() -> None:
    assert len(_RECORD_DIRS) == 10, (
        f"expected 10 committed ci_mode.record directories under {_EXAMPLES_ROOT}, "
        f"found {len(_RECORD_DIRS)}: {_RECORD_DIRS}"
    )
    assert set(_RECORD_DIRS) == _EXPECTED, (
        f"committed record directories differ from the card's 10 names; "
        f"missing {_EXPECTED - set(_RECORD_DIRS)}, extra {set(_RECORD_DIRS) - _EXPECTED}"
    )
    assert set(_RECORD_DIRS) == set(CI_CONFIGURATIONS), (
        f"record directories and CI configurations disagree; "
        f"directories without a configuration {set(_RECORD_DIRS) - set(CI_CONFIGURATIONS)}, "
        f"configurations without a directory {set(CI_CONFIGURATIONS) - set(_RECORD_DIRS)}"
    )


@pytest.mark.parametrize("example", _RECORD_DIRS)
async def test_fresh_ci_run_matches_committed_record(example: str, tmp_path: Path) -> None:
    committed = record_path(example)
    assert committed.exists(), f"{example}: committed record missing at {committed}"

    fresh = tmp_path / f"{example}-fresh"
    envelopes = await run_as_recorded(fresh, CI_CONFIGURATIONS[example])

    diffs = all_divergences(envelopes, committed, {})
    first = first_divergence(envelopes, committed)
    assert (diffs == []) == (first is None), (
        f"{example}: comparator and first_divergence disagree — "
        f"all_divergences={[(d.seq, d.field) for d in diffs]}, first_divergence={first}"
    )
    assert diffs == [], (
        f"{example}: fresh ci_mode run diverges from its committed record at "
        f"{[(d.seq, d.field) for d in diffs]} (first at seq {first})"
    )
