# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 376 — pair_coding converted to a frozen ``Topology`` declaration.

Stage 5, group 3 of the substrate refactor. ``pair_coding`` has a committed ``ci_mode`` record, so
the equivalence is checked two ways, both with card 359's ``all_divergences`` and the committed
old->new derived-name map (``tests/golden/name_map_pair_coding_376.json``):

1. The pre-conversion builder (frozen verbatim in ``tests/support/pre376_pair_coding.py``) and the
   shipped declaration both run fresh on the real ``Runtime``; the mapped comparison is ``[]`` — the
   only differences the conversion introduces are the derived Trigger/Route ids and
   ``fingerprint.qualname``, all carried by the map. This is the durable behavioural guard, the one
   card 373 used for the reference topologies.
2. The shipped declaration run vs the committed ``records/ci_mode.record`` under the same map is
   ``[]`` — the card's "converted run vs the old committed record" check. After the record is
   regenerated from the declaration the map reads as a no-op on the already-new names, so this stays
   ``[]`` (the golden master, test_golden_master_18_360, is the empty-map guard on the same pair).

The CI config is the bundled ``_pair_coding`` factory's, so a fresh run equals the committed record.
"""

from __future__ import annotations

import json
from pathlib import Path

from substrate.adapters import DeterministicResponder
from substrate.api import Runtime, all_divergences
from substrate.topologies.bundled import record_path

# the shipped declaration (post-conversion)
from substrate.topologies.pair_coding import pair_coding_topology as pc_new

# the pre-conversion builder form (frozen verbatim), the "old" side of the equivalence
from tests.support.pre376_pair_coding import pair_coding_topology as pc_old

_GOLDEN = Path(__file__).parent / "golden"


def _name_map() -> dict[str, str]:
    return json.loads((_GOLDEN / "name_map_pair_coding_376.json").read_text())


def _cfg() -> dict[str, object]:
    # the bundled `_pair_coding` CI config — the one the committed record was generated from.
    return dict(
        driver_model=DeterministicResponder(seed=1),
        navigator_model=DeterministicResponder(seed=2),
        chunks=["def solve(x):\n", "    y = x + 1\n", "    return y\n"],
    )


async def _run(root: Path, topology: object) -> None:
    await Runtime(root).run(topology)  # type: ignore[arg-type]


async def test_pair_coding_declaration_equals_builder(tmp_path: Path) -> None:
    """The declaration's events equal the frozen builder's under the committed name map — a fresh run
    of each on the real Runtime, mapped comparison ``[]``."""
    old_root, new_root = tmp_path / "old", tmp_path / "new"
    await _run(old_root, pc_old("write solve()", **_cfg()))  # type: ignore[arg-type]
    await _run(new_root, pc_new("write solve()", **_cfg()))  # type: ignore[arg-type]
    diffs = all_divergences(str(old_root), str(new_root), _name_map())
    assert diffs == [], f"pair_coding builder-vs-declaration: {diffs}"


async def test_pair_coding_declaration_equals_committed_record(tmp_path: Path) -> None:
    """The declaration run vs the committed ``ci_mode`` record under the name map is ``[]`` — the
    card's converted-run-vs-old-committed-record check."""
    committed = record_path("pair_coding_chunked")
    assert committed.exists(), f"committed pair_coding record missing at {committed}"
    new_root = tmp_path / "new"
    await _run(new_root, pc_new("write solve()", **_cfg()))  # type: ignore[arg-type]
    diffs = all_divergences(str(committed), str(new_root), _name_map())
    assert diffs == [], f"pair_coding committed-record-vs-declaration: {diffs}"
