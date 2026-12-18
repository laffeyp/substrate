# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks a run record at replay levels 1, 2 and 3a, and refuses level 3b."""

from __future__ import annotations

import json
from collections.abc import Iterable
from pathlib import Path
from typing import Any, Literal

from msgspec import Struct

from ..encoding import content_hash, sha256_hex
from ..event import BlobRef
from ..event.kinds import RUN_FINALISED, RUN_STARTED, TRIGGER_FIRED
from ..exceptions import CRCMismatchError
from .blobstore import BlobStore
from .exceptions import RecordIncompleteError, ReplayError as ReplayError
from .read_model import Record

ReplayLevel = Literal["1", "2", "3a", "3b"]


class HashMismatch(Struct, frozen=True):
    seq: int
    trigger_id: str | None
    recorded: str
    recomputed: str


class ReplayResult(Struct, frozen=True):
    level: str
    frame_count: int
    counts: dict[str, int]
    complete: bool
    decisions_verified: int = 0
    mismatches: tuple[HashMismatch, ...] = ()
    preconditions_ok: bool | None = None
    refusal_reason: str | None = None


def _load(
    record: Record | Path | str | Iterable[dict[str, Any]],
) -> tuple[list[dict[str, Any]], Path | None]:
    rec = Record.of(record)
    return list(rec.events_raw()), rec.root


def _level1(envelopes: list[dict[str, Any]]) -> tuple[dict[str, int], bool]:
    counts: dict[str, int] = {}
    complete = False
    for env in envelopes:
        kind = str(env.get("kind", ""))
        counts[kind] = counts.get(kind, 0) + 1
        if kind == RUN_STARTED:
            complete = False
        elif kind == RUN_FINALISED:
            complete = True
    return counts, complete


_UNRESOLVABLE = "<unresolvable>"


def _resolved_input_hash(payload: dict[str, Any], root: Path | None) -> str | None:
    if "input_blob" in payload:
        blob = payload["input_blob"]
        if root is None:
            return _UNRESOLVABLE
        try:
            data = BlobStore(root).get(
                BlobRef(sha256=str(blob.get("$blob", "")), bytes=int(blob.get("bytes", 0)))
            )
        except (ValueError, OSError, CRCMismatchError):
            return _UNRESOLVABLE
        return sha256_hex(data)
    if "resolved_input" in payload:
        return content_hash(payload["resolved_input"])
    return None


def _level2(
    envelopes: list[dict[str, Any]], root: Path | None
) -> tuple[int, tuple[HashMismatch, ...]]:
    verified = 0
    mismatches: list[HashMismatch] = []
    for env in envelopes:
        if env.get("kind") != TRIGGER_FIRED:
            continue
        payload = env.get("payload") or {}
        recorded = payload.get("input_sha256")
        if not isinstance(recorded, str):
            continue
        recomputed = _resolved_input_hash(payload, root)
        if recomputed == _UNRESOLVABLE:
            continue
        verified += 1
        if recomputed is None or recomputed != recorded:
            mismatches.append(
                HashMismatch(
                    seq=int(env.get("seq", -1)),
                    trigger_id=payload.get("trigger_id"),
                    recorded=recorded,
                    recomputed=recomputed if recomputed is not None else "<no-input-field>",
                )
            )
    return verified, tuple(mismatches)


def _replay_ceiling(envelopes: list[dict[str, Any]], root: Path | None) -> str | None:
    for env in reversed(envelopes):
        if env.get("kind") == RUN_STARTED:
            config = (env.get("payload") or {}).get("config") or {}
            ceiling = config.get("replay_ceiling")
            if isinstance(ceiling, str):
                return ceiling
    if root is not None:
        manifest_path = root / "manifest.json"
        if manifest_path.exists():
            try:
                manifest = json.loads(manifest_path.read_text())
                ceiling = manifest.get("replay_ceiling")
                if isinstance(ceiling, str):
                    return ceiling
            except (OSError, ValueError):
                pass
    return None


def _producer_kinds_deterministic(envelopes: list[dict[str, Any]]) -> tuple[bool, list[str]]:
    for env in reversed(envelopes):
        if env.get("kind") == RUN_STARTED:
            topo = (env.get("payload") or {}).get("topology") or {}
            kinds = topo.get("producer_kinds") or []
            non_det = [str(pk.get("kind")) for pk in kinds if not pk.get("deterministic", False)]
            return (len(non_det) == 0 and len(kinds) > 0), non_det
    return False, []


def replay(
    record: Record | Path | str | Iterable[dict[str, Any]], level: ReplayLevel = "1"
) -> ReplayResult:
    envelopes, root = _load(record)
    counts, complete = _level1(envelopes)
    frame_count = len(envelopes)

    if level == "1":
        return ReplayResult(level="1", frame_count=frame_count, counts=counts, complete=complete)

    if level == "2":
        verified, mismatches = _level2(envelopes, root)
        return ReplayResult(
            level="2",
            frame_count=frame_count,
            counts=counts,
            complete=complete,
            decisions_verified=verified,
            mismatches=mismatches,
        )

    if level == "3a":
        verified, mismatches = _level2(envelopes, root)
        ceiling = _replay_ceiling(envelopes, root)
        all_det, non_det = _producer_kinds_deterministic(envelopes)
        ok = True
        reason: str | None = None
        if ceiling != "3a":
            ok = False
            reason = f"replay_ceiling is {ceiling!r}, not '3a' (a wall-clock cooldown demoted it)"
        elif not all_det:
            ok = False
            reason = f"non-deterministic Producer kinds present: {non_det}"
        elif mismatches:
            ok = False
            reason = f"{len(mismatches)} Level-2 input-hash mismatch(es); 3a refuses"
        return ReplayResult(
            level="3a",
            frame_count=frame_count,
            counts=counts,
            complete=complete,
            decisions_verified=verified,
            mismatches=mismatches,
            preconditions_ok=ok,
            refusal_reason=reason,
        )

    if level == "3b":
        raise NotImplementedError(
            "replay Level 3(b) (byte-identical substitution re-execution) is deferred "
            "(spec-amended: product DRAFT 7 amendment A1.1) pending a t-replay/replay-mode-"
            "writer decision. Levels 1/2/3a are available."
        )

    raise ReplayError(f"unknown replay level {level!r}; expected one of 1, 2, 3a, 3b")


def assert_replayable(
    record: Record | Path | str | Iterable[dict[str, Any]], level: ReplayLevel
) -> ReplayResult:
    result = replay(record, level)
    if level == "1" and not result.complete:
        raise RecordIncompleteError(
            "record has no terminal substrate.RunFinalised (torn tail or incomplete run)"
        )
    if result.mismatches:
        raise ReplayError(
            f"Level-2 verification failed: {len(result.mismatches)} input-hash mismatch(es) "
            f"(first at seq {result.mismatches[0].seq})"
        )
    if level == "3a" and result.preconditions_ok is False:
        raise ReplayError(f"Level 3(a) refused: {result.refusal_reason}")
    return result
