# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Assertions over a run record's events, and the pinning of a run's frames to a fixture."""

from __future__ import annotations

import json
import os
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any

from substrate.record.projections.divergence import FrameDiff, all_divergences, frame_sort_key
from substrate.record.record_reader import load_envelopes

_REGENERATE_ENVIRONMENT = "SUBSTRATE_REGENERATE_FIXTURES"
_WORKSPACE = "<WS>"

type RecordSource = Path | str | Iterable[dict[str, Any]]


def _matches(envelope: dict[str, Any], kind: str, partial: dict[str, object]) -> bool:
    if envelope.get("kind") != kind:
        return False
    payload = envelope.get("payload") or {}
    return all(
        isinstance(payload, dict) and payload.get(name) == value for name, value in partial.items()
    )


def _find(rec: RecordSource, kind: str, partial: dict[str, object]) -> dict[str, Any] | None:
    envelopes = load_envelopes(rec, resolve_blobs=True)
    return next((found for found in envelopes if _matches(found, kind, partial)), None)


def assert_event(rec: RecordSource, kind: str, **partial: object) -> dict[str, Any]:
    found = _find(rec, kind, partial)
    if found is None:
        raise AssertionError(f"no event kind={kind!r} with payload⊇{partial}")
    return found


def assert_no_event(rec: RecordSource, kind: str, **partial: object) -> None:
    found = _find(rec, kind, partial)
    if found is not None:
        raise AssertionError(f"unexpected event kind={kind!r} at seq={found.get('seq')}")


def assert_sequence(rec: RecordSource, kinds: Sequence[str]) -> list[dict[str, Any]]:
    envelopes = load_envelopes(rec, resolve_blobs=True)
    expected, got = list(kinds), [envelope.get("kind") for envelope in envelopes]
    if got != expected:
        raise AssertionError(f"sequence mismatch:\n  expected {expected}\n  got      {got}")
    return envelopes


def _scrub(value: object, workspace_paths: tuple[str, ...], drop_fields: tuple[str, ...]) -> object:
    if isinstance(value, dict):
        return _scrub_fields(value, workspace_paths, drop_fields)
    if isinstance(value, list):
        return [_scrub(item, workspace_paths, drop_fields) for item in value]
    if isinstance(value, str):
        return _without_paths(value, workspace_paths)
    return value


def _scrub_fields(
    fields: dict[str, Any], workspace_paths: tuple[str, ...], drop_fields: tuple[str, ...]
) -> dict[str, Any]:
    return {
        name: _scrub(value, workspace_paths, drop_fields)
        for name, value in fields.items()
        if name not in drop_fields
    }


def _without_paths(text: str, workspace_paths: tuple[str, ...]) -> str:
    for path in filter(None, workspace_paths):
        text = text.replace(path, _WORKSPACE)
    return text


def normalize(
    envs: list[dict[str, Any]],
    *,
    workspace_paths: tuple[str, ...] = (),
    drop_fields: tuple[str, ...] = ("wall_ms",),
) -> list[dict[str, Any]]:
    return [_scrub_fields(envelope, workspace_paths, drop_fields) for envelope in envs]


def pin_frames(
    fresh: list[dict[str, Any]], fixture: Path, *, order_invariant: bool = False
) -> list[FrameDiff]:
    frames = sorted(fresh, key=frame_sort_key) if order_invariant else fresh
    if os.environ.get(_REGENERATE_ENVIRONMENT) == "1":
        _write_fixture(fixture, frames)
        return []
    committed = _read_fixture(fixture)
    if order_invariant:
        committed = sorted(committed, key=frame_sort_key)
    return all_divergences(frames, committed)


def _write_fixture(fixture: Path, frames: list[dict[str, Any]]) -> None:
    fixture.parent.mkdir(parents=True, exist_ok=True)
    fixture.write_text(json.dumps(frames, indent=1, sort_keys=True), encoding="utf-8")


def _read_fixture(fixture: Path) -> list[dict[str, Any]]:
    if not fixture.exists():
        raise AssertionError(
            f"committed fixture missing at {fixture}; regenerate with "
            f"{_REGENERATE_ENVIRONMENT}=1 uv run python -m pytest <the pinning test>"
        )
    committed: list[dict[str, Any]] = json.loads(fixture.read_text(encoding="utf-8"))
    return committed
