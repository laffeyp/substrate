# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 360 — the Golden Master over the 14 committed CI-mode records of the bundled topologies.

A fresh `ci_mode` run is `first_divergence`-equivalent to the record committed under its
`records/ci_mode.record/`. The committed records are the master; a later
refactor stage that changes a topology's frames fails this test until it regenerates and
re-commits that topology's record (`uv run python scripts/gen_topology_records.py`).

The topology list is DRAWN FROM DISK — the `records/ci_mode.record/` directories under
`src/substrate/topologies/` — not hand-typed, so a dropped topology is caught two ways: the count
assertion (exactly 14) and the directory-vs-factory cross-check (every record directory has a
live BUNDLED factory and vice versa). A directory name maps to its BUNDLED factory key through
`bundled.record_path`, which already carries the one rename in play (`pair_coding` directory <-
`pair_coding_chunked` key).

Equivalence is 359's comparator with an empty name map; the card's invariant that it agrees with
`first_divergence` is asserted alongside every comparison.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from substrate.record_views.divergence import all_divergences, first_divergence
from substrate import topologies as bundled
from substrate.agents.testing.time_budget import run_as_recorded

_EXPECTED_14 = frozenset(
    {
        "adversarial_pair",
        "best_of_n_verified",
        "code_review",
        "debate",
        "fanout_review",
        "game_of_life",
        "game_of_life_glider",
        "intel_asymmetry",
        "natural_conversation",
        "natural_conversation_bare",
        "pair_coding",
        "prisoners_dilemma",
        "recursive_decomposition",
        "research_sweep",
    }
)

_SUBSTRATE_ROOT = Path(__file__).resolve().parent.parent.parent / "src" / "substrate"
_TOPOLOGIES_ROOT = _SUBSTRATE_ROOT / "topologies"
_PATTERNS_ROOT = _SUBSTRATE_ROOT / "agents" / "patterns"


def _record_directories() -> list[str]:
    dirs = [
        p.parent.parent.name
        for root in (_TOPOLOGIES_ROOT, _PATTERNS_ROOT)
        for p in root.glob("*/records/ci_mode.record")
    ]
    return sorted(dirs)


_DIR_TO_KEY: dict[str, str] = {
    bundled.record_path(key).parent.parent.name: key for key in bundled.names()
}

_FACTORIES = set(_DIR_TO_KEY)

_RECORD_DIRS: list[str] = _record_directories()


def test_exactly_eighteen_topologies_with_committed_records() -> None:
    assert len(_RECORD_DIRS) == 14, (
        f"expected 14 committed ci_mode.record directories under {_TOPOLOGIES_ROOT}, "
        f"found {len(_RECORD_DIRS)}: {_RECORD_DIRS}"
    )
    assert set(_RECORD_DIRS) == _EXPECTED_14, (
        f"committed record directories differ from the card's 14 names; "
        f"missing {_EXPECTED_14 - set(_RECORD_DIRS)}, extra {set(_RECORD_DIRS) - _EXPECTED_14}"
    )
    assert set(_RECORD_DIRS) == _FACTORIES, (
        f"record directories and BUNDLED factories disagree; "
        f"directories without a factory {set(_RECORD_DIRS) - _FACTORIES}, "
        f"factories without a directory {_FACTORIES - set(_RECORD_DIRS)}"
    )
    assert len(bundled.names()) == 14


@pytest.mark.parametrize("topology", _RECORD_DIRS)
async def test_fresh_ci_run_matches_committed_record(topology: str, tmp_path: Path) -> None:
    key = _DIR_TO_KEY.get(topology, topology)
    committed = bundled.record_path(key)
    assert committed.exists(), f"{topology}: committed record missing at {committed}"

    fresh = tmp_path / f"{topology}-fresh"
    factory = bundled.BUNDLED[key]
    envelopes = await run_as_recorded(fresh, factory)

    diffs = all_divergences(envelopes, committed, {})
    first = first_divergence(envelopes, committed)
    assert (diffs == []) == (first is None), (
        f"{topology}: comparator and first_divergence disagree — "
        f"all_divergences={[(d.seq, d.field) for d in diffs]}, first_divergence={first}"
    )
    assert diffs == [], (
        f"{topology}: fresh ci_mode run diverges from its committed record at "
        f"{[(d.seq, d.field) for d in diffs]} (first at seq {first})"
    )
