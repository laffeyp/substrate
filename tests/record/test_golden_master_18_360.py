# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 360 — the Golden Master over all 18 committed CI-mode records.

`test_session_topology_bundled.py` pins ONE topology (`session`): a fresh `ci_mode` run is
`first_divergence`-equivalent to the record committed under its `records/ci_mode.record/`. This
file generalises that to every bundled topology. The committed records are the master; a later
refactor stage that changes a topology's frames fails this test until it regenerates and
re-commits that topology's record (`uv run python scripts/gen_topology_records.py`).

The topology list is DRAWN FROM DISK — the `records/ci_mode.record/` directories under
`src/substrate/topologies/` — not hand-typed, so a dropped topology is caught two ways: the count
assertion (exactly 18) and the directory-vs-factory cross-check (every record directory has a
live BUNDLED factory and vice versa). A directory name maps to its BUNDLED factory key through
`bundled.record_path`, which already carries the one rename in play (`pair_coding` directory <-
`pair_coding_chunked` key).

Equivalence is 359's comparator with an empty name map; the card's invariant that it agrees with
`first_divergence` is asserted alongside every comparison.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from substrate.kernel.runtime import Runtime
from substrate.record_views.divergence import all_divergences, first_divergence
from substrate import topologies as bundled
from tests.support.ci_session import calculator_ci_session

# The sixteen topologies named in the card (swebench_repair is research and left the registry). Used only as a fixed cross-check against what is
# discovered on disk and registered in BUNDLED; the parametrization itself runs off the discovered
# directories, so this list never silently drops or adds a topology without a test failure.
_EXPECTED_16 = frozenset(
    {
        "adversarial_pair",
        "best_of_n_verified",
        "code_review",
        "daily",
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
        "session",
    }
)

_SUBSTRATE_ROOT = Path(__file__).resolve().parent.parent.parent / "src" / "substrate"
_TOPOLOGIES_ROOT = _SUBSTRATE_ROOT / "topologies"
_PATTERNS_ROOT = _SUBSTRATE_ROOT / "agents" / "patterns"
_SESSION_ROOT = _SUBSTRATE_ROOT / "session"


def _record_directories() -> list[str]:
    """The topology directory names that ship a committed `records/ci_mode.record/`, read off disk."""
    dirs = [
        p.parent.parent.name
        for root in (_TOPOLOGIES_ROOT, _PATTERNS_ROOT)
        for p in root.glob("*/records/ci_mode.record")
    ]
    # Session's records live at substrate/session/records/ (r4:932-933 unified package).
    if (_SESSION_ROOT / "records" / "ci_mode.record").exists():
        dirs.append("session")
    return sorted(dirs)


# directory name (what the card lists) -> the BUNDLED factory key (what runs the fresh ci_mode).
# `record_path(key)` resolves a key to `.../<directory>/records/ci_mode.record`, so inverting it
# over every registered key gives the directory->key map, rename included.
_DIR_TO_KEY: dict[str, str] = {
    bundled.record_path(key).parent.parent.name: key for key in bundled.names()
}

# `session` and `daily` are not bundled: their CI factory needs the calculator's tools, which the
# package does not hold. Their committed records are the same session run.
_CI_SESSION_RECORDS = ("daily", "session")

_RECORD_DIRS: list[str] = _record_directories()


def test_exactly_eighteen_topologies_with_committed_records() -> None:
    """A dropped topology is caught here: the count must be 16, and every committed record
    directory must have a live BUNDLED factory (and vice versa)."""
    assert len(_RECORD_DIRS) == 16, (
        f"expected 16 committed ci_mode.record directories under {_TOPOLOGIES_ROOT}, "
        f"found {len(_RECORD_DIRS)}: {_RECORD_DIRS}"
    )
    assert set(_RECORD_DIRS) == _EXPECTED_16, (
        f"committed record directories differ from the card's 16 names; "
        f"missing {_EXPECTED_16 - set(_RECORD_DIRS)}, extra {set(_RECORD_DIRS) - _EXPECTED_16}"
    )
    # Every record directory maps to a registered factory, and every registered factory has a
    # record directory — a topology removed from BUNDLED or from disk fails this.
    assert set(_RECORD_DIRS) == set(_DIR_TO_KEY) | set(_CI_SESSION_RECORDS), (
        f"record directories and BUNDLED factories disagree; "
        f"directories without a factory {set(_RECORD_DIRS) - set(_DIR_TO_KEY) - set(_CI_SESSION_RECORDS)}, "
        f"factories without a directory {set(_DIR_TO_KEY) - set(_RECORD_DIRS)}"
    )
    assert len(bundled.names()) == 14


@pytest.mark.parametrize("topology", _RECORD_DIRS)
async def test_fresh_ci_run_matches_committed_record(topology: str, tmp_path: Path) -> None:
    """For each of the 16 topologies: a fresh `ci_mode` run is `first_divergence`-equivalent to
    its committed `records/ci_mode.record/`. The comparator (empty map) must agree with
    `first_divergence`, and when it does not match it names the topology and every diverging frame."""
    key = _DIR_TO_KEY.get(topology, topology)
    committed = bundled.record_path(key)
    assert committed.exists(), f"{topology}: committed record missing at {committed}"

    fresh = tmp_path / f"{topology}-fresh"
    factory = calculator_ci_session if key in _CI_SESSION_RECORDS else bundled.BUNDLED[key]
    await Runtime(fresh).run(factory())

    diffs = all_divergences(fresh, committed, {})
    first = first_divergence(fresh, committed)
    # 359's invariant: the empty-map comparator agrees with first_divergence in both directions.
    assert (diffs == []) == (first is None), (
        f"{topology}: comparator and first_divergence disagree — "
        f"all_divergences={[(d.seq, d.field) for d in diffs]}, first_divergence={first}"
    )
    assert diffs == [], (
        f"{topology}: fresh ci_mode run diverges from its committed record at "
        f"{[(d.seq, d.field) for d in diffs]} (first at seq {first})"
    )
