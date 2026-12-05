# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""One frozen msgspec Struct per lifecycle kind — the typed form of the twelve
reserved kernel events (kernel v15 lifecycle table; design paper "Lifecycle events").

Stage 3 of the substrate typed-pieces refactor (SEQUENCE-2026-11-09, card 366). Today
each of the twelve `constants.LIFECYCLE_KINDS` is a bare string whose payload is a dict
literal built at the emit site (`kernel/bus.py`, `kernel/runtime.py`), and every
reader re-parses it with `isinstance(payload, dict)` probes. This module adds a typed
constructor and decode target for each kind BESIDE that dict path. It moves nothing: the
emit sites and the readers still run the dict path; stage 4 points the emitters here and
stage 10 points the readers here.

The contract this stage proves is byte-identity. Each Struct, encoded through
`encoding.canonical_bytes` (the RFC-8785 pipeline), produces the exact bytes the current
dict literal produces for the same values. `tests/test_lifecycle_structs_366.py` asserts
all twelve.

`omit_defaults=True` and `msgspec.UNSET` carry the optional fields. A field absent from
today's dict (TriggerFired's `input_blob` on the inline path, ProducerFailed's
`inner_run_id` off the composition path) defaults to `UNSET`, which msgspec omits from
the wire — a `None` default would instead be dropped by `omit_defaults` exactly when the
value IS `None`, which silently loses a legitimately-null field such as
`TriggerFired.resolved_input: null` (the design paper's note). Required fields carry no
default, so `omit_defaults` never touches them.

Field types are deliberately conservative at this stage: scalar ids, hashes, errors,
slots and enum reasons are typed; genuinely-arbitrary canonical JSON the kernel places on
the wire (a resolved input, a raw offending payload, the RunStarted manifest, a
finalisation payload) is typed `Any`. Stage 4/10 can tighten `Any` to a `CanonicalValue`
alias and `str` to `InstanceId`/`ProducerKind`/`ContentHash` once card 365's id types land
in `types.py`; narrowing a field's declared type does not change the encoded bytes
(`msgspec.to_builtins` reads the runtime value), so that tightening is byte-safe.

`producer` fields carry `ProducerRef` (its canonical home is `types.py`); the subject
ProducerRef the lifecycle payload carries (P-SUBJECT-ID) rides as a nested Struct, which
encodes `{kind, instance, parent}` with `parent` always present (ProducerRef is not
`omit_defaults`), matching today's hand-built `{"kind":..,"instance":..,"parent":..}`
dict.
"""

from __future__ import annotations

from typing import Any, ClassVar

from msgspec import UNSET, Struct, UnsetType

from .constants import (
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    PREDICATE_QUARANTINED,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    InvalidReason,
    RunFailureReason,
)
# ProducerRef defined below in this file (merged from types.py).
# Manifest classes live here too (merged from the former manifest.py); RunStarted carries
# TopologyManifest as a field, so putting it in this file keeps both halves in one import unit
# and avoids the event ↔ topology cycle that TYPE_CHECKING alone could not solve at msgspec's
# forward-ref resolution time.


class Fingerprint(Struct, frozen=True):
    """Identity of a Producer kind's factory, as far as the record pins it."""

    qualname: str
    author_version: str | None


class ProducerKindManifest(Struct, frozen=True, omit_defaults=True):
    """A registered Producer kind. `schemas` maps each emittable event name to its JSON Schema
    (descriptions stripped, so the bytes do not move across Python versions). `export_map` is
    present only on an embedded-substrate kind (`{inner_kind: outer_schema}`)."""

    kind: str
    schema_version: int
    schemas: dict[str, Any]
    deterministic: bool
    fingerprint: Fingerprint
    export_map: dict[str, str] | None = None


class TriggerManifest(Struct, frozen=True):
    """A Trigger: `subscription` is the sorted event kinds it listens to, `firing_policy` the
    policy class name, `starts` the Producer kind it starts."""

    id: str
    subscription: list[str]
    firing_policy: str
    starts: str


class RouteManifest(Struct, frozen=True):
    """A Route's id and the slot it stages into."""

    id: str
    slot: str


class TopologyManifest(Struct, frozen=True):
    """The `topology` descriptor of `substrate.RunStarted`.

    `producer_kinds`, `triggers`, `routes` and `views` are the registered declarations;
    `policies` is the TerminationPolicy name; `exports` is the union of every embedded kind's
    export map; `initial_producers` is the initial Producer kinds (`Topology.initial`)."""

    producer_kinds: list[ProducerKindManifest]
    triggers: list[TriggerManifest]
    routes: list[RouteManifest]
    views: list[str]
    policies: list[str]
    exports: dict[str, str]
    initial_producers: list[str] | UnsetType = UNSET

    def initial_kinds(self) -> list[str]:
        """The initial Producer kinds; empty when the manifest never stated them. A `Record` fills
        an absent field from the record's `__initial__` firings before handing the manifest out."""
        return [] if isinstance(self.initial_producers, UnsetType) else self.initial_producers


class RunStarted(Struct, frozen=True, omit_defaults=True):
    """substrate.RunStarted — frame 0 (seq 0) of every record (`runtime._manifest`).

    `name` is present only on a named run (`{**({"name": named} if named is not None …)}`);
    absent otherwise, so it defaults to `UNSET`. `topology` is the `TopologyManifest` Struct
    (`manifest.py`); `baseline` and `config` are the manifest sub-dicts, always present
    (`baseline` may be `null`)."""

    wire_kind: ClassVar[str] = RUN_STARTED

    run_id: str
    topology: TopologyManifest
    baseline: Any
    config: Any
    name: str | UnsetType = UNSET


class TriggerFired(Struct, frozen=True, omit_defaults=True):
    """substrate.TriggerFired — a Trigger's predicate was satisfied (`sequencer._eval_triggers`,
    `runtime._bootstrap`). Exactly one of `resolved_input` (inline, ≤ blob threshold; may be
    `null`) or `input_blob` (the `{"$blob":..,"bytes":n}` BlobRef dict when oversized) is
    present; the other stays `UNSET`. `input_sha256` is always present."""

    wire_kind: ClassVar[str] = TRIGGER_FIRED

    trigger_id: str
    firing_key: Any
    factory: str
    instance: str
    input_sha256: str
    resolved_input: Any | UnsetType = UNSET
    input_blob: Any | UnsetType = UNSET


class InputBuildFailed(Struct, frozen=True, omit_defaults=True):
    """substrate.InputBuildFailed — a Trigger input_builder or a Route transform raised
    (`sequencer._eval_triggers`, `sequencer._stage_routes`, `runtime._bootstrap`). `trigger_id`
    XOR `route_id`: the absent discriminator stays `UNSET`. `firing_key` is always on the dict
    (value `None` on the route/initial paths)."""

    wire_kind: ClassVar[str] = INPUT_BUILD_FAILED

    firing_key: Any
    error: str
    trigger_id: str | UnsetType = UNSET
    route_id: str | UnsetType = UNSET


class ProducerStarted(Struct, frozen=True, omit_defaults=True):
    """substrate.ProducerStarted — a Producer task began (`runtime._producer_task`). Payload is
    the subject ProducerRef (P-SUBJECT-ID); the envelope producer is null for runtime events."""

    wire_kind: ClassVar[str] = PRODUCER_STARTED

    producer: ProducerRef


class ProducerEmittedInvalidEvent(Struct, frozen=True, omit_defaults=True):
    """substrate.ProducerEmittedInvalidEvent — schema validation failed at the bus boundary
    (`sequencer._resolve`). `reason` is the typed failure class; `raw_payload` is the offending
    emission, canonical-safe; `producer` is the emitter's ref; `at_path` is present only for a
    non-canonical/schema path."""

    wire_kind: ClassVar[str] = PRODUCER_EMITTED_INVALID

    reason: InvalidReason
    raw_payload: Any
    producer: ProducerRef
    at_path: str | UnsetType = UNSET


class ProducerCompleted(Struct, frozen=True, omit_defaults=True):
    """substrate.ProducerCompleted — a Producer's stream exhausted normally
    (`runtime._producer_task`). Payload is the subject ProducerRef."""

    wire_kind: ClassVar[str] = PRODUCER_COMPLETED

    producer: ProducerRef


class ProducerFailed(Struct, frozen=True, omit_defaults=True):
    """substrate.ProducerFailed — a Producer errored (`runtime._producer_task`). `inner_run_id`
    is present only when the failed Producer is an EmbeddedSubstrate (§20); `budget_exceeded`
    (a `{axis, limit, reason, …}` dict) is present only on a wall-clock / event-count budget
    breach. Both stay `UNSET` on the ordinary failure path."""

    wire_kind: ClassVar[str] = PRODUCER_FAILED

    producer: ProducerRef
    error: str
    inner_run_id: str | UnsetType = UNSET
    budget_exceeded: Any | UnsetType = UNSET


class ProducerCancelled(Struct, frozen=True, omit_defaults=True):
    """substrate.ProducerCancelled — the runtime cancelled a Producer
    (`runtime._producer_task`, `runtime._flush_scheduled`). `cause` ('external' | 'policy') and
    `caller` are each added only when the cancel site set them; a cascade cancel on run teardown
    leaves both absent, so both default to `UNSET` (v0.3 vocabulary, additive)."""

    wire_kind: ClassVar[str] = PRODUCER_CANCELLED

    producer: ProducerRef
    cause: str | UnsetType = UNSET
    caller: str | UnsetType = UNSET


class InjectionApplied(Struct, frozen=True, omit_defaults=True):
    """substrate.InjectionApplied — a Route contributed a staged message to a Producer input
    (`sequencer._stage_routes`). All three fields are always present."""

    wire_kind: ClassVar[str] = INJECTION_APPLIED

    route_id: str
    target_input_slot: str
    message_sha256: str


class PredicateQuarantined(Struct, frozen=True, omit_defaults=True):
    """substrate.PredicateQuarantined — the runtime stopped consulting a predicate
    (`sequencer._quarantine`). `predicate_id`, `trigger_id`, `reason`, `measured_us` and `k`
    are always present; `error` only on the 'exception' path. `measured_us` is the float the
    cycle measured (0.0 on the exception path)."""

    wire_kind: ClassVar[str] = PREDICATE_QUARANTINED

    predicate_id: str
    trigger_id: str
    reason: str
    measured_us: float
    k: int
    error: str | UnsetType = UNSET


class TerminationMatched(Struct, frozen=True, omit_defaults=True):
    """substrate.TerminationMatched — a TerminationPolicy fired (`runtime._consult_termination`,
    `runtime._cancel_others`). `resume_condition` is present only on the pause-await-input
    decision."""

    wire_kind: ClassVar[str] = TERMINATION_MATCHED

    policy: str
    decision: str
    resume_condition: Any | UnsetType = UNSET


class RunFinalised(Struct, frozen=True, omit_defaults=True):
    """substrate.RunFinalised — the terminal frame (`runtime._consult_termination`,
    `sequencer._view_failure`, `runtime._try_record_kernel_error`, `runtime._fail_stuck_quiescent`).
    A normal finalise with no final output encodes `{}` (every field `UNSET`). The failure paths
    carry `reason` plus their companion fields; the normal path may carry `finalisation_payload`
    or `finalisation_payload_dropped`."""

    wire_kind: ClassVar[str] = RUN_FINALISED

    reason: RunFailureReason | UnsetType = UNSET
    view: str | UnsetType = UNSET
    seq: int | UnsetType = UNSET
    error: str | UnsetType = UNSET
    policy: str | UnsetType = UNSET
    finalisation_payload: Any | UnsetType = UNSET
    finalisation_payload_dropped: str | UnsetType = UNSET


# wire kind -> the Struct that reserves it. One entry per constants.LIFECYCLE_KINDS; the
# test pins this map to exactly the twelve kinds. The reverse (Struct -> wire kind) is the
# `wire_kind` ClassVar on each Struct (ignored by msgspec, so it never reaches the wire).
LIFECYCLE_STRUCT_BY_KIND: dict[str, type[Struct]] = {
    RUN_STARTED: RunStarted,
    TRIGGER_FIRED: TriggerFired,
    INPUT_BUILD_FAILED: InputBuildFailed,
    PRODUCER_STARTED: ProducerStarted,
    PRODUCER_EMITTED_INVALID: ProducerEmittedInvalidEvent,
    PRODUCER_COMPLETED: ProducerCompleted,
    PRODUCER_FAILED: ProducerFailed,
    PRODUCER_CANCELLED: ProducerCancelled,
    INJECTION_APPLIED: InjectionApplied,
    PREDICATE_QUARANTINED: PredicateQuarantined,
    TERMINATION_MATCHED: TerminationMatched,
    RUN_FINALISED: RunFinalised,
}
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The on-disk envelope and its sub-structures — the canonical home for the
core data types (WORKING_AGREEMENT canonical home registry).

Frozen msgspec Structs. The envelope field set is technical spec §3.4; the public
signatures mirror technical spec §16. Frozen is load-bearing: it is how the runtime
enforces input immutability "by construction" (F-PROD-3) — mutating a frozen Struct
raises AttributeError (verified against msgspec 0.21.1).
"""

# (duplicate __future__/typing/msgspec imports pruned after the merge; the top of file already has them)


class ProducerRef(Struct, frozen=True):
    """A Producer's on-the-wire identity (envelope `producer` field, technical §3.4).

    Distinct from the in-memory ProducerId {kind, instance_id, parent_id, metadata}
    (kernel Decision #2): the wire form carries only what a reader needs to identify
    and link the Producer. `parent` is the spawning Producer's instance, or None for
    topology-declared initial Producers.
    """

    kind: str
    instance: str
    parent: str | None = None


class BlobRef(Struct, frozen=True):
    """Reference to a content-addressed payload in the blob store (technical §3.7).

    Serialized in an envelope payload as {"$blob": "sha256:<hex>", "bytes": n}; this
    Struct is the typed in-memory form. `sha256` is the canonical-bytes hash; `bytes`
    is the stored length.
    """

    sha256: str
    bytes: int


class Event(Struct, frozen=True):
    """One bus event, persisted as one frame (technical §3.4).

    `seq` is the bus sequence number (identity + total order, assigned at append).
    `kind` is the event kind ("substrate." prefix reserved). `schema` is "<kind>@<ver>".
    `producer` is the emitting Producer's ref, or None for runtime-emitted events.
    `t` is a supplementary wall-clock timestamp (never used for ordering; excluded
    from the D-8 equivalence relation). `payload` is the inline payload or a blob
    reference. The `crc` field is added by the record layer at frame time (§3.3),
    not carried on the in-memory Event.
    """

    seq: int
    kind: str
    schema: str
    producer: ProducerRef | None
    t: float
    payload: Any

    @classmethod
    def from_envelope(cls, env: dict[str, Any]) -> Event:
        """The Event a stored record envelope describes (the resume fold and inspect replay
        events read back from a record; lens audit F037: two copies of this)."""
        ref = env.get("producer")
        producer = (
            ProducerRef(
                kind=str(ref.get("kind", "")),
                instance=str(ref.get("instance", "")),
                parent=ref.get("parent"),
            )
            if isinstance(ref, dict)
            else None
        )
        return cls(
            seq=int(env["seq"]),
            kind=str(env["kind"]),
            schema=str(env.get("schema", "")),
            producer=producer,
            t=float(env.get("t", 0.0)),
            payload=env.get("payload"),
        )


class Subscription(Struct, frozen=True):
    """What a Predicate / View / Route is consulted on (technical §16, §6.5).

    The writer's subscription index consults a subscriber only when an event matches
    its `kinds` and/or `producers`. Both empty is a registration error (enforced at
    topology registration, not here); "subscribe to everything" must be spelled
    explicitly. Frozensets keep the subscription immutable and hashable.
    """

    kinds: frozenset[str] = frozenset()
    producers: frozenset[str] = frozenset()

    def is_empty(self) -> bool:
        """True if neither kinds nor producers is set (a registration error)."""
        return not self.kinds and not self.producers

    def matches(self, event: Event) -> bool:
        """The one subscription rule: the event's kind is subscribed, or its Producer's kind
        or instance is (lens audit F037: the sequencer, the resume fold and inspect each kept
        a copy)."""
        if event.kind in self.kinds:
            return True
        p = event.producer
        return p is not None and (p.kind in self.producers or p.instance in self.producers)


# ── The model-call seam's records (stage 6) ──────────────────────────────────────────────────
# Homed here, the bottom data layer, so the merged `Responder` Protocol in `protocols` can name
# them (protocols -> types is a downward import) and `api` can re-export that one Responder
# (api sits below models in the layers contract, so it could not reach a record living in
# models). Frozen, RFC-8785-encodable, no run state — like the envelope above. `models.models`
# re-exports all three, so `from substrate.models import ModelRequest` keeps working.


class ModelUsage(Struct, frozen=True):
    """Per-model-call resource usage, emitted as an application event at the Responder seam so token
    counts and latency land on the inner record — the measurement the seam used to throw away.
    Tokens + wall time + the model id. No money is tracked anywhere: these are local / subscription
    models, so there is no per-call dollar amount and never will be. A
    DeterministicResponder reports wall_ms=0 and word-count token estimates so a CI record stays
    byte-stable; a real OllamaResponder reports Ollama's own prompt_eval_count / eval_count and an
    inference-only wall time. `estimated` is True when the counts are a word-count stand-in rather
    than provider truth, so a reader tells them apart from the DATA, not by parsing the model string.
    All fields RFC-8785-encodable, so the event rides the bus like any other application kind
    (Producer-declared, not a reserved substrate.* kind — the ToolCall precedent)."""

    model: str
    prompt_tokens: int
    completion_tokens: int
    wall_ms: int  # INFERENCE latency (prompt-eval + generation); excludes model load — see _usage
    estimated: bool = False  # True = word-count stand-in, not provider truth

    def total_tokens(self) -> int:
        """prompt + completion. A method, not a field, so it never lands on the wire (the durable
        facts are the two counts; the sum is derived)."""
        return self.prompt_tokens + self.completion_tokens


class ModelRequest(Struct, frozen=True):
    """One model call's input, as a value (stage 6, card 395 — Branch by Abstraction over the model
    seam). `system` is a FIELD each adapter's `respond` reads: a responder with a system channel
    passes `request.system` to the provider natively, one without folds it into the prompt with
    `joined_prompt`. `images` is a tuple of base64 payloads a vision-capable driver reads; empty for
    text-only calls. Frozen and RFC-8785-encodable like the rest of the seam's records; it holds no
    run state."""

    prompt: str
    system: str = ""
    images: tuple[str, ...] = ()


class ModelResponse(Struct, frozen=True):
    """One model call's output, as a value: the answer text plus its `ModelUsage` (stage 6, card
    395 — the merge). Every `respond` returns usage, so a caller never branches between a metered
    and an unmetered path. Frozen; `usage` is the same `ModelUsage` the old metered path emits."""

    text: str
    usage: ModelUsage
    thinking: str = ""
