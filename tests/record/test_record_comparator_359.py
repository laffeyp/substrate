# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 359 — the all-frames, name-map record comparator.

`all_divergences(rec_a, rec_b, name_map)` is the sibling of `first_divergence`: it applies a
committed old->new name map to record A's names and returns EVERY post-mapping frame difference,
each naming the frame seq and the field, excluding exactly what `first_divergence` excludes
(run_id, instance ULIDs, `t`). This file is the card's observation contract, run for real:

  1. Two equivalent records -> empty list (a fresh session run vs its committed record).
  2. One flipped payload field in a copy of the committed record -> the comparator names that
     frame seq and the field.
  3. A renamed producer in a copy + the matching map -> no difference; remove the map entry and
     the rename is reported, naming the field.

Plus the card invariant: an empty map's verdict equals `first_divergence is None`, in both
directions. The committed record is read-only; every mutation is on an in-memory deep copy
(`load_envelopes` accepts an iterable of envelopes), so no committed record is ever altered.
"""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.record_views.divergence import all_divergences, first_divergence, load_name_map
from tests.support.ci_session import calculator_ci_session

_COMMITTED_RECORD = (
    Path(__file__).resolve().parent.parent.parent
    / "src"
    / "substrate"
    / "session"
    / "records"
    / "ci_mode.record"
)
_NAME_MAP_FILE = Path(__file__).resolve().parent.parent / "golden" / "name_map.json"


def _committed_envs() -> list[dict[str, Any]]:
    """The committed session record as a fresh list of envelope dicts (read-only on disk)."""
    return list(read_record(_COMMITTED_RECORD))


def _rename_value(value: Any, old: str, new: str) -> Any:
    """A test-local, value-exact recursive rename — deliberately independent of the comparator's
    own `_apply_name_map`, so the demo is an external check, not a tautology. Replaces every string
    VALUE equal to `old` with `new`; leaves dict keys alone."""
    if isinstance(value, str):
        return new if value == old else value
    if isinstance(value, dict):
        return {k: _rename_value(v, old, new) for k, v in value.items()}
    if isinstance(value, list):
        return [_rename_value(v, old, new) for v in value]
    return value


async def _fresh_session_root(tmp_path: Path) -> Path:
    """Run the bundled CI session to a fresh record root (new run_id / instance ULIDs / t)."""
    root = tmp_path / "sess-fresh"
    await Runtime(root).run(calculator_ci_session())
    return root


# ── 1. two equivalent records -> empty list ──────────────────────────────────────


async def test_equivalent_records_give_empty_list(tmp_path: Path) -> None:
    assert _COMMITTED_RECORD.exists(), f"committed CI record missing at {_COMMITTED_RECORD}"
    fresh = await _fresh_session_root(tmp_path)
    name_map = load_name_map(_NAME_MAP_FILE)  # the committed stage-1 map: {}
    assert name_map == {}
    diffs = all_divergences(fresh, _COMMITTED_RECORD, name_map)
    print(f"[demo 1] fresh run vs committed, empty map -> {len(diffs)} differences")
    assert diffs == []
    # the empty-map verdict matches first_divergence on the same (equivalent) pair
    assert (diffs == []) == (first_divergence(fresh, _COMMITTED_RECORD) is None)


# ── 2. one flipped payload field is reported, naming the frame and the field ──────


async def test_flipped_payload_field_is_named(tmp_path: Path) -> None:
    base = _committed_envs()
    mutated = copy.deepcopy(base)
    target = next(i for i, e in enumerate(mutated) if e["kind"] == "UserMessage")
    flipped_seq = int(mutated[target]["seq"])
    original_text = mutated[target]["payload"]["text"]
    mutated[target]["payload"]["text"] = original_text + " [flipped by test]"

    diffs = all_divergences(base, mutated, {})
    print(
        f"[demo 2] flipped UserMessage.text at seq {flipped_seq} -> "
        f"{[(d.seq, d.field) for d in diffs]}"
    )
    assert len(diffs) == 1
    (d,) = diffs
    assert d.seq == flipped_seq
    assert d.field == "text"
    assert d.value_a == original_text
    assert d.value_b == original_text + " [flipped by test]"
    assert d.kind_a == "UserMessage" and d.kind_b == "UserMessage"
    # the committed record on disk was not touched
    assert _committed_envs()[target]["payload"]["text"] == original_text
    # verdict matches first_divergence: a real difference, non-empty both ways
    assert (diffs == []) == (first_divergence(base, mutated) is None)
    assert first_divergence(base, mutated) is not None


# ── 3. a mapped rename reconciles; an unmapped rename is reported ─────────────────


async def test_mapped_rename_reconciles_unmapped_rename_reported() -> None:
    base = _committed_envs()
    renamed = _rename_value(copy.deepcopy(base), "driver_stepper", "stepper")
    assert renamed != base  # the rename did change the copy

    # with the matching map, applied to record A, the rename reads as no difference
    reconciled = all_divergences(base, renamed, {"driver_stepper": "stepper"})
    print(f"[demo 3a] renamed producer + matching map -> {len(reconciled)} differences")
    assert reconciled == []

    # remove the map entry and the rename surfaces, naming the field
    reported = all_divergences(base, renamed, {})
    factory_diffs = [(d.seq, d.value_a, d.value_b) for d in reported if d.field == "factory"]
    print(
        f"[demo 3b] renamed producer, empty map -> {len(reported)} differences; "
        f"fields: {sorted({d.field for d in reported})}; factory diffs: {factory_diffs}"
    )
    assert reported != []
    # the producer kind is a top-level scalar in substrate.TriggerFired.factory
    assert all(va == "driver_stepper" and vb == "stepper" for _, va, vb in factory_diffs)
    assert len(factory_diffs) == 3  # the three driver_stepper firings
    # and first_divergence agrees the two records differ without the map
    assert first_divergence(base, renamed) is not None


# ── the card invariant: empty-map verdict == (first_divergence is None) ───────────


async def test_empty_map_verdict_matches_first_divergence(tmp_path: Path) -> None:
    base = _committed_envs()

    # equivalent pair (fresh run vs committed): both say "same"
    fresh = await _fresh_session_root(tmp_path)
    assert (all_divergences(fresh, _COMMITTED_RECORD, {}) == []) is True
    assert first_divergence(fresh, _COMMITTED_RECORD) is None

    # flipped-field pair: both say "different"
    flipped = copy.deepcopy(base)
    i = next(k for k, e in enumerate(flipped) if e["kind"] == "ModelReply")
    flipped[i]["payload"]["text"] = flipped[i]["payload"]["text"] + "!"
    assert (all_divergences(base, flipped, {}) == []) == (first_divergence(base, flipped) is None)
    assert all_divergences(base, flipped, {}) != []

    # length-mismatch pair: a dropped frame is a prefix divergence for both
    shorter = copy.deepcopy(base)[:-1]
    drop_diffs = all_divergences(base, shorter, {})
    assert (drop_diffs == []) == (first_divergence(base, shorter) is None)
    assert drop_diffs and drop_diffs[-1].field == "<frame-only-in-a>"
