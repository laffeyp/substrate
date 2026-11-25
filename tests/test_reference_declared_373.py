# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 373 — the three reference topologies converted to frozen ``Topology`` declarations.

Stage 5, group 1 of the substrate refactor. R-1/R-2/R-3 have no committed ``ci_mode`` records, so
nothing regenerates; the guard here is the one card 365 used for R-1. For each topology, the
pre-conversion builder (frozen verbatim in ``tests/support/pre373_*``) and the shipped declaration
both run on the real ``Runtime``, and card 359's ``all_divergences`` with a committed old->new
derived-name map reports zero differences — the only differences the conversion introduces are the
derived names and ``fingerprint.qualname``, all carried by the map.

The three maps are committed under ``tests/golden/name_map_*_373.json``.
"""

from __future__ import annotations

import json
import os
from collections.abc import Mapping
from pathlib import Path

from substrate.api import Runtime, all_divergences, read_record
from substrate.reference._models import DeterministicResponder, Responder

# the shipped declarations (post-conversion)
from substrate.reference.r1_ensemble import ensemble_topology as r1_new
from substrate.reference.r2_pipeline import operator_override, pipeline_topology as r2_new
from substrate.reference.r3_codesynth import codesynth_composed_topology as r3_new

# the pre-conversion builder forms (frozen verbatim), the "old" side of the equivalence
from tests.support.pre373_r1_ensemble import ensemble_topology as r1_old
from tests.support.pre373_r2_pipeline import pipeline_topology as r2_old
from tests.support.pre373_r3_codesynth import codesynth_composed_topology as r3_old

_GOLDEN = Path(__file__).parent / "golden"


def _name_map(stem: str) -> dict[str, str]:
    return json.loads((_GOLDEN / f"name_map_{stem}_373.json").read_text())


async def _run(root: Path, topology: object) -> object:
    return await Runtime(root).run(topology)  # type: ignore[arg-type]


# ── R-1 ─────────────────────────────────────────────────────────────────────--
def _r1_members() -> Mapping[str, Responder]:
    return {
        f"m{i}": DeterministicResponder(seed=i, menu=["Paris", "Lyon", "Nice"]) for i in range(5)
    }


async def test_r1_declaration_equals_builder_quorum(tmp_path: Path) -> None:
    """The quorum path (five members, a single adjudication) — the declaration's events equal the
    builder's under the committed R-1 name map."""
    old_root, new_root = tmp_path / "old", tmp_path / "new"
    cfg = dict(quorum=3, deterministic=True)
    await _run(
        old_root,
        r1_old("Capital of France?", members=_r1_members(), adjudicator=_r1_judge(), **cfg),
    )
    await _run(
        new_root,
        r1_new("Capital of France?", members=_r1_members(), adjudicator=_r1_judge(), **cfg),
    )
    assert len(list(read_record(str(old_root)))) == len(list(read_record(str(new_root)))) == 27
    diffs = all_divergences(str(old_root), str(new_root), _name_map("r1_ensemble"))
    assert diffs == [], f"R-1 quorum: {diffs}"


async def test_r1_declaration_equals_builder_cancellation(tmp_path: Path) -> None:
    """The cancel-all-others path (three fast members meet quorum, two lingerers are cancelled) —
    the declaration lands the same ProducerCancelled frames the builder does."""
    members: dict[str, Responder] = {
        f"m{i}": DeterministicResponder(seed=i, menu=["Paris"]) for i in range(3)
    }
    members["slowA"] = DeterministicResponder(seed=101, menu=["Paris"])
    members["slowB"] = DeterministicResponder(seed=102, menu=["Paris"])
    cfg = dict(
        members=members,
        adjudicator=DeterministicResponder(seed=1, menu=["m0", "m1", "m2"]),
        quorum=3,
        deterministic=True,
        slow_members=frozenset({"slowA", "slowB"}),
        linger_seconds=5.0,
    )
    old_root, new_root = tmp_path / "old", tmp_path / "new"
    await _run(old_root, r1_old("Capital of France?", **cfg))
    await _run(new_root, r1_new("Capital of France?", **cfg))
    diffs = all_divergences(str(old_root), str(new_root), _name_map("r1_ensemble"))
    assert diffs == [], f"R-1 cancellation: {diffs}"


def _r1_judge() -> Responder:
    return DeterministicResponder(seed=99, menu=["m0", "m1", "m2"])


# ── R-2 ─────────────────────────────────────────────────────────────────────--
def _r2_cfg() -> dict[str, object]:
    return dict(
        transform_model=DeterministicResponder(seed=0),
        fault_row=1,  # recoverable: fails attempt 1, retry succeeds
        hard_fault_row=2,  # unrecoverable: exhausts the retry budget -> escalation
        malformed_row=3,  # the to-transform input mapping raises -> InputBuildFailed
        deterministic=True,
    )


async def _r2_run(topo: object, root: Path) -> None:
    paused = await Runtime(root, persistent=True).run(topo)  # type: ignore[arg-type]
    assert paused.status == "paused"  # type: ignore[attr-defined]
    resumed = await Runtime(root, persistent=True).resume(  # type: ignore[arg-type]
        topo, resume_event=operator_override(row=2)
    )
    assert resumed.status == "finalised"  # type: ignore[attr-defined]


async def test_r2_declaration_equals_builder(tmp_path: Path) -> None:
    """The full error cascade across the pause/resume boundary: invalid emission, retry via a Route,
    RetryExhausted escalation, InputBuildFailed, pause and resume. The declaration subscribes to the
    reserved ``substrate.ProducerEmittedInvalidEvent`` lifecycle kind, and its events equal the
    builder's under the committed R-2 name map."""
    rows = ["alpha", "beta", "gamma", "delta"]
    old_root, new_root = tmp_path / "old", tmp_path / "new"
    await _r2_run(r2_old(rows, **_r2_cfg()), old_root)
    await _r2_run(r2_new(rows, **_r2_cfg()), new_root)
    diffs = all_divergences(str(old_root), str(new_root), _name_map("r2_pipeline"))
    assert diffs == [], f"R-2: {diffs}"


# ── R-3 ─────────────────────────────────────────────────────────────────────--
_R3_CHUNKS = ["def add(a, b):\n", "    return a + b\n", "def mul(a, b):\n    return a * b\n"]


async def test_r3_declaration_equals_builder(tmp_path: Path) -> None:
    """The composed code-synth topology: an embedded inner substrate exporting only ArtifactReady.
    Both the OUTER and the INNER records equal the builder's under the committed R-3 name map. The
    inner root string is identical for both runs so the outer initial input (hence its
    ``input_sha256``) matches; the inner directory is renamed between runs to compare the two inner
    records."""
    inner = str(tmp_path / "inner")
    await _run(tmp_path / "outer_old", r3_old(_R3_CHUNKS, inner, deterministic=True))
    os.rename(inner, str(tmp_path / "inner_old"))
    await _run(tmp_path / "outer_new", r3_new(_R3_CHUNKS, inner, deterministic=True))
    os.rename(inner, str(tmp_path / "inner_new"))
    name_map = _name_map("r3_codesynth")
    outer = all_divergences(str(tmp_path / "outer_old"), str(tmp_path / "outer_new"), name_map)
    innerd = all_divergences(str(tmp_path / "inner_old"), str(tmp_path / "inner_new"), name_map)
    assert outer == [], f"R-3 outer: {outer}"
    assert innerd == [], f"R-3 inner: {innerd}"
