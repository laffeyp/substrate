# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 375 — adversarial_pair converted to a frozen ``Topology`` declaration.

Stage 5, group 3 of the substrate refactor. ``adversarial_pair`` has a committed ``ci_mode``
record (unlike the R-1/R-2/R-3 reference topologies of card 373), which this sprint regenerates
from the converted declaration. The equivalence guard here is the one card 373 used: the
pre-conversion builder (frozen verbatim in ``tests/support/pre375_adversarial_pair``) and the
shipped declaration both run on the real ``Runtime``, and card 359's ``all_divergences`` with the
committed old->new derived-name map reports zero differences — the only differences the conversion
introduces are the derived names (``writer``->``write``, ``finder``->``find``, the two Trigger ids,
the Route id, the artifacts View name) and ``fingerprint.qualname``, all carried by the map.

``test_declaration_equals_committed_record`` additionally pins the declaration against the
regenerated committed ``ci_mode`` record under the same map, so the shipped record and the
declaration can never drift apart.

The map is committed under ``tests/golden/name_map_adversarial_pair_375.json``.
"""

from __future__ import annotations

import json
from pathlib import Path

from substrate.adapters import DeterministicResponder
from substrate.api import Runtime, all_divergences, read_record
from substrate.topologies.adversarial_pair import adversarial_pair_topology as new_topology
from substrate.topologies.bundled import record_path
from tests.support.pre375_adversarial_pair import adversarial_pair_topology as old_topology

_GOLDEN = Path(__file__).parent / "golden"


def _name_map() -> dict[str, str]:
    return json.loads((_GOLDEN / "name_map_adversarial_pair_375.json").read_text())


def _ci_cfg() -> dict[str, object]:
    # The committed ci_mode record's config: the bundled factory runs with no args (seed-1 writer,
    # seed-2 finder, max_attempts=3). Pin the responders explicitly so old and new runs match.
    return dict(
        writer_model=DeterministicResponder(seed=1),
        finder_model=DeterministicResponder(seed=2),
        max_attempts=3,
        deterministic=True,
    )


async def _run(root: Path, topology: object) -> None:
    await Runtime(root).run(topology)  # type: ignore[arg-type]


async def test_declaration_equals_builder(tmp_path: Path) -> None:
    """The bounded refinement loop (writer drafts, finder challenges, refine until the attempt cap)
    — the declaration's events equal the pre-conversion builder's under the committed name map."""
    old_root, new_root = tmp_path / "old", tmp_path / "new"
    await _run(old_root, old_topology(**_ci_cfg()))  # type: ignore[arg-type]
    await _run(new_root, new_topology(**_ci_cfg()))
    assert len(list(read_record(str(old_root)))) == len(list(read_record(str(new_root)))) == 39
    diffs = all_divergences(str(old_root), str(new_root), _name_map())
    assert diffs == [], f"adversarial_pair builder-vs-declaration: {diffs}"


async def test_declaration_equals_committed_record(tmp_path: Path) -> None:
    """The shipped ci_mode record (regenerated from the declaration) equals a fresh declaration run
    under the same map — the committed record and the declaration cannot drift apart. The bundled
    factory runs with no args, which is the config ``_ci_cfg`` pins."""
    new_root = tmp_path / "new"
    await _run(new_root, new_topology())
    committed = str(record_path("adversarial_pair"))
    diffs = all_divergences(committed, str(new_root), _name_map())
    assert diffs == [], f"adversarial_pair committed-vs-declaration: {diffs}"
