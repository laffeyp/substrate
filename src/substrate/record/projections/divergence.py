# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Compares two run records and reports the first frame, or every field, where they differ."""

from __future__ import annotations

import json
import re
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from msgspec import Struct

from ...encoding import content_hash
from ...event.kinds import is_reserved
from ..record_reader import load_envelopes


class Divergence(Struct, frozen=True):
    index: int
    seq: int
    kind_a: str | None
    kind_b: str | None
    hash_a: str | None
    hash_b: str | None


class FrameDiff(Struct, frozen=True):
    index: int
    seq: int
    kind_a: str | None
    kind_b: str | None
    field: str
    value_a: Any
    value_b: Any


def first_divergence(
    rec_a: Path | str | Iterable[dict[str, Any]], rec_b: Path | str | Iterable[dict[str, Any]]
) -> Divergence | None:
    envelope_a = load_envelopes(rec_a)
    envelope_b = load_envelopes(rec_b)
    seq_a = [(str(e.get("kind")), _payload_hash(e)) for e in envelope_a]
    seq_b = [(str(e.get("kind")), _payload_hash(e)) for e in envelope_b]
    n = min(len(seq_a), len(seq_b))
    for i in range(n):
        if seq_a[i] != seq_b[i]:
            return Divergence(
                index=i,
                seq=int(envelope_a[i].get("seq", i)),
                kind_a=seq_a[i][0],
                kind_b=seq_b[i][0],
                hash_a=seq_a[i][1],
                hash_b=seq_b[i][1],
            )
    if len(seq_a) == len(seq_b):
        return None
    if len(seq_a) > len(seq_b):
        extra = envelope_a[n]
        return Divergence(
            index=n,
            seq=int(extra.get("seq", n)),
            kind_a=seq_a[n][0],
            kind_b=None,
            hash_a=seq_a[n][1],
            hash_b=None,
        )
    extra = envelope_b[n]
    return Divergence(
        index=n,
        seq=int(extra.get("seq", n)),
        kind_a=None,
        kind_b=seq_b[n][0],
        hash_a=None,
        hash_b=seq_b[n][1],
    )


def all_divergences(
    rec_a: Path | str | Iterable[dict[str, Any]],
    rec_b: Path | str | Iterable[dict[str, Any]],
    name_map: dict[str, str] | None = None,
) -> list[FrameDiff]:
    name_map = name_map or {}
    envelope_a = load_envelopes(rec_a)
    envelope_b = load_envelopes(rec_b)
    diffs: list[FrameDiff] = []
    n = min(len(envelope_a), len(envelope_b))
    for i in range(n):
        ea, eb = envelope_a[i], envelope_b[i]
        seq = int(ea.get("seq", i))
        kind_a = name_map.get(str(ea.get("kind")), str(ea.get("kind")))
        kind_b = str(eb.get("kind"))
        if kind_a != kind_b:
            diffs.append(
                FrameDiff(
                    index=i,
                    seq=seq,
                    kind_a=kind_a,
                    kind_b=kind_b,
                    field="kind",
                    value_a=kind_a,
                    value_b=kind_b,
                )
            )
        pa = _apply_name_map(str(ea.get("kind")), _normalized_payload(ea), name_map)
        pb = _normalized_payload(eb)
        diffs.extend(_payload_field_diffs(i, seq, kind_a, kind_b, pa, pb))
    for i in range(n, len(envelope_a)):
        ea = envelope_a[i]
        kind_a = name_map.get(str(ea.get("kind")), str(ea.get("kind")))
        diffs.append(
            FrameDiff(
                index=i,
                seq=int(ea.get("seq", i)),
                kind_a=kind_a,
                kind_b=None,
                field="<frame-only-in-a>",
                value_a=kind_a,
                value_b=None,
            )
        )
    for i in range(n, len(envelope_b)):
        eb = envelope_b[i]
        diffs.append(
            FrameDiff(
                index=i,
                seq=int(eb.get("seq", i)),
                kind_a=None,
                kind_b=str(eb.get("kind")),
                field="<frame-only-in-b>",
                value_a=None,
                value_b=str(eb.get("kind")),
            )
        )
    return diffs


_D8_DROP_KEYS = frozenset({"run_id", "instance", "measured_us"})
_D8_NORMALIZE_KEYS = frozenset({"error", "finalisation_payload_dropped"})

_EXC_CLASS_RE = re.compile(r"([A-Za-z_][A-Za-z0-9_.]*(?:Error|Exception|Warning|Interrupt))\b")


def error_sentinel(value: object) -> str:
    if not isinstance(value, str):
        return "<error>"
    m = _EXC_CLASS_RE.search(value)
    return f"<{m.group(1)}>" if m else "<error>"


def _d8_normalize_lifecycle(payload: object) -> object:
    if not isinstance(payload, dict):
        return payload
    out: dict[str, Any] = {}
    for key, value in payload.items():
        if key in _D8_DROP_KEYS:
            continue
        if key == "producer" and isinstance(value, dict):
            out[key] = {"kind": value.get("kind")}
        elif key in _D8_NORMALIZE_KEYS:
            out[key] = error_sentinel(value)
        else:
            out[key] = value
    return out


def _normalized_payload(envelope: dict[str, Any]) -> object:
    payload = envelope.get("payload")
    if is_reserved(str(envelope.get("kind", ""))):
        return _d8_normalize_lifecycle(payload)
    return payload


def frame_sort_key(envelope: dict[str, Any]) -> str:
    return json.dumps(
        [envelope.get("kind"), _normalized_payload(envelope)],
        sort_keys=True,
        ensure_ascii=False,
        default=str,
    )


def _payload_hash(envelope: dict[str, Any]) -> str:
    return content_hash(_normalized_payload(envelope))


_MISSING = object()


_NAME_MAP_SKIP_KEYS = frozenset({"resolved_input", "firing_key"})


def _apply_name_map(kind: str, payload: object, name_map: dict[str, str]) -> object:
    if not name_map or not is_reserved(kind):
        return payload
    return _map_names(payload, name_map)


def _map_names(value: object, name_map: dict[str, str], key: str | None = None) -> object:
    if key in _NAME_MAP_SKIP_KEYS:
        return value
    if isinstance(value, str):
        return name_map.get(value, value)
    if isinstance(value, dict):
        return {k: _map_names(v, name_map, k) for k, v in value.items()}
    if isinstance(value, list):
        return [_map_names(v, name_map, key) for v in value]
    return value


def _payload_field_diffs(
    index: int, seq: int, kind_a: str | None, kind_b: str | None, pa: object, pb: object
) -> list[FrameDiff]:
    if pa == pb:
        return []
    if isinstance(pa, dict) and isinstance(pb, dict):
        out: list[FrameDiff] = []
        for key in sorted(set(pa) | set(pb)):
            va = pa.get(key, _MISSING)
            vb = pb.get(key, _MISSING)
            if va != vb:
                out.append(
                    FrameDiff(
                        index=index,
                        seq=seq,
                        kind_a=kind_a,
                        kind_b=kind_b,
                        field=key,
                        value_a=None if va is _MISSING else va,
                        value_b=None if vb is _MISSING else vb,
                    )
                )
        return out
    return [
        FrameDiff(
            index=index,
            seq=seq,
            kind_a=kind_a,
            kind_b=kind_b,
            field="payload",
            value_a=pa,
            value_b=pb,
        )
    ]


def load_name_map(path: Path | str) -> dict[str, str]:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict) or not all(
        isinstance(k, str) and isinstance(v, str) for k, v in data.items()
    ):
        raise ValueError(f"name map at {path} must be a flat JSON object of string->string")
    return data
