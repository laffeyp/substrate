# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Record-assertion test helpers (F-API-4 / technical §15).

`assert_event` / `assert_no_event` / `assert_sequence` operate uniformly over a
recorded run record (a root path) or any iterable of envelope dicts — so a
confirmed-good run record is directly usable as a regression fixture, and the same
assertions work on a live attached record.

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

from .kernel.log.record_reader import load_envelopes
from .record import all_divergences
from .record import frame_sort_key

_REGENERATE_ENVIRONMENT = "SUBSTRATE_REGENERATE_FIXTURES"


def _matches(envelope: dict[str, Any], kind: str, partial: dict[str, Any]) -> bool:
    if envelope.get("kind") != kind:
        return False
    payload = envelope.get("payload") or {}
    return all(isinstance(payload, dict) and payload.get(k) == v for k, v in partial.items())


def assert_event(rec: Any, kind: str, **partial: Any) -> dict[str, Any]:
    """Assert at least one event of `kind` with the given partial payload exists;
    return the first match. Raises AssertionError citing what was searched."""
    for env in load_envelopes(rec, resolve_blobs=True):
        if _matches(env, kind, partial):
            return env
    raise AssertionError(f"no event kind={kind!r} with payload⊇{partial}")


def assert_no_event(rec: Any, kind: str, **partial: Any) -> None:
    """Assert NO event of `kind` with the given partial payload exists; raises AssertionError
    citing the offending seq if one does."""
    for env in load_envelopes(rec, resolve_blobs=True):
        if _matches(env, kind, partial):
            raise AssertionError(f"unexpected event kind={kind!r} at seq={env.get('seq')}")


def assert_sequence(rec: Any, kinds: Sequence[str]) -> list[dict[str, Any]]:
    """Assert the record's event-kind sequence equals `kinds` exactly."""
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
    """Return `envs` with per-run environment noise removed, leaving the input untouched.

    Every dict key named in `drop_fields` is removed at any depth; the default drops the
    `wall_ms` timing measurement a model step records on `ModelReply.usage`. Every
    occurrence of a string in `workspace_paths` inside any string value is replaced by the
    token `<WS>`, so a run's absolute workspace path (a fresh tmp dir each run) compares
    equal across runs and machines. Frame order and every other field are preserved, since
    the comparator keys on frame position, kind and payload.
    """
    return [_scrub(e, workspace_paths, drop_fields) for e in envs]


def pin_frames(
    fresh: list[dict[str, Any]], fixture: Path, *, order_invariant: bool = False
) -> list[Any]:
    """Compare the normalized frames `fresh` with the JSON array of frames at `fixture`.

    Returns the frame-difference list from `all_divergences`: empty when the frame stream
    matches the fixture. When the environment variable `SUBSTRATE_REGENERATE_FIXTURES` is
    `1`, the function writes `fresh` to `fixture` (creating parent directories) and returns
    `[]`. A missing fixture without that variable raises AssertionError naming the path.

    With `order_invariant=True` both sides are sorted by frame kind and canonical payload
    before the comparison, so the pin covers every frame's kind and payload as a multiset
    and not their order. It fits a run whose frame order legitimately varies per run, such
    as one where an externally injected event lands at a non-deterministic bus position;
    the pin still catches any added, dropped or payload-changed frame.
    """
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
