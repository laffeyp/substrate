# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests `all_divergences`, every frame difference between two records after a name map."""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.record.projections.divergence import all_divergences, first_divergence, load_name_map
from tests.record.record_topologies import TOPOLOGIES, committed_record

_COMMITTED_RECORD = committed_record("round_robin")


def _committed_envs() -> list[dict[str, Any]]:
    return list(read_record(_COMMITTED_RECORD))


def _renamed(value: object, old: str, new: str) -> object:
    if isinstance(value, dict):
        return {k: _renamed(v, old, new) for k, v in value.items()}
    if isinstance(value, list):
        return [_renamed(v, old, new) for v in value]
    return new if value == old else value


def _with_a_changed_line(envs: list[dict[str, Any]], addition: str) -> list[dict[str, Any]]:
    changed = copy.deepcopy(envs)
    line = next(e for e in changed if e["kind"] == "Line")
    line["payload"]["text"] += addition
    return changed


async def _fresh_round_robin_root(tmp_path: Path) -> Path:
    root = tmp_path / "round-robin-fresh"
    await Runtime(root).run(TOPOLOGIES["round_robin"]())
    return root


async def test_a_fresh_run_does_not_differ_from_the_committed_record(
    tmp_path: Path, repository_root: Path
) -> None:
    fresh = await _fresh_round_robin_root(tmp_path)
    name_map = load_name_map(repository_root / "tests" / "golden" / "name_map.json")

    assert name_map == {}
    assert all_divergences(fresh, _COMMITTED_RECORD, name_map) == []
    assert first_divergence(fresh, _COMMITTED_RECORD) is None


def test_a_changed_payload_field_is_named() -> None:
    base = _committed_envs()
    line = next(e for e in base if e["kind"] == "Line")
    text = line["payload"]["text"]
    changed = _with_a_changed_line(base, " [changed by the test]")

    (difference,) = all_divergences(base, changed, {})

    assert difference.seq == line["seq"]
    assert difference.field == "text"
    assert difference.value_a == text
    assert difference.value_b == text + " [changed by the test]"
    assert difference.kind_a == "Line" and difference.kind_b == "Line"
    assert first_divergence(base, changed) is not None


def test_a_rename_in_the_name_map_is_no_difference() -> None:
    base = _committed_envs()
    renamed = [_renamed(env, "speaker-1", "talker-1") for env in base]
    assert renamed != base

    assert all_divergences(base, renamed, {"speaker-1": "talker-1"}) == []


def test_a_rename_outside_the_name_map_is_reported() -> None:
    base = _committed_envs()
    renamed = [_renamed(env, "speaker-1", "talker-1") for env in base]

    reported = all_divergences(base, renamed, {})

    factories = [(d.value_a, d.value_b) for d in reported if d.field == "factory"]
    assert factories == [("speaker-1", "talker-1")] * 3
    assert first_divergence(base, renamed) is not None


def test_a_frame_only_one_record_holds_is_reported() -> None:
    base = _committed_envs()
    shorter = base[:-1]

    differences = all_divergences(base, shorter, {})

    assert differences[-1].field == "<frame-only-in-a>"
    assert first_divergence(base, shorter) is not None
