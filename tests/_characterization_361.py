# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 361 — frame-stream pinning for the session paths the 18 `ci_mode` records miss.

Each pinned path runs its topology on today's code, normalizes the two kinds of per-run
environment noise the `all_divergences` comparator (card 359) does not itself strip from
application payloads, and compares the result frame-for-frame against a committed fixture
under `tests/fixtures/characterization/`. A later refactor that changes the frame stream of
one of these paths makes the comparison non-empty and the test fails.

The two noise classes, and why they are noise rather than decision identity:

  - the absolute workspace path. A run's workspace lives under a fresh tmp dir, so
    `SessionStarted.workspace_path` and any tool output that prints the path (e.g.
    `ToolResult.output` = "wrote 2 bytes to <ws>/a.txt") carry a string that differs every
    run and every machine. Replaced by the stable token `<WS>` in both records before the
    compare. This is the application-payload analogue of the comparator's own run_id/instance
    normalization (projections/inspect.py `_d8_normalize_lifecycle`).
  - `usage.wall_ms`. The model step measures the wall-clock milliseconds it spent in the
    driver and records it on `ModelReply.usage`. It is a timing MEASUREMENT, not a decision —
    the same class as the comparator's `measured_us` drop — so it is removed before the
    compare. Every other `usage` field (prompt_tokens, completion_tokens, model, estimated)
    stays and is compared.

`all_divergences` takes a record root OR an iterable of envelope dicts (record.py
`load_envelopes`), so a fixture is a plain JSON array of the normalized envelopes and the
fresh run is a normalized envelope list; no second record directory is written.

Fixtures regenerate when `SUBSTRATE_REGEN_CHARACTERIZATION_361=1` is set in the environment
(run the pinning tests once with it set, then commit the written files). Without it, a missing
fixture fails loudly rather than silently regenerating.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from substrate.record import all_divergences
from substrate.record import frame_sort_key

FIXTURE_DIR = Path(__file__).resolve().parent / "fixtures" / "characterization"
_REGEN_ENV = "SUBSTRATE_REGEN_CHARACTERIZATION_361"


def _scrub(obj: Any, ws_paths: tuple[str, ...]) -> Any:
    """Recursively: drop every `wall_ms` key, and replace each known absolute workspace path
    substring with the stable token `<WS>`. Returns a new structure; the input is untouched."""
    if isinstance(obj, dict):
        return {k: _scrub(v, ws_paths) for k, v in obj.items() if k != "wall_ms"}
    if isinstance(obj, list):
        return [_scrub(v, ws_paths) for v in obj]
    if isinstance(obj, str):
        for p in ws_paths:
            if p:
                obj = obj.replace(p, "<WS>")
        return obj
    return obj


def normalize(envs: list[dict[str, Any]], ws_paths: tuple[str, ...] = ()) -> list[dict[str, Any]]:
    """The two per-run environment-noise classes removed from a frame list: the absolute
    workspace path(s) tokenized to `<WS>`, and every `wall_ms` measurement dropped. Order and
    every other field are preserved — the comparator keys on frame position, kind, and payload.
    """
    return [_scrub(e, ws_paths) for e in envs]


def _frame_key(env: dict[str, Any]) -> str:
    """A stable per-frame sort key: the kind plus the D-8-normalized payload, from the one
    comparator helper (`substrate.projections.inspect.frame_sort_key`). Used to pin a path's
    frames as a multiset when the frame ORDER is legitimately per-run (see `order_invariant`
    below). Sorting on the raw payload was unstable, because a lifecycle payload's per-run
    instance ULID sorts before `kind` and randomized the order of same-kind frames (the startup
    cohort's ProducerStarted frames)."""
    return frame_sort_key(env)


def pin_or_regen(
    fresh_envs: list[dict[str, Any]], fixture_name: str, *, order_invariant: bool = False
) -> list[Any]:
    """Compare already-normalized `fresh_envs` against the committed fixture `fixture_name`
    under `tests/fixtures/characterization/`, returning the comparator's frame-difference list
    (empty when the frame stream is unchanged). With `SUBSTRATE_REGEN_CHARACTERIZATION_361=1`
    set, write the fixture instead and return `[]`. A missing fixture without that flag fails
    the caller rather than regenerating.

    `order_invariant` sorts both sides by (kind, canonical payload) before the comparator runs,
    so the pin covers every frame's kind and payload as a MULTISET, not their order. It is for a
    path whose frame ORDER is legitimately per-run — an externally injected event lands at a
    non-deterministic bus position by design (`Runtime.inject_event` is fire-and-forget; the
    loop cycles it on its next iteration). The path's ordering relationships are pinned by that
    test's other assertions; this pin catches any added, dropped, or payload-changed frame."""
    fixture = FIXTURE_DIR / fixture_name
    envs = sorted(fresh_envs, key=_frame_key) if order_invariant else fresh_envs
    if os.environ.get(_REGEN_ENV) == "1":
        FIXTURE_DIR.mkdir(parents=True, exist_ok=True)
        fixture.write_text(json.dumps(envs, indent=1, sort_keys=True), encoding="utf-8")
        return []
    if not fixture.exists():
        raise AssertionError(
            f"committed characterization fixture missing at {fixture} — regenerate with "
            f"{_REGEN_ENV}=1 uv run python -m pytest <the pinning test>"
        )
    committed = json.loads(fixture.read_text(encoding="utf-8"))
    if order_invariant:
        committed = sorted(committed, key=_frame_key)
    return all_divergences(envs, committed, {})
