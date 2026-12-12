# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The D-8 comparators: `first_divergence` and `all_divergences`, and the normalization that decides
what two records of the same topology are compared on. Deterministic, read-only, and the results cite
sequence numbers."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from msgspec import Struct

from ..kernel.encoding import content_hash
from ..kernel.log.record_reader import load_envelopes


class Divergence(Struct, frozen=True):
    """The first point two records of the same topology diverge (technical §14 / D-8).

    `index` is the position in the seq-ordered comparison sequence; `seq` is the bus
    seq of the diverging frame in record A (or the shorter record's end). `kind_a` /
    `kind_b` and `hash_a` / `hash_b` are the (kind, canonical payload hash) pair that
    differs. When one record is a strict prefix of the other, the longer record's extra
    frame is the divergence and the shorter side's fields are None.
    """

    index: int
    seq: int
    kind_a: str | None
    kind_b: str | None
    hash_a: str | None
    hash_b: str | None


class FrameDiff(Struct, frozen=True):
    """One field-level difference the all-frames comparator (`all_divergences`) found at a frame
    position. `index` is the position in the seq-ordered comparison; `seq` is the bus seq of the
    frame in record A (the shorter record's end for a length mismatch). `field` names what differs:
    "kind" when the frame kinds differ, a payload key when a payload field differs, "payload" for a
    non-dict payload, or "<frame-only-in-a>" / "<frame-only-in-b>" for a frame one record has and
    the other does not. `kind_a` is record A's frame kind AFTER the name map is applied; `kind_b` is
    record B's. `value_a` / `value_b` are the two differing values (record A's already name-mapped
    and identity-normalized); a value absent on one side is None.
    """

    index: int
    seq: int
    kind_a: str | None
    kind_b: str | None
    field: str
    value_a: Any
    value_b: Any


def first_divergence(rec_a: Any, rec_b: Any) -> Divergence | None:
    """The first index where two records' D-8 comparison sequences differ, or None if
    they are equivalent (technical §14, conformance check 13). The comparison sequence is
    (kind, canonical payload hash) per frame in seq order; supplementary metadata (t,
    host, config) is excluded by construction (it is never hashed here)."""
    envelope_a = load_envelopes(rec_a)
    envelope_b = load_envelopes(rec_b)
    seq_a = [(str(e.get("kind")), _payload_hash(e)) for e in envelope_a]
    seq_b = [(str(e.get("kind")), _payload_hash(e)) for e in envelope_b]
    # (seq_a / seq_b are the D-8 comparison sequences: (kind, decision-identity hash).)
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
    # One record is a strict prefix of the other — the first extra frame is the divergence.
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
    rec_a: Any, rec_b: Any, name_map: dict[str, str] | None = None
) -> list[FrameDiff]:
    """Every post-mapping frame difference between two records of the same topology, in seq order —
    the all-frames, name-map sibling of `first_divergence`. `name_map` is a committed old->new name
    map (see `load_name_map`); it is applied to record A's topology names only — the frame kind and,
    on `substrate.*` lifecycle frames, the name-valued fields (producer kinds in TriggerFired.factory
    and ProducerStarted.producer.kind, trigger/route ids, slot names, qualnames, and the RunStarted
    topology descriptor). An application frame's payload and the application-content subtrees inside a
    lifecycle frame (`resolved_input`, `firing_key`) are never rewritten, so a content value that
    happens to equal a renamed name is not masked. A pure rename reads as no difference; an empty or
    omitted map is a straight equivalence check.

    The comparison excludes exactly what `first_divergence` excludes: run_id, the instance ULIDs,
    measured_us, the producer ref reduced to its kind, error reprs sentinelled, and `t` (an envelope
    field, never compared). Each difference names the frame (`seq`) and the `field`. With an empty
    map the verdict matches `first_divergence`: the returned list is empty exactly when
    `first_divergence(rec_a, rec_b) is None` (same per-frame identity, same length).
    """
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
        pa = _apply_name_map(ea.get("kind"), _normalized_payload(ea), name_map)
        pb = _normalized_payload(eb)
        diffs.extend(_payload_field_diffs(i, seq, kind_a, kind_b, pa, pb))
    for i in range(n, len(envelope_a)):  # record A has frames B does not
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
    for i in range(n, len(envelope_b)):  # record B has frames A does not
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


# ── helpers ──────────────────────────────────────────────────────────────────--
# The D-8 supplementary-metadata exclusion set (the equivalence relation's exact shape;
# documented in process/signals/0.2-rationale.md and technical_spec D-8). D-8 is "(event-kind
# sequence, DECISION-IDENTITY sequence, canonical payload hashes), supplementary metadata
# excluded" (product §D-8). On `substrate.*` lifecycle frames, the following are
# run-varying SUPPLEMENTARY noise, NOT decision identity, and are excluded from the
# comparison hash; without this, two runs of the SAME topology spuriously diverge:
#   - run_id, instance          fresh ULIDs / the run id (per-run identity)
#   - producer.{instance,parent} the subject ref's ULIDs (kind is kept — it IS identity)
#   - measured_us               wall-clock microseconds of a predicate call
#                               (PredicateQuarantined budget path) — a timing MEASUREMENT
#   - error                     a repr(exc) that can embed tmp paths / object addresses —
#                               normalized to a stable sentinel (the frame KIND already
#                               carries "a failure of this class happened here")
# The decision identity that IS kept: input_sha256, firing_key, reason, trigger_id/route_id,
# policy/decision, k (a config constant), view/seq (real positions). Application payloads
# are NEVER touched (their content IS the decision being compared).
_D8_DROP_KEYS = frozenset({"run_id", "instance", "measured_us"})
# Free-form diagnostic strings that embed a repr(exc) — a cross-run-varying tail (tmp
# paths, object addresses). Both `error` (InputBuildFailed/ProducerFailed/RunFinalised{
# kernel_error}/PredicateQuarantined{exception}) AND `finalisation_payload_dropped`'s
# raising-callback branch ("finalisation callback raised: <repr>") carry one. Normalized
# to a CLASS-PRESERVING sentinel (`<ValueError>`) so the error CLASS still localizes a
# divergence while the variable repr tail does not spuriously diverge two runs.
_D8_NORMALIZE_KEYS = frozenset({"error", "finalisation_payload_dropped"})

# An exception class name as it leads a repr(exc): `ValueError(...)`, or after a prefix
# like `finalisation callback raised: ValueError(...)`.
_EXC_CLASS_RE = re.compile(r"([A-Za-z_][A-Za-z0-9_.]*(?:Error|Exception|Warning|Interrupt))\b")


def error_sentinel(value: Any) -> str:
    """A stable, class-preserving sentinel for a free-form error/diagnostic string: extract
    the first exception-class token and return `<ClassName>`; fall back to `<error>` when no
    class is recognisable. Class is decision-identity-ish (a different failure class IS a
    real divergence); the repr tail (paths/addresses) is supplementary."""
    if not isinstance(value, str):
        return "<error>"
    m = _EXC_CLASS_RE.search(value)
    return f"<{m.group(1)}>" if m else "<error>"


def _d8_normalize_lifecycle(payload: Any) -> Any:
    """Normalize a substrate.* lifecycle payload for D-8: drop the run-varying supplementary
    keys (run_id/instance/measured_us), reduce any `producer` ref to {kind}, and replace
    free-form error/diagnostic reprs (`error`, `finalisation_payload_dropped`) with a
    class-preserving sentinel. Lifecycle payloads are flat (no recursion needed); the
    decision-identity fields (input_sha256/firing_key/reason/k/...) are kept."""
    if not isinstance(payload, dict):
        return payload
    out: dict[str, Any] = {}
    for key, value in payload.items():
        if key in _D8_DROP_KEYS:
            continue
        if key == "producer" and isinstance(value, dict):
            out[key] = {"kind": value.get("kind")}
        elif key in _D8_NORMALIZE_KEYS:
            out[key] = error_sentinel(value)  # class-preserving; repr tail is supplementary
        else:
            out[key] = value
    return out


def _normalized_payload(envelope: dict[str, Any]) -> Any:
    """The D-8 comparison payload for a frame: a substrate.* lifecycle payload with the run-varying
    identity normalized away (`_d8_normalize_lifecycle`), an application payload verbatim (its
    content IS the decision being compared). The exclusion set is exactly first_divergence's —
    run_id/instance/measured_us dropped, producer reduced to {kind}, error reprs sentinelled — so a
    field-level comparison built on this excludes what first_divergence excludes."""
    payload = envelope.get("payload")
    if str(envelope.get("kind", "")).startswith("substrate."):
        return _d8_normalize_lifecycle(payload)
    return payload


def frame_sort_key(envelope: dict[str, Any]) -> str:
    """A per-frame sort key stable across runs: the frame kind plus its D-8-normalized payload.
    An order-invariant characterization pin sorts a legitimately-reordered frame multiset by this
    key, so the same multiset sorts into the same order every run. Sorting on the raw payload is
    unstable, because a substrate.* lifecycle payload carries the per-run instance ULID, which
    sorts before `kind` and randomizes the order of same-kind frames — the startup Producer
    cohort's ProducerStarted frames, say. Normalizing the payload first (dropping the ULID,
    reducing a producer ref to its kind) keys the sort on decision identity, the basis the
    comparison itself uses."""
    return json.dumps(
        [envelope.get("kind"), _normalized_payload(envelope)],
        sort_keys=True,
        ensure_ascii=False,
        default=str,
    )


def _payload_hash(envelope: dict[str, Any]) -> str:
    """The canonical decision-identity hash for D-8 comparison. For a substrate.* frame the
    kernel-minted run identity is normalized away; an APPLICATION frame's payload is hashed
    verbatim (its content IS the decision being compared)."""
    return content_hash(_normalized_payload(envelope))


_MISSING = object()  # distinguishes a key absent on one side from a key present with value None


# The application-content subtrees that live INSIDE a substrate.* lifecycle frame: a Producer's
# resolved input (TriggerFired.resolved_input) and the PerKey key (firing_key). Their content is
# the decision being compared, not a topology name, so the name map must not rewrite it — a value
# there that happens to equal a renamed name is application content, and a change to it is a real
# divergence, not a rename. Everything else a lifecycle frame carries is structural (names, ids,
# the RunStarted descriptor, hashes).
_NAME_MAP_SKIP_KEYS = frozenset({"resolved_input", "firing_key"})


def _apply_name_map(kind: Any, payload: Any, name_map: dict[str, str]) -> Any:
    """Apply an old->new name map to the topology names in ONE frame's payload. Names appear only on
    `substrate.*` lifecycle frames (producer kinds in `factory` / `producer.kind` / the RunStarted
    descriptor, trigger ids, route ids, slot names, qualnames). An APPLICATION frame's payload is
    content, never a name, so it is returned untouched — otherwise a payload value that happened to
    equal a renamed name would be masked. Within a lifecycle frame the application-content subtrees
    (`resolved_input`, `firing_key`) are skipped for the same reason. Dict keys are left as-is. An
    empty map is the identity."""
    if not name_map or not str(kind).startswith("substrate."):
        return payload
    return _map_names(payload, name_map)


def _map_names(value: Any, name_map: dict[str, str], key: str | None = None) -> Any:
    """Recursively rewrite name-valued strings in a lifecycle payload, skipping the
    application-content subtrees named in `_NAME_MAP_SKIP_KEYS`."""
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
    index: int, seq: int, kind_a: str | None, kind_b: str | None, pa: Any, pb: Any
) -> list[FrameDiff]:
    """The field-level differences between two already-normalized, already-mapped payloads. Two
    dicts are compared key by key (a key on one side only is a difference, None on the other);
    anything else is compared whole under the field name "payload"."""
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
    """Read a committed old->new name map: a flat JSON object of {"<old name>": "<new name>"}. An
    empty object is a straight equivalence check. Raises ValueError if the file is not a flat
    string->string object."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict) or not all(
        isinstance(k, str) and isinstance(v, str) for k, v in data.items()
    ):
        raise ValueError(f"name map at {path} must be a flat JSON object of string->string")
    return data


# spec-audit: 2026-09-01
