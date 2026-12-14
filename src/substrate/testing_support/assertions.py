# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Record-assertion test helpers (F-API-4 / technical §15).

`assert_event` / `assert_no_event` / `assert_sequence` operate uniformly over a
recorded run record (a root path) or any iterable of envelope dicts — so a
confirmed-good run record is directly usable as a regression fixture, and the same
assertions work on a live attached record.

`frame` encodes one envelope as a record frame, for a test that writes a record by hand.

`normalize` and `pin_frames` pin a run's whole frame stream against a committed JSON
fixture: `normalize` scrubs per-run noise from the frames, `pin_frames` compares them with
the fixture frame for frame.
"""

from __future__ import annotations

import json
import os
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from ..record.framing import frame as frame
from ..record.record_reader import load_envelopes
from ..record.projections.divergence import all_divergences, frame_sort_key

_REGENERATE_ENVIRONMENT = "SUBSTRATE_REGENERATE_FIXTURES"


def _matches(envelope: dict[str, Any], kind: str, partial: dict[str, Any]) -> bool:
    if envelope.get("kind") != kind:
        return False
    payload = envelope.get("payload") or {}
    return all(isinstance(payload, dict) and payload.get(k) == v for k, v in partial.items())


def assert_event(rec: Any, kind: str, **partial: Any) -> dict[str, Any]:
    for env in load_envelopes(rec, resolve_blobs=True):
        if _matches(env, kind, partial):
            return env
    raise AssertionError(f"no event kind={kind!r} with payload⊇{partial}")


def assert_no_event(rec: Any, kind: str, **partial: Any) -> None:
    for env in load_envelopes(rec, resolve_blobs=True):
        if _matches(env, kind, partial):
            raise AssertionError(f"unexpected event kind={kind!r} at seq={env.get('seq')}")


def assert_sequence(rec: Any, kinds: Sequence[str]) -> list[dict[str, Any]]:
    envs = load_envelopes(rec, resolve_blobs=True)
    got = [e.get("kind") for e in envs]
    if got != list(kinds):
        raise AssertionError(f"sequence mismatch:\n  expected {list(kinds)}\n  got      {got}")
    return envs


def _scrub(value: Any, workspace_paths: tuple[str, ...], drop_fields: tuple[str, ...]) -> Any:
    if isinstance(value, dict):
        return {
            k: _scrub(v, workspace_paths, drop_fields)
            for k, v in value.items()
            if k not in drop_fields
        }
    if isinstance(value, list):
        return [_scrub(v, workspace_paths, drop_fields) for v in value]
    if isinstance(value, str):
        for path in workspace_paths:
            if path:
                value = value.replace(path, "<WS>")
        return value
    return value


def normalize(
    envs: list[dict[str, Any]],
    *,
    workspace_paths: tuple[str, ...] = (),
    drop_fields: tuple[str, ...] = ("wall_ms",),
) -> list[dict[str, Any]]:
    return [_scrub(e, workspace_paths, drop_fields) for e in envs]


def pin_frames(
    fresh: list[dict[str, Any]], fixture: Path, *, order_invariant: bool = False
) -> list[Any]:
    envs = sorted(fresh, key=frame_sort_key) if order_invariant else fresh
    if os.environ.get(_REGENERATE_ENVIRONMENT) == "1":
        fixture.parent.mkdir(parents=True, exist_ok=True)
        fixture.write_text(json.dumps(envs, indent=1, sort_keys=True), encoding="utf-8")
        return []
    if not fixture.exists():
        raise AssertionError(
            f"committed fixture missing at {fixture}; regenerate with "
            f"{_REGENERATE_ENVIRONMENT}=1 uv run python -m pytest <the pinning test>"
        )
    committed = json.loads(fixture.read_text(encoding="utf-8"))
    if order_invariant:
        committed = sorted(committed, key=frame_sort_key)
    return all_divergences(envs, committed, {})
