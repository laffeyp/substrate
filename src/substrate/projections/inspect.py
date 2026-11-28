# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Inspection, provenance, divergence — the read-side query surface (technical §14).

All functions are deterministic queries over a recorded run record (a root path or an
iterable of envelope dicts — the same surface the test helpers accept). They return
typed structures that cite sequence numbers; they never emit to the bus and never
mutate the record (F-OBS-6). The vocabulary discipline holds in the output: typed
fields, sequence numbers, the nine-piece vocabulary — no prose.

Provenance closure (F-OBS-2 / F-OBS-3 / conformance check 11): every Producer in a
recorded run traces to exactly one of substrate.TriggerFired, a resume event, or
substrate.RunStarted; the chain is acyclic by construction (trace_ancestry follows
producer.parent, which is a strict-ancestor relation minted at spawn time). The link
from a running Producer back to its exact firing uses the TriggerFired.instance field
(P-TRIGGERFIRED-INSTANCE) — without it explain_producer would have to re-derive the
firing from the resolved-input hash.

Divergence (D-8 / conformance check 13): first_divergence builds the comparison
sequence (kind, decision_identity, payload_sha256) in seq order and returns the first
index where two records differ. Supplementary metadata (t, host, config echoes) never
enters the comparison — only kind and the canonical payload hash.

The all-frames comparator (all_divergences / FrameDiff) is first_divergence's sibling: it
applies a committed old->new name map to record A's names and returns EVERY post-mapping frame
difference, each naming the frame seq and the field, excluding exactly what first_divergence
excludes (run_id, the instance ULIDs, measured_us, the producer ref reduced to its kind, error
reprs sentinelled, and t). The name map is committed data — a flat JSON object
{"<old name>": "<new name>"}, empty for a straight equivalence check — read by load_name_map;
the stage-1 map lives at tests/golden/name_map.json.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from msgspec import Struct

from ..constants import INITIAL_TRIGGER_ID, PRODUCER_STARTED, RUN_STARTED, TRIGGER_FIRED
from ..encoding import content_hash
from ..errors import ProducerNotFound, SequenceOutOfRange
from ..protocols import View
from ..record.record import load_envelopes
from ..types import Event

# Producer-creating causes (F-OBS-2): a Producer traces to one of these.
_TRIGGER_FIRED = TRIGGER_FIRED
_RUN_STARTED = RUN_STARTED
_INITIAL = INITIAL_TRIGGER_ID


class Explanation(Struct, frozen=True):
    """The typed cause of one Producer's existence (technical §14: explain_producer).

    `cause` is one of "TriggerFired" | "RunStarted" (an initial Producer's firing
    attributes to the run open). `at_seq` is the seq of the firing frame. `input_sha256`
    is the resolved-input content hash recorded at the firing — the citable identity of
    what the Producer ran with.
    """

    kind: str
    instance: str
    parent: str | None
    cause: str
    trigger_id: str | None
    firing_key: str | None
    input_sha256: str | None
    at_seq: int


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


def _parse_producer_id(producer: str) -> str:
    """Accept either a bare instance id or the design `kind[instance]` form; return the
    instance id (the unique-within-run identity that lifecycle/TriggerFired frames key on)."""
    if producer.endswith("]") and "[" in producer:
        return producer[producer.index("[") + 1 : -1]
    return producer


def _firing_index(envelopes: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Map a spawned Producer instance -> its TriggerFired payload. The TriggerFired
    .instance field (P-TRIGGERFIRED-INSTANCE) is the spawn link used for provenance."""
    index: dict[str, dict[str, Any]] = {}
    for env in envelopes:
        if env.get("kind") == _TRIGGER_FIRED:
            payload = env.get("payload") or {}
            inst = payload.get("instance")
            if isinstance(inst, str):
                index[inst] = {"payload": payload, "seq": env.get("seq")}
    return index


def _started_index(envelopes: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Map a Producer instance -> its ProducerStarted producer ref {kind,instance,parent}."""
    index: dict[str, dict[str, Any]] = {}
    for env in envelopes:
        if env.get("kind") == PRODUCER_STARTED:
            ref = (env.get("payload") or {}).get("producer")
            if isinstance(ref, dict) and isinstance(ref.get("instance"), str):
                index[ref["instance"]] = ref
    return index


def _explain_one(
    instance: str,
    firings: dict[str, dict[str, Any]],
    starts: dict[str, dict[str, Any]],
) -> Explanation:
    fired = firings.get(instance)
    if fired is None:
        raise ProducerNotFound(
            f"no substrate.TriggerFired with instance={instance!r} in the record "
            f"(provenance closure broken, or the id is wrong)"
        )
    payload = fired["payload"]
    ref = starts.get(instance, {})
    # An initial Producer fires under trigger_id "__initial__" and attributes to the run
    # open (RunStarted); every other firing attributes to its TriggerFired.
    trigger_id = payload.get("trigger_id")
    cause = "RunStarted" if trigger_id == _INITIAL else "TriggerFired"
    return Explanation(
        kind=str(payload.get("factory") or ref.get("kind") or "<unknown>"),
        instance=instance,
        parent=ref.get("parent"),
        cause=cause,
        trigger_id=trigger_id,
        firing_key=payload.get("firing_key"),
        input_sha256=payload.get("input_sha256"),
        at_seq=int(fired["seq"]),
    )


def explain_producer(record: Any, producer: str) -> Explanation:
    """The typed cause of `producer`'s existence: the TriggerFired that scheduled it
    (or the run open, for an initial Producer), with its resolved-input hash. O(record)
    once. Raises ProducerNotFound if the instance has no firing on the record."""
    envelopes = load_envelopes(record)
    instance = _parse_producer_id(producer)
    return _explain_one(instance, _firing_index(envelopes), _started_index(envelopes))


def trace_ancestry(record: Any, producer: str) -> tuple[Explanation, ...]:
    """The spawn chain from `producer` up to the root, root-LAST: index 0 is `producer`
    itself, each subsequent entry its parent, ending at the initial Producer (cause
    RunStarted). Acyclic by construction; a missing link raises ProducerNotFound. The
    chain is the provenance-closure witness (conformance check 11)."""
    envelopes = load_envelopes(record)
    firings = _firing_index(envelopes)
    starts = _started_index(envelopes)
    chain: list[Explanation] = []
    seen: set[str] = set()
    current: str | None = _parse_producer_id(producer)
    while current is not None:
        if current in seen:  # defensive: the spawn relation is acyclic, but never loop
            raise ProducerNotFound(f"cycle detected in ancestry at instance={current!r}")
        seen.add(current)
        exp = _explain_one(current, firings, starts)
        chain.append(exp)
        current = exp.parent
    return tuple(chain)


def view_at(record: Any, seq: int, view: View) -> Any:
    """Reconstruct a View's state as observed at sequence `seq` (Level-1 replay truncated
    at seq): fold every matching event with seq <= `seq` into the provided View instance
    and return its value() (technical §14, conformance check 12 — view-at fidelity).

    Takes a View INSTANCE, not a name: a record stores event payloads, not View code, so
    the caller supplies the View whose update()/subscription define the fold. (Spec §16
    signature is `view_at(record, seq, view: str)` assuming the topology's View code is
    available by name; the instance form is the honest dependency — flagged as a spec
    flow-back in BLACKBOARD.) The View should be fresh; folding is not idempotent.

    Blob Claim Checks are redeemed before folding (Sprint 095), so view_at at a seq equals the
    live View value at that seq. An already-loaded envelope iterable is folded as given."""
    envelopes = load_envelopes(record, resolve_blobs=True)
    max_seq = max((int(e["seq"]) for e in envelopes if "seq" in e), default=-1)
    if seq < 0 or seq > max_seq:
        raise SequenceOutOfRange(
            f"seq {seq} is outside the record [0, {max_seq}] (view_at fidelity, §14)"
        )
    sub = view.subscription
    for env in envelopes:
        if int(env.get("seq", -1)) > seq:
            break  # envelopes are yielded in dense seq order; nothing further qualifies
        event = Event.from_envelope(env)
        if sub.matches(event):
            view.update(event)
    return view.value()


def decisions_between(record: Any, a: int, b: int) -> tuple[Any, ...]:
    """Every runtime decision (substrate.* frame) with a <= seq <= b, in seq order, as
    reconstructed Event objects (technical §14). The kernel's decision record over a
    sequence window — Level-2 reads, no re-execution."""
    if a > b:
        raise SequenceOutOfRange(f"decisions_between: a={a} > b={b}")
    envelopes = load_envelopes(record)
    out: list[Any] = []
    for env in envelopes:
        s = int(env.get("seq", -1))
        if a <= s <= b and str(env.get("kind", "")).startswith("substrate."):
            out.append(Event.from_envelope(env))
    return tuple(out)


def first_divergence(rec_a: Any, rec_b: Any) -> Divergence | None:
    """The first index where two records' D-8 comparison sequences differ, or None if
    they are equivalent (technical §14, conformance check 13). The comparison sequence is
    (kind, canonical payload hash) per frame in seq order; supplementary metadata (t,
    host, config) is excluded by construction (it is never hashed here)."""
    env_a = load_envelopes(rec_a)
    env_b = load_envelopes(rec_b)
    seq_a = [(str(e.get("kind")), _payload_hash(e)) for e in env_a]
    seq_b = [(str(e.get("kind")), _payload_hash(e)) for e in env_b]
    # (seq_a / seq_b are the D-8 comparison sequences: (kind, decision-identity hash).)
    n = min(len(seq_a), len(seq_b))
    for i in range(n):
        if seq_a[i] != seq_b[i]:
            return Divergence(
                index=i,
                seq=int(env_a[i].get("seq", i)),
                kind_a=seq_a[i][0],
                kind_b=seq_b[i][0],
                hash_a=seq_a[i][1],
                hash_b=seq_b[i][1],
            )
    if len(seq_a) == len(seq_b):
        return None
    # One record is a strict prefix of the other — the first extra frame is the divergence.
    if len(seq_a) > len(seq_b):
        extra = env_a[n]
        return Divergence(
            index=n,
            seq=int(extra.get("seq", n)),
            kind_a=seq_a[n][0],
            kind_b=None,
            hash_a=seq_a[n][1],
            hash_b=None,
        )
    extra = env_b[n]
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
    env_a = load_envelopes(rec_a)
    env_b = load_envelopes(rec_b)
    diffs: list[FrameDiff] = []
    n = min(len(env_a), len(env_b))
    for i in range(n):
        ea, eb = env_a[i], env_b[i]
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
    for i in range(n, len(env_a)):  # record A has frames B does not
        ea = env_a[i]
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
    for i in range(n, len(env_b)):  # record B has frames A does not
        eb = env_b[i]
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


def _error_sentinel(value: Any) -> str:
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
            out[key] = _error_sentinel(value)  # class-preserving; repr tail is supplementary
        else:
            out[key] = value
    return out


def _normalized_payload(env: dict[str, Any]) -> Any:
    """The D-8 comparison payload for a frame: a substrate.* lifecycle payload with the run-varying
    identity normalized away (`_d8_normalize_lifecycle`), an application payload verbatim (its
    content IS the decision being compared). The exclusion set is exactly first_divergence's —
    run_id/instance/measured_us dropped, producer reduced to {kind}, error reprs sentinelled — so a
    field-level comparison built on this excludes what first_divergence excludes."""
    payload = env.get("payload")
    if str(env.get("kind", "")).startswith("substrate."):
        return _d8_normalize_lifecycle(payload)
    return payload


def frame_sort_key(env: dict[str, Any]) -> str:
    """A per-frame sort key stable across runs: the frame kind plus its D-8-normalized payload.
    An order-invariant characterization pin sorts a legitimately-reordered frame multiset by this
    key, so the same multiset sorts into the same order every run. Sorting on the raw payload is
    unstable, because a substrate.* lifecycle payload carries the per-run instance ULID, which
    sorts before `kind` and randomizes the order of same-kind frames — the startup Producer
    cohort's ProducerStarted frames, say. Normalizing the payload first (dropping the ULID,
    reducing a producer ref to its kind) keys the sort on decision identity, the basis the
    comparison itself uses."""
    return json.dumps(
        [env.get("kind"), _normalized_payload(env)],
        sort_keys=True,
        ensure_ascii=False,
        default=str,
    )


def _payload_hash(env: dict[str, Any]) -> str:
    """The canonical decision-identity hash for D-8 comparison. For a substrate.* frame the
    kernel-minted run identity is normalized away; an APPLICATION frame's payload is hashed
    verbatim (its content IS the decision being compared)."""
    return content_hash(_normalized_payload(env))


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
