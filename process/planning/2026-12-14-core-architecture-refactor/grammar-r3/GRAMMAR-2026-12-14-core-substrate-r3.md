# Core Substrate grammar — target r3

2026-12-14. An integrated K2 target grammar of the corrected core model, superseding the complete [r2 candidate](../superseded/edition-2/grammar-r2/GRAMMAR-2026-12-14-core-substrate-r2.md). **Target specification independently reviewed for correctness; not locked.** This document does not change a production vocabulary, wire schema, source file or implementation card. It is not a conversion of the old vocabulary into a new JSON shape, and it does not certify runtime compliance or authorize unreviewed implementation cards.

Substrate composes typed streaming computations through an ordered Bus. A **Topology is the complete composition**, including that Bus and the actual Producers, Views, Predicates, Triggers, Routes and TerminationPolicy and their relationships. Events carry the computation between these pieces. The Bus owns its history and its saved representation. **`Runtime.run(topology)` executes that object.** Every application input, including human or external input, enters as an actual Producer emission. These sentences constrain the grammar below, rather than being introductory aspirations.

## Sources, precedence and notation

Paths below are relative to this document. Section citations identify the relevant passages; the dated user decisions are distinguished by their quoted subject because several share a date.

| Ref | Source and role |
|---|---|
| U | [BLACKBOARD](../../../BLACKBOARD.md), 2026-12-14 user decisions: complete Topology including Bus; explicit class and builder construction; Runtime executes rather than constructs; remove Registration; recover operations into actual pieces; remove Fragment; core correctness alone; refactor established computation; saved history belongs to Bus; human input is a Producer. These override contradictory older documents. |
| K | [Kernel v17](../../../../docs/specs/kernel_spec/v17.md), “The load-bearing commitment,” “The bus,” “The primitives,” “Substrate composes with itself,” “Replay,” and “Decisions made.” Substantial source for the computation; its ninth-piece claim is superseded by U. |
| T | [Technical draft 6](../../../../docs/specs/technical_spec/draft6.md), §§3.4, 5.2, 6.1–6.3, 7–10, 16. Source for stored-event fields, cycle and failure details; its incomplete Topology/Fragment API is superseded by U. |
| R | [Integrated research r10](../research-and-design-rationale/RESEARCH-2026-12-14-core-type-system-r10.md), §§2–5. Corrected composition and operation ownership; its discussion of external admission is further constrained by the later Producer-input decision. |
| A | [Latest-spec/code assessment](../research-and-design-rationale/RESEARCH-2026-12-14-model-code-correspondence-r1.md), “Evidence and implications” and “The input correction and current plan.” Names the verified contradictions rather than silently treating all latest specs as consistent. |
| S2 | [Exact lifecycle/data schemas](LIFECYCLE-DATA-SCHEMAS-r3.json). The target shape contract, with conditional branches and relational constraints; all lifecycle Events use schema @2. |
| I | [Input-isolation amendment](../../../../docs/specs/AMENDMENT-2026-10-09-input-isolation.md). Ratified canonical-copy isolation replaces deeply immutable input representations. |
| F | [Prior target edition 1](../superseded/edition-1/FINAL-2026-12-14-core-substrate-refactor-r1.md), §5 state and execution contracts and §6 Runtime. Its explicit exclusive component lease, reuse/reset and single-use Runtime decisions remain usable; its ExternalInput API is superseded. |
| C | [Lifecycle structures](../../../../src/substrate/runtime/lifecycle_events.py), [kind constants](../../../../src/substrate/_support/kinds.py), [payload resolution](../../../../src/substrate/runtime/payload_resolution.py), [Bus](../../../../src/substrate/bus.py), [record writer](../../../../src/substrate/record/record_writer.py). Read as observed implementation evidence, not as an authority to preserve its representation. |
| G | [K2 grammar](../../../../../sdd-kit-k2-beta/reference/grammar.md), [Vocabulary Session](../../../../../sdd-kit-k2-beta/procedures/vocabulary-session.md), and [AGENTS](../../../../../sdd-kit-k2-beta/AGENTS.md). Eleven layers, statuses, correlation, relations and proposal taxonomy. |

**Entry status:** unless explicitly labelled otherwise, entries below are `required` candidate requirements derived from U/K/T. `observed` means inspected code does it, without endorsing it. `decided` labels a representational choice made in this candidate. `open` means a concrete choice is still needed; it is not a synonym for the existing computation being undefined. Sources apply to all rows in the paragraph/table they introduce unless a row narrows them.

**Input terminology:** input copy isolation means each invocation receives its own independently reconstructed canonical data. It does not prohibit a Producer mutating its own decoded input. The historical term “sealed” is not used as a target operation because it suggests immutability that this contract does not promise.

**Notation is not a wire format.** `Producer[I, O]`, `View[E, S]`, tuples and arrows describe type relationships and operations; they are not promised Python signatures or new runtime tags. The twelve established reserved wire kinds retain `substrate.PascalCase`. K2's uppercase tag convention must not cause extra emissions or rename the runtime vocabulary. The accompanying machine-readable candidate preserves these wire names under an explicit project convention. This candidate does not claim checker conformance or change a checker.

## Layer 0 — ontology and explicit composition

The eight named computational pieces are Producer, Event, Bus, View, Predicate, Trigger, Route and TerminationPolicy. Topology is their composition, not a ninth execution primitive. Not every piece is a mutable entity: Event is a fact/value, and a Predicate may be a stateless callable. K2's entity inventory must not force fabricated lifecycle events for passive values. Sources: U; K “The primitives”; R §2.

| Concept | Meaning and owned responsibility | Relationships / state |
|---|---|---|
| Topology | Complete, executable composition of actual pieces before Runtime starts. | Contains the Bus, Producers, Views, Predicates, Triggers, Routes, termination policy and initial invocations; declares event schemas and their relationships. Ordered collections preserve declared evaluation order. |
| Producer[I, O] | Computation receiving private canonical-copy input I and streaming values of declared output schema O to its Bus. | Declares input/output contract and invocation behavior. Each invocation has identity, private canonical-copy input and lifecycle. Human streams, sensors, files and remote services use this same concept. |
| Event[E] | Accepted typed fact carrying E plus fixed ordering/provenance metadata. Stored history preserves the accepted value. | Belongs to a Bus history and run; references its emitting Producer invocation for application facts. A pending emission is not yet a sequenced Event. |
| Bus | Sole coordination and append authority for its Topology: bounded admission, total order, append/reaction cycle, history and persistence. | References the actual reacting Views/Routes/Triggers/policy; owns admission and control queues, sequence and saved-history relationship. Indexes accelerate access to those same pieces. |
| View[E, S] | Deterministic incremental projection of subscribed Events into state S. | Owns update behavior and value; Bus updates it synchronously. The supplied component is not an inert handle for a second authoritative projection. |
| Predicate[E] | Cheap deterministic condition over an applicable Event and projected/staged state. | Has explicit subscriptions and evaluation budget; quarantine is state of its evaluation eligibility. Expensive judgment is a Producer. |
| Trigger[E, I] | Connects a Predicate, firing policy and input builder to the actual Producer[I, O] it starts. | Owns firing eligibility, input resolution and copy isolation and invocation selection; depends on the as-of-N state. A name serializes this relationship but does not replace it in memory. |
| Route[E, M] | Transforms a matching Event into a typed staged message M for future invocation input. | Holds its actual Slot[M] relationship; never mutates an already-started Producer's input. Push staging and explicit pull access follow K. |
| TerminationPolicy | Interprets lifecycle, designated application facts and quiescence into continuation/cancellation/pause/finalisation. | Explicitly scoped to run or Producer; per-Producer decisions precede aggregate per-run decision. Policy behavior belongs here; Bus carries its recorded consequences. |
| Runtime | Execution facility for the supplied Topology. | Owns task/resource execution facilities; executes component operations without constructing another computation or owning displaced Trigger/Route/Bus behavior. |
| Run | One execution interval of a Topology, with an identity and outcome. | Associates Events, invocation identities and replay baseline with that execution; no extra executable object is required. |
| Producer invocation | One scheduled or running execution of a Producer on its private input. | Owns that invocation’s state and behavior. Its historical occurrence is evidenced by Events; an old reference does not restore a task. |
| ProducerRef | Saved identity value describing a Producer invocation. | Contains kind, instance, parent. Initial invocation provenance roots at RunStarted, triggered invocation at TriggerFired; cross-run identity includes run identity. This value is not the invocation itself. |
| Slot[M] | Typed staged-input location used by Routes and input builders. | Supporting component relation/state, not an additional execution primitive. |
| FiringPolicy / Cooldown / Subscription | Values defining eligibility, timing and event selection. | Once, PerEvent, PerKey, WhileTrue; logical or explicit wall-clock cooldown. Not autonomous event speakers. |
| Schema / BlobRef / recorded topology description | Boundary and storage values describing typed Events, externalized bytes or recorded composition. | A recorded topology description is a serialized observation of Topology, not a second executable Topology. |
| Bus history | Persisted Events owned by Bus. | Event segment files and referenced payload blobs preserve the facts. Reader/writer/codec routines implement storage. The advisory segment index in manifest.json indexes it; diagnostic sidecars are ancillary files outside Event history. |

### Concept classification and naming rule

A name must describe a distinction that exists in the computation or its implementation. Topology composes actual computational components. Event, ProducerRef, BlobRef, policy decisions and configuration are values. A Producer invocation is an execution with state; its ProducerRef is only its identity value. Run denotes the execution interval correlated by run_id. Encoding, decoding, persistence and recovery are operations owned under Bus history. Their implementation modules do not become new topology pieces by having names.

The stored JSON and Event are two representations of the same fact across a justified serialization boundary, with one source of metadata. A separate executable Registration/Fragment would instead duplicate the model and is absent. Record is historical terminology for Bus history; it is not another component beside Bus. The recorded topology description describes supplied parts; it cannot execute them. ProducerCodeMetadata stores reported code metadata, not a proof of behavioral identity. The wire key `fingerprint` is retained solely as a historical data-format label.

A pending ProducerEmission or LifecycleEmission is a request for Bus admission, not yet a sequenced Event. `process_admission` validates and assigns ordering before recording the Event. `enqueue_lifecycle` queues a lifecycle payload; it does not claim that an Event already exists. Reader/writer/codec methods cannot create application facts outside Bus admission.

Event metadata and the accepted persisted bytes are stable. Frozen metadata does not recursively freeze mutable containers inside an application payload. Callback consumers have a read-only payload contract; arbitrary mutation by such code is not presented as a runtime-enforced guarantee. The persisted bytes must remain independent of later mutation. Producer input copy isolation is a separate enforced no-sharing guarantee and permits mutation of the Producer’s private input.

RunPhase describes the active computation; RunStatus describes recorded history/result, where INCOMPLETE does not prove a process is running; ResourceState describes acquisition/closing of resources. A finalised computation can still have resources closing. These are distinct state axes of existing execution, not additional actors. Behavioral protocols describe the same supplied objects; they do not instantiate replacements.

### Composition rules

The following is semantic construction notation, not a new API specification:

```text
Topology = compose(
  bus: Bus(history/persistence),
  producers: Producer[I, O]*,
  event_schemas: declarations carried by those Producers and kernel facts,
  views: View[E, S]*,
  predicates: Predicate[E]*,
  triggers: (Predicate[E], FiringPolicy, input_builder -> I, Producer[I, O])*,
  routes: (source selection, Event[E] -> M, Slot[M])*,
  termination: TerminationPolicy,
  initial: (actual Producer[I, O], private canonical-copy I)*
)
Runtime.run(the_same_complete_topology)
```

References nested in Trigger/Route are the actual components of the same composition, not copies created from parallel lists. An unused category may be empty. Event schemas define what can flow; constructing a Topology does not fabricate historical Events. Defaults instantiate real components. Builder construction and direct Python construction must yield this same complete object and relationships. Activation may acquire handles, tasks and locks or initialize execution state; it may not add an absent Bus, replace components with registration records or supply missing semantic relationships. Sources: U; R §§2,4.

There is **no Registration, Registrable, to_registration, Fragment, as_fragment or renamed executable replacement** in this ontology. Same-Bus composition uses the actual parts and their real references. Nested execution is different: an ordinary Producer runs a complete inner Topology with its own Bus and typed export map, then emits selected translated values through the outer Bus. Unmapped inner lifecycle events stay inside. Join is a View/Predicate composition. ProducerSupervisor, Firing and RunTerminator do not become new semantic actors by being existing class names. Sources: U; R §§4–5; K “Substrate composes with itself.”

## Layer 1 — lexical: what the core can say

Sources: T §3.4; C kind constants and lifecycle structures. All rows are existing wire names, whose meanings are required here. Category is an architectural boundary; stratum is emission frequency/purpose. Application kinds are declared by each topology's Producers, outside the reserved namespace. No generic `INPUT_RECEIVED` or `TOPOLOGY_REGISTERED` is invented.

| Wire kind | Category / stratum | Meaning and emission point |
|---|---|---|
| substrate.RunStarted | run / summary | Opens a Run with its composition, schemas, configuration and baseline. |
| substrate.TriggerFired | trigger / event | A Trigger resolved input for the identified scheduled invocation. It does not claim the body already started. |
| substrate.InputBuildFailed | input / incident | A Trigger input build or Route transform failed; identifies which boundary failed. |
| substrate.ProducerStarted | producer / event | The identified invocation started. |
| substrate.ProducerEmittedInvalidEvent | admission / incident | A Producer emission failed its declared boundary contract; the invalid value did not become an application Event. |
| substrate.ProducerCompleted | producer / event | The identified invocation completed. |
| substrate.ProducerFailed | producer / incident | The identified invocation failed, with a diagnostic. |
| substrate.ProducerCancelled | producer / event | Cancellation terminated the identified invocation. |
| substrate.InjectionApplied | route / event | A Route contribution was applied at an instantiation boundary. It does not mean a running input was mutated. |
| substrate.PredicateQuarantined | predicate / incident | A Predicate became ineligible for evaluation because of budget violation or exception. |
| substrate.TerminationMatched | termination / summary | A policy made a consequential decision at a termination/pause boundary. |
| substrate.RunFinalised | run / summary | Final recorded boundary, when the medium permits recording it. |

Bus append, View update, Slot staging and Topology construction need structural assertions and replay evidence, not newly minted core tags. There are no ambient Bus tags in this candidate. Diagnostic sampling belongs to sidecars and must not change the computation's Bus trace (T §6.4). Application-specific ambient events, if introduced by a real Producer, require their own declared schema/cadence.

## Layer 2 — exact typed payload and data boundaries

**P3 is resolved as a target contract.** [LIFECYCLE-DATA-SCHEMAS-r3.json](LIFECYCLE-DATA-SCHEMAS-r3.json) contains the exact object schemas, closed extra-field rules and conditional unions. Its `$defs` are referenced directly by the eleven-layer JSON. This section is the integrated rationale for them. Required field sets are branch-specific; there is no unexplained `Any` standing for a discoverable lifecycle shape. `CanonicalValue` remains deliberately recursive because application data is domain-defined, not because its wire representation is unknown.

Sources inspected directly: C lifecycle structures; `runtime/run_manifest.py:run_manifest`; `runtime/run_start.py:opening_frames`; `runtime/trigger_firing.py:Firing.evaluate/_quarantine`; `runtime/producer_supervisor.py:_producer_task/cancel_producer`; `runtime/run_finalisation.py:matched_payload/finalisation_payloads`; `runtime/run_terminator.py:consult`; `bus.py:stage_routes/_view_failure`; `runtime/producer_input.py:producer_input`; `_support/encoding.py:safe_raw/try_canonical`; T §§3.4,4,6,7,9,10; I. Observed emitters are evidence for what happens, while U/K/T/I and explicit decisions below govern the required target.

### Data values and canonical boundary

- `CanonicalValue` is null, bool, string, a canonical finite number, array of CanonicalValue, or string-keyed object of CanonicalValue. At the Python boundary an int must be in `[-(2^53-1), 2^53-1]`; bool is checked before int, and float must be finite. Values must successfully encode under RFC 8785, including Unicode validity. JSON Schema alone cannot distinguish a serialized integral float from a Python integer; `x-boundary-validation` makes that additional source-language check explicit. No schema validator is claimed to enforce this by shape alone.
- `CanonicalObject` is a string-keyed map of CanonicalValue. The Topology baseline is this extensible metadata map. There are no invented mandatory seed/environment fields: such fields are application-specific and interpreted under the recorded topology description/configuration.
- `ContentHash` is `sha256:` followed by 64 lowercase hex digits. `BlobRef` is exactly `{$blob: ContentHash, bytes: nonnegative safe int}`. Hydration must verify content hash and length before decoding against the selected lifecycle/application schema.
- `ProducerRef` is exactly `{kind: nonempty str, instance: nonempty str, parent: nonempty str|null}`. All three keys exist. Instance identity is Run-local; root parent is null. Names in recorded values resolve to actual components without replacing in-memory references.
- An Event is encoded for storage as exactly `seq`, `kind`, `schema`, `producer`, `t`, `payload`, plus `crc`. The bytes are canonical JSON followed by one newline; CRC32 is computed over canonical JSON of the six fields before adding `crc`. Seq is a nonnegative safe integer, t finite numeric supplementary metadata, and CRC is eight lowercase hex digits. Lifecycle facts use null producer and carry subject ProducerRef inside applicable payloads. Application facts have a real non-null emitting ProducerRef. Blob storage may replace the serialized payload by BlobRef; validation applies to the hydrated payload as well as the reference. There is no separate domain object called a frame or envelope. Encoding is an operation on an Event; checksum validation alone does not establish valid event fields, producer identity or payload schema.

### Exact Event storage boundary

The exact API names the operations directly: `BusHistory.append(Event[Payload])` accepts the already-admitted Event, not an arbitrary mapping. Its internal `encode_event(Event[CanonicalValue | BlobRef]) -> bytes` and `decode_event(bytes) -> Event[CanonicalValue | BlobRef]` describe storage encoding and decoding of the same metadata. There is no additional executable or stored-event class. `BusHistory.read()` resolves stored blobs and returns `Event[CanonicalValue]`; explicit schema/version-aware payload decoding is required before claiming a live application payload type. A historical kind/schema string alone is not a type proof.

Encode/decode validates the exact field set and types without defaults or coercion. Decoding rejects duplicate JSON keys, malformed data, invalid metadata, bad checksums and unsupported schema claims at the appropriate boundary. Checksum validity cannot turn malformed event data into valid history. A checksum-valid but semantically invalid stored Event is a history error, not an incomplete final write to silently truncate. Event size, canonical bytes and newline boundaries remain storage constraints. The writer handles short writes before reporting append success. Blob data must be present and verified before payload restoration; readers do not silently rewrite old schema versions as current ones.

Decoding additionally re-encodes the parsed seven fields canonically and requires exact byte equality, including the terminating newline. A checksum-valid encoding with noncanonical bytes is invalid event data, not an incomplete final write eligible for truncation.

To distinguish application data from storage references, payload encoding forces blob storage whenever application canonical JSON has exactly the root keys {$blob, bytes}, regardless of the configured size threshold. This includes valid-looking and malformed-looking marker values. Reading resolves exactly one outer storage reference; the decoded application data is not recursively interpreted as another reference. This encoding rule applies to newly written history and is not asserted retroactively for historical bytes.

These rules preserve established bytes while correcting accepted types and validation. Exact signatures, ownership and historical schema handling are in the accompanying final-state-r3 API and FINAL edition 3; implementation witnesses cover malformed/missing fields, empty-map rejection, duplicate keys, partial writes, damaged history and blob/schema restoration. Schema fixture success establishes only shape, not these byte/IO/identity guarantees.

**Input isolation is copy isolation, not a prohibition on private mutation.** I supersedes the old deep-sealing rule. Accepted input types are None, strings, bools, canonical-range numbers, lists/tuples, sets/frozensets, string-keyed maps, frozen msgspec Structs and content-hash BlobRefs. Check the accepted type tree; canonicalize/hash/store once; create the private input from those bytes. A frozen Struct restores its declared type; other values arrive in canonical JSON shape. Mutating one's private input reaches no View, Slot or other Producer. Resources belong in Producer construction configuration. Unsupported input becomes trigger/root-scoped InputBuildFailed, not a partially started invocation. The exact API may use typed decoding to validate shape, but the kernel then independently reconstructs from the retained bytes; it never passes a user decoder's cached mutable graph to the body. Frozen root Struct restores its concrete schema and plain JSON is decoded fresh. This proves isolation from the caller and decoder as well as byte identity, without reviving mappingproxy/tuple sealing.

### Recorded topology description and effective configuration

`RunStarted` requires `run_id`, `topology`, `baseline`, `config`; `name` and `previous_run_id` are optional strings, never null when present. Its `topology` field records the supplied actual composition. This description is distinct from the advisory segment index in `manifest.json`; one describes the computation and the other locates stored Events:

| Record | Exact contract and justification |
|---|---|
| ProducerCodeMetadata (wire field `fingerprint`) | `qualname: nonempty str`, `author_version: str|null`; optional `source_sha256: ContentHash`. Identification is best-effort, not proof identical behavior. |
| ProducerKindManifest | `kind`, positive `schema_version`, `schemas: map[kind, full JSON-Schema object]`, `deterministic: bool`, `fingerprint`; `export_map: nonempty map[inner-kind, outer-kind]` is required for a nested-topology Producer and absent for an ordinary Producer; optional `budget`. The actual nested export map selects inner schemas and validates each transformed result against its mapped outer schema. Unlike observed first-schema inference, the declaration must have one coherent per-Producer schema version. |
| TriggerManifest | `id`, `subscription: list[kind]`, `firing_policy ∈ {Once,PerEvent,PerKey,WhileTrue}`, `starts: Producer name`, `predicate: Predicate name`, `cooldown: {basis:logical,appends:nonnegative safe int}`. Predicate/cooldown descriptors correct missing replay evidence; they do not introduce replacement runtime objects. |
| RouteManifest | `id`, `slot`; actual transform code remains part of the supplied topology code required for replay. |
| TopologyManifest | Lists `producer_kinds`, `triggers`, `routes`, `views`, `predicates`, `slots`, `policies`, `initial_producers`; no Topology-level exports aggregate. IDs resolve and category identifiers are unique. Initial descriptions do not mean initial work reruns on resume. Exact maps belong to each nested Producer, and each transformed result is validated against the mapped outer schema. Removing the ambiguous Topology-level aggregate at @2 avoids collisions between different nested Producers; it does not relax the export boundary. Predicates/Slots are now explicit because the Topology actually contains them. |
| Budget | Optional `wall_seconds: WallCap|null`, `event_counts: map[kind,EventCap]|null`. WallCap has positive finite `limit` and nonempty `reason`; EventCap has nonnegative safe integer `limit` and nonempty `reason` (zero forbids yields). |
| RunConfig | `fsync ∈ {NoFsync,Interval,Always}`, positive `admission`, positive finite `budget_us`, positive `hysteresis_k`, `replay_ceiling = 3a`, `vocab_version:"0.9"`, nonnegative `blob_threshold_bytes`, positive finite `poll_interval_ms`, positive finite-or-null `watchdog_seconds`. Exactly when fsync is Interval, positive `fsync_interval_ms` is required; otherwise absent. These are effective settings, not names from which readers guess defaults. |

Observed `run_manifest` loses the Interval duration by writing only its class name and omits per-trigger cooldown/Predicate identity and some actual parts. The required additions follow T's effective-configuration/replay-baseline commitment and U's explicit composition. They are intentional schema evolution, not claims that current @1 records contain those fields. Current source hashes may be unavailable, so source_sha256 stays optional within the required code metadata.

**WallClock is explicitly unsupported by this refactor.** Its historical descriptor `{basis:wall-clock,seconds:positive finite number}` remains a recognizable value for reading evidence. Topology validation rejects any WallClock (including one nested in WhileTrue) before leases, resources or IO. The target's executable TriggerManifest therefore accepts Logical only and its RunConfig ceiling is 3a. Kernel rules about pending timers, expiry and demotion are conditional on a later supported implementation, not a scheduler work item hidden in this schema. This scope decision parallels the retained 3b deferral; it does not claim historical wall-clock configuration never existed.

### Lifecycle payload branches

Every listed object rejects unspecified keys. A field marked optional is absent when not applicable, rather than null, unless null is explicitly part of its type. Canonical-value fields may legitimately contain null. S2 spells out every union branch and its additional relational checks.

| Wire kind | Required target payload and conditions |
|---|---|
| substrate.RunStarted | Recorded topology description/configuration object above. |
| substrate.TriggerFired | `trigger_id`, `firing_key: CanonicalValue`, `factory: Producer name`, `instance`, `input_sha256`; exactly one of `resolved_input: CanonicalValue` or `input_blob: BlobRef`. Inline null is present, not missing. Hash matches the recorded canonical input. Trigger ID identifies a real Trigger or reserved `__initial__` / `__resume__` root; root firing_key equals that root name and parent is null. User Trigger IDs may not use either reserved root name. The initial name is preserved from current limits; the resume root records the distinct new invocation origin without a new tag or Trigger object. |
| substrate.InputBuildFailed | **Trigger/root branch:** `trigger_id`, `firing_key: CanonicalValue`, `error: nonempty str`; no route_id. Covers firing-key/policy callback, input-builder, type/isolation/canonical failure; no selected invocation starts. **Route branch:** `route_id`, `firing_key:null`, `error`; no trigger_id. No contribution is staged, while other Routes and independent Triggers continue. Unsafe attempted keys are diagnostic-normalized before writing. |
| substrate.ProducerStarted | Exactly `producer: ProducerRef`. Ordinary body entry or explicit pre-start cancellation accounting; Started alone does not prove body execution. |
| substrate.ProducerCompleted | Exactly `producer: ProducerRef`. |
| substrate.ProducerEmittedInvalidEvent | `producer`, `reason ∈ {unknown_kind,schema_violation,non_canonical_value}`, `raw_payload: CanonicalValue`; optional `at_path: str` when a boundary check identified one. raw_payload is safe diagnostic representation, not a claim the rejected object was valid. |
| substrate.ProducerFailed | **Ordinary failure:** `producer`, `error`; optional nonempty `inner_run_id` for identified embedded failure. **Wall budget:** `producer`, `error:"budget_exceeded"`, `budget_exceeded:{axis:"wall_seconds",limit:positive finite number,reason:nonempty str}`. **Event cap:** same outer object with `{axis:"event_counts",kind:nonempty str,limit:nonnegative safe int,reason:nonempty str}`. The budget object, not arbitrary error-string equality, identifies the budget variant. |
| substrate.ProducerCancelled | `producer`; optional `cause: str`, optional `caller: str` only if cause is present. These are open annotation strings: policy/external are known values, not an exhaustive enum. Omit unavailable annotations. |
| substrate.InjectionApplied | `route_id`, `target_input_slot`, `message_sha256`, **`instance`, `input_sha256`, `source_seq`**. The added fields identify successful consuming invocation/input and the Event whose Route transform produced the contribution. Emit only for a contribution explicitly consumed by the successful input build, not staging, an ordinary predicate read, or a failed build. |
| substrate.PredicateQuarantined | **Exception:** `predicate_id`, `trigger_id`, `reason:"exception"`, `measured_us:0`, `k:positive int`, `error:nonempty str`. Zero is the existing not-measured sentinel, not a latency assertion. **Budget:** same identity/k fields, `reason:"budget"`, `measured_us:positive finite number`; no error. Measurement exceeds effective budget after consecutive exceedances reach k. |
| substrate.TerminationMatched | **Run decision:** `policy`, `decision ∈ {let-finish,finalise-run,cancel-others}`. **Pause:** `policy`, `decision:"pause-await-input"`, `resume_condition:{producer:nonempty str,kind:nonreserved declared kind}`. **Scoped:** `policy`, `decision ∈ {let-finish,cancel-others}`, `scope:Producer name`, `subtree:bool`; scope/subtree always paired. CONTINUE is a legal policy return that emits no matched fact. |
| substrate.RunFinalised | **Normal:** exactly `{}`, or `{finalisation_payload: non-null CanonicalValue}`, or `{finalisation_payload_dropped: nonempty str}`. **View failure:** `{reason:"view_failure",view,seq,error}`. **Kernel error:** `{reason:"kernel_error",error}`. **Stuck quiescent:** `{reason:"stuck_quiescent",policy,error}`. Fields from incompatible branches cannot be mixed. |

An ordinary body-raised TimeoutError is an ordinary ProducerFailed. The wall-budget variant requires the invocation's own timeout to have expired. Event caps count yielded schema-class names before submission. Pre-start cancellation records Started then Cancelled once without calling the body; cleanup after a terminal/closed Bus does not append a post-terminal cancellation event.

A quarantine's predicate_id names the actual Predicate, not a duplicate of trigger_id; current Firing conflates them. Sharing a Predicate shares its quarantine eligibility. k remains the configured threshold even on the immediate exception path. A successful low-budget evaluation resets consecutive exceedances. These facts do not require adding a new timing tag.

**Resume condition:** in memory the policy condition contains actual Producer and schema references; its wire descriptor is only their names. Validation checks that this Producer declares that schema. Runtime.resume supplies ordinary initial work referring to that Producer, never a raw external Event, never a second ingress class. Pending transport input remains outside Bus history until the actual invocation emits. The paused Run retains its identity/history and does not rerun the Topology's initial work.

**Termination decisions:** K names let-finish, although current Decision lacks it. The target includes it explicitly: suppress new work in the applicable scope, let already active/pending work finish, then allow the appropriate finalisation. Per-Producer scope is composed before run scope. Scoped pause/finalise-run is invalid, because it is a run boundary. Run-level finalise overrides scoped decisions. Cancellation evidence identifies actual selected victims; no-victim cancel request is not fabricated execution. These rules are exact target decisions, not an assertion that existing enum/emitters already implement them.

**Terminal evidence comes from the sequence.** An empty normal RunFinalised remains valid after the finalising TerminationMatched; no outcome field is invented. A finalisation callback returning None yields `{}`; a non-null canonical result is recorded (and may be offloaded); callback exception or invalid result yields finalisation_payload_dropped. View failure appends its diagnostic terminal without reentering the failing View, stops remaining reactions and clears pending control consequences. Failed storage permits a missing terminal; never turn an incomplete prefix into a reported success. The stuck-quiescent guard must not misclassify active input Producers, scheduled invocations or otherwise unfinished work.

### Safe rejected-input evidence

Current `safe_raw` promises nonthrowing diagnostic rendering but invokes unguarded repr and recursive traversal; `try_canonical` can also repr an exception. A hostile repr or cyclic structure can therefore break the invalid-emission record. Required algorithm: try conversion to builtins; safely render unsupported/noncanonical nodes and keys; retain valid canonical structure; guard repr failure, recursion/cycles and final encoding. If any of those paths cannot produce canonical evidence, use the literal string `<unrepresentable>`. Do not invoke the same failing repr again to describe its failure. Error text formatting must also guard hostile exception `__str__`/repr and fall back to its type name; `_support/errors.py:describe_error` currently calls str unguarded. Validate the final diagnostic value through canonical encoding before writing/offloading it. This is an explicit correction to a source-evidenced diagnostic failure path, not permission to accept malformed application data. A finite-memory implementation may report an overall fatal resource error; it must not claim an unrecorded invalid emission was successfully recorded.

### Why lifecycle schema @2

**Planned runtime vocabulary identity is 0.9.** At implementation, CR021 materializes `process/signals/0.9.json`, its `0.9-lifecycle.schema.json`, and byte-identical packaged `src/substrate/event/lifecycle-v2.schema.json`; repoints `process/signals/current.json`; and records actual lock metadata. Candidate status/source references are rebased rather than blindly copied. Historical 0.8 is preserved. No 0.9 production file or lock is created by this planning task. `RunConfiguration.vocab_version` (JSON schema key RunConfig) is exactly `"0.9"`, so new @2 records cannot claim old vocabulary 0.8.

All twelve target lifecycle event encodings use `schema = kind + "@2"` through one declared lifecycle schema version. Established wire kind names stay unchanged. The change is intentional: exact ResumeCondition descriptors, scoped/let-finish decisions, full effective configuration and actual component descriptors, plus consuming-invocation evidence on InjectionApplied, differ from observed @1. Applying these rules silently to old records would rewrite their meaning. Historical @1 readers remain read-only and report historical evidence under @1; they do not assert missing @2 fields or treat legacy staging InjectionApplied as proof of consumption. This document is target specification, not a production vocabulary lock or runtime compliance claim.

## Layer 3 — situated execution and boundaries

RunStarted opens each Run and is its first event. Its run_id, recorded topology description, baseline and effective configuration identify the interpretation of subsequent Events. A Producer invocation is nested inside that Run; ProducerStarted opens its observable lifecycle and one of Completed/Failed/Cancelled closes an individually completed invocation while its Bus accepts lifecycle facts. Pause/finalisation/failed-medium cleanup may leave Started unmatched; resume does not recreate the old task or fabricate its terminal. A paused Run is not a finalised Run. TerminationMatched with pause-await-input is a nonterminal boundary with a stated resume condition. Re-entry preserves the recorded history and reconstructed computation state. Pending transport input is not Bus history. On resume an actual designated Producer consumes that source and emits under its declared schema and provenance. Buffering transport input outside execution does not invent an application Event; the exact target resume interface uses ordinary initial work for the actual condition Producer (P1). Sources: K termination/replay; T §7; A input correction.

An inner Topology has its own Run and Bus. Export is a Producer emission in the outer Run, not shared sequence identity. Correlation therefore includes the relevant run identity; an instance string alone cannot join two Runs. A failed medium may leave a Run without RunFinalised: report incomplete/torn history, not a fabricated terminal. Sources: K composition/persistence; T §5.2.

## Layer 4 — temporal grammar and the complete append cycle

The following order is required for each admitted emission. **Correlation: Bus identity + Run identity + assigned seq N.** Source: K append cycle; T §§6.1–6.3; R §3.

1. Producer submits through bounded Bus admission. Full admission blocks submission; control facts generated by the writer bypass the payload credit bound.
2. Bus validates the selected Producer's declared schema. An invalid value becomes ProducerEmittedInvalidEvent with diagnostic evidence.
3. Bus assigns sequence N and appends the resulting Event to its history/persisted representation.
4. Bus invokes matching Views synchronously. Their values now reflect Events through N.
5. Matching Routes transform event N and stage messages in their actual Slots. A transform failure records route-scoped InputBuildFailed and stages no contribution; other Routes and independently eligible Triggers continue.
6. Subscribed non-quarantined Predicates evaluate in declared order against the same as-of-N projected/staged state. Eligible Triggers resolve and independently copy inputs, enqueue TriggerFired and schedule the selected Producer invocation. A failed builder enqueues InputBuildFailed and schedules no invocation.
7. Generated control facts drain FIFO; each receives a full append/reaction cycle and its own sequence before further admitted application traffic. Cascades retain this ordering.
8. Scheduled Producer bodies start outside the synchronous cycle. Runtime supplies execution facilities; the actual Producer-to-Bus connection carries their outputs. At the appropriate between-cycle boundary termination policy is consulted; an idle/quiescence path also consults it.

**Fatal View failure is an explicit exception to ordinary reaction processing:** append RunFinalised carrying view_failure, view identity, failing seq and error when recording is possible; stop the remaining reactions and discard pending control work. The terminal write must not recursively invoke the failed View. A failed medium still forbids fabricating a terminal. Sources: T §6.3; C Bus._view_failure and process_event.

**Policy observation ordering (r3 target):** after the synchronous cycle/control cascade, consult policy for each recorded observation once in increasing seq order, excluding only TerminationMatched itself as decision bookkeeping. Its resulting cascade, ProducerCancelled, failure and application descendants remain observable to policy; do not suppress an entire cascade. Policy-consequence observations join after the already-captured lower-seq batch. Victim selection/cancellation is idempotent; a stop decision prevents subsequent consultation or activation. The observed old Bus loop consulted only its latest event after the cascade; that is evidence of current code, not the target per-event contract. No policy callback runs inside a half-updated View/Route state. This exact observation plan resolves P5 without pretending traces alone determine required semantics.

| Temporal rule | Correlation / units / source |
|---|---|
| No awaits or reentrant submit in the synchronous reaction cycle; reject reentrant calls from View, Predicate, Route transform or input builder. | Same Bus/cycle; T §6.2. |
| A Route contribution from N is available to input builders responding to N. | Same Bus/cycle and actual Slot; K Route. |
| All Predicates in a cycle see the same state after processing Event N; Producer bodies start afterwards. | Same Bus/cycle; K append cycle, T §6.2. |
| Logical cooldown advances on matching subscribed appends, not elapsed time or unrelated events. | Trigger identity; configured append count, K Trigger. |
| Wall-clock cooldown semantics are conditional on future support: explicit opt-in would record replay ceiling 3b. This target rejects WallClock before resources. | Trigger/Run; K Trigger plus edition-2 scope decision. Historical descriptor retained; no scheduler introduced. |
| Predicate budget exceedance accumulates according to configured hysteresis; exceptions quarantine immediately. | Predicate/Run; microseconds and count, T §9 and §6.3. |
| No Event follows the final RunFinalised of a Run; pause has no such terminal effect. | Run; K termination, T §5.2. |

**Parameters:** admission capacity (positive count), predicate_budget_us (microseconds), predicate_hysteresis_k (positive count), each Trigger's cooldown basis/value, persistence fsync policy/interval, blob threshold and optional watchdog duration. Their effective values belong to component configuration and the Run baseline. This candidate establishes no new defaults. T §19 declares configurable normative defaults: admission 1024 Events, predicate budget 100μs, hysteresis 3, fsync interval 100ms and blob threshold 64KiB. Those values are declared once in the target JSON rather than repeated in each invariant; concrete API placement follows in planning. Final executable configuration must have one authoritative value per parameter and retain its recorded historical value.

## Layer 5 — state transitions and relations

Every rule below is correlated explicitly. Unrelated Producers may interleave; these are not global allowed-next lists. Sources: K lifecycle, Trigger, TerminationPolicy, Replay; T §§5–10.

| State/transition | Allowed behavior and correlation |
|---|---|
| Run opening → running | RunStarted precedes application and subsequent lifecycle Events in that Run. |
| Invocation selected → started | Initial selection roots in RunStarted; triggered selection records TriggerFired with resolved input before its invocation's visible work. Correlate by Run + invocation instance. |
| Started → emissions* → Completed / Failed / Cancelled | Exactly one terminal for an individually completed invocation while Bus accepts lifecycle facts; no subsequent application emission for that terminated invocation. Run finalisation, pause or failed medium may leave Started unmatched because later host cleanup cannot append after the terminal/pause boundary; resume does not restore those old tasks; the Run boundary does not fabricate a per-invocation body outcome. Invalid-emission diagnostics can occur while it runs. Correlate by Run + subject/emitter instance, not by raw equality of differently located payload fields. |
| Trigger input-build failure | Replaces successful firing for that attempted input; no invocation is created by the failed attempt. Correlate by Run + Trigger + attempted cycle/firing key; a future retry remains legal. |
| Route transform failure | Stages no contribution from the failed transformation and records route-scoped InputBuildFailed. It does not suppress another Route or an independently eligible Trigger in the same cycle. Correlate by Run + Route + attempted cycle. |
| Predicate active → quarantined | Stop consulting this Predicate; its quarantine Event remains observable to other conditions and policy. Correlate by Run + Predicate identity. No automatic recovery transition is invented. |
| Running → paused → running | Pause records a resume condition; application input satisfying it still originates in a real Producer and undergoes Bus admission/cycle. Correlate by Run; concrete restart interface is P1. |
| Running → finalised / failed | Policy or fatal failure terminates execution; append RunFinalised when safe. A failed write may instead leave a prefix without terminal. Correlate by Run. |
| Cancellation | Flat by default; subtree cancellation only by explicit composed policy. Each affected invocation records its own outcome when recording remains possible. |

**Execution-state ownership (decided, carried from F §5/§6):** the same Topology and actual component instances may execute again using a fresh, single-use Runtime. An exclusive topology/component lease prevents concurrent execution or reentrant reset. Fresh execution resets component execution state; resume reconstructs it from the retained history. No component/topology clones or second executable model are introduced. Acquired leases/resources must be released on partial activation failure. The Producer-input correction changes the input interface, not this already-decided ownership rule.

**Quiescence** means no running Producers, empty admission and control queues, no true-and-unfired eligible Trigger, and no pending wall-clock cooldown firing (K TerminationPolicy). Scheduled invocations count as unfinished work, not quiescence. Logical cooldown alone does not mature without appends. If a human-input Producer is running and blocked on its source, it is active work; a policy must not mistake an empty admission queue for its absence. Human input does not require an always-running task: its transport can retain pending input outside the Run until the actual Producer is invoked, including after resume.

Typed relations:

| Kind | Relation and effects |
|---|---|
| derives | View.value derives from subscribed Bus Events through seq N, immediately after its update at N and before predicates at N. |
| derives | Saved history represents the Bus event sequence; durability is to the fsync boundary under the configured policy, not a claim that every admitted value is already durable. C Bus.append_envelope → RecordWriter.append verifies this relationship. |
| replays | Level 1 reconstructs Views from the recorded baseline and ordered Events. Apply deterministic updates; no Producer bodies or external effects run. |
| replays | Level 2 reconstructs coordination decisions/resolved inputs from history and the matching topology code, without calling real Producers. |
| replays | Level 3a runs real Producers only when every Producer is declared deterministic and replay_ceiling is 3a; it can repeat their external effects. Level 3b replaces every Producer with a log-backed deterministic emitter and uses recorded sequence as admission order, yielding byte-identical recorded output. No real Producer body runs in 3b; never label substitution a live external execution (T §12). |
| derives | The recorded topology description projects component identifiers/schemas/configuration from the actual Topology. It is evidence, not an executable replacement. |

**Replay scope:** the definition above states what 3b means when supported. It does not reverse [amendment A1.1](../../../../docs/specs/product_spec/draft7_amendment_A1_replay_3b.md), which defers its implementation; inspected `record/replay.py` still refuses level 3b explicitly. This core correction must not silently add a replay feature or report the deferred path as passing.

There is no universal compensates relation: cancelling a Producer does not undo its external effects or remove recorded Events. An application saga must name its own compensating Producer, trigger, evidence and postcondition. Source: K append-only commitment/non-goals; G relations.

## Layer 6 — operators and responsibility boundaries

Domain and runtime grammar coincide substantially here because the product is a runtime. Dual classification is explicit: Producer, Bus, View, Predicate, Trigger and TerminationPolicy are both meaningful model concepts and active operators; Runtime is an execution operator, Run denotes an execution interval, and Event is a value. These classifications do not manufacture additional runnable objects.

| Operator | Consumes / does / produces |
|---|---|
| Producer | Private canonical-copy I and its configured source/resources → streams declared O → submits through its actual Bus relationship. Invocation success/failure/cancellation has the corresponding lifecycle consequence. No independent semantic forwarding operator. |
| Bus | Producer submissions and kernel control facts → validates, orders, appends and conducts the reaction cycle → recorded Events and component reactions. Owns persistence relationship and control priority. |
| View | Subscribed Event[E] → deterministic state S. Produces a value, not a fabricated view-rendered signal. |
| Route | Selected Event[E] → typed staged M in Slot[M]; failed transform → InputBuildFailed. Application of staged contribution is evidenced by InjectionApplied. |
| Predicate / Trigger | Event and actual View/Slot state → gate/firing-policy decision and private canonical-copy I → TriggerFired or InputBuildFailed; quarantine → PredicateQuarantined. |
| TerminationPolicy | Scoped computation state/events/quiescence → explicit decision → TerminationMatched and applicable cancellation/finalisation through the Bus. |
| Runtime | Complete Topology → task scheduling, execution/resource lifecycle and result. It does not compile a second topology or supply a missing Bus. |
| Nested-topology Producer | Typed I → executes complete inner Topology → exports only mapped values as ordinary outer Producer emissions. Inner failure carries diagnostic provenance. |

No LLM provider or fallback is intrinsic to the core. A model-using Producer's own application contract must declare live/mock/substitution identity and authoritative external evidence; a kernel run with substituted outputs cannot report that a real model ran. Performance constraints are the bounded admission, synchronous deterministic projections and cheap budgeted predicates already stated, not a new throughput guarantee. Sources: K non-goals/composition; T §9; G Layer 6.

## Layer 7 — evidence and structural acceptance

These constraints are `required`; “mechanical” describes a feasible check, not a check run for this document. Sources: U; K/T; G evidence and dual contract.

| Evidence constraint | Enforcement and witness |
|---|---|
| Complete object correspondence | Mechanical identity/reference checks: direct and builder construction supply Bus and actual parts; Runtime receives that same composition. Structural review follows the call path to confirm components own their named operations. |
| One append authority | Mechanical path checks and execution trace: application emissions reach Bus validation/ordering; no external-input direct record append. Storage writer is below Bus authority. |
| Application provenance | Every application Event resolves to a real Producer invocation with start/input/output evidence. Merely attaching a ProducerRef to at-rest bytes does not pass. |
| Dense ordering / immutable prefix | Sequence is contiguous in healthy history; replay cites run/seq. No rewritten old Events to fit new grammar. Torn-tail recovery reports the cut point. |
| Input copy isolation | Re-read/hash the recorded resolved input; verify later Routes cannot mutate running input. Mutable input-state isolation must be checked against the applicable isolation amendment, not assumed from copying a name. |
| Typed boundary accuracy | Positive and negative examples for multi-event Producer/Trigger, Route→Slot and View value types; runtime rejects wrong schema/kind/noncanonical values and records the reason. |
| Incident evidence | Invalid emission has subject, reason and safe raw value; failed build has location and error; Producer failure has subject/error; quarantine has cause and corresponding diagnostic. |
| Summary evidence | RunStarted gives baseline/schema interpretation; TerminationMatched identifies policy/decision; finalisation and its correlated preceding policy event identify outcome or failure context. A normal empty RunFinalised is permitted. Missing terminal due to failed medium is explicit, not success. |
| Blob evidence | A referenced blob exists, matches its content hash/size and was stored before the referencing event. Input hash validates resolved canonical input. |
| External-effect evidence | An application event claiming an external effect names its authoritative artifact and carries the artifact's own identifying value. A recorded claim alone does not prove a charge, file write or model response. |
| Authoring evidence | A small direct-construction example and equivalent builder example execute without Registration, Fragment, external bypass or private runtime calls. A materially different composition exercises the same model. These examples remain to be built. |

### Dual-contract audit

The saved Bus history is the artifact-side counterpart; there is no UI in this core grammar. Structural object assertions complement it because a correct-looking trace alone cannot prove correct ownership.

| Behavior tag(s) | Artifact counterpart / structural evidence |
|---|---|
| RunStarted | First recorded Event and its topology description match the supplied complete Topology, schemas and baseline. |
| TriggerFired | Resolved-input bytes/hash and invocation reference; actual Trigger→Producer relationship. |
| InputBuildFailed | Located diagnostic event; absence of an invocation from that failed attempt. |
| ProducerStarted | Subject invocation exists. An ordinary start executes its body; explicit pre-start cancellation may record Started then Cancelled without entering the body (runtime/producer_supervisor.py:79–92). The paired trace must identify that path rather than claim body execution. |
| ProducerEmittedInvalidEvent | Diagnostic event replaces invalid application fact; original invalid kind does not enter valid application history. |
| ProducerCompleted / ProducerFailed / ProducerCancelled | Per-invocation terminal event and matching observed execution outcome. |
| InjectionApplied | Required: Route/Slot/hash evidence at firing, correlated to the resolved input. Observed staging-time emission does not yet prove actual consumption; see P6. |
| PredicateQuarantined | Diagnostic event and subsequent absence of consultations of that quarantined Predicate. |
| TerminationMatched | Policy decision event and matching continuation/pause/cancellation/finalisation behavior. |
| RunFinalised | Last event of a normally recordable terminal Run, outcome/result correspondence; failed-medium exception tested separately. |

Every tag has a counterpart. These are requirements for future executions, not claims that the existing code passes.

## Layer 8 — report binding

Each implementation report binds **Observed** to actual `(grammar edition, run_id, seq, kind, payload)` evidence and source/component observations; **Expected** to the numbered layer/rule here; **Delta** to a concrete mismatch; **Hypothesis** to a proposed explanation clearly separated from observation. Lifecycle/application behavior belongs in Observed/Expected, incident diagnostics in Notes, structural artifacts in the artifact contract, and proposed changes in Grammar Drift. There is no fabricated Rendered section for this non-UI core. No execution was performed for this candidate: its observations are source inspections only. Source: G Layer 8 / dual contract.

## Layer 9 — version and status

```text
document_id: core-substrate-grammar
edition: r3
date: 2026-12-14
status: candidate
locked: false
locked_at: null
locked_by: null
prior_candidate: core-substrate-grammar-r2
production_vocabulary_changed: false
```

This candidate is a new statement of the corrected core model, not a claim that historical vocabulary v0.1 was absent. Observed payload evidence remains tied to the inspected source revision and existing records; it does not become retrospective proof that those records satisfy this candidate. Exact conditional schemas are resolved in r3. Independent correctness review precedes target-specification ratification; runtime tests and production vocabulary changes remain separate work. This document does not execute K2's final lock/sign-off step because the requested deliverable is a candidate. Source: G entry status/version; explicit task scope.

## Layer 10 — growth, contradictions and bounded remaining work

Use G's ten proposal kinds: NEW_TAG_PROPOSED, PAYLOAD_FIELD_PROPOSED, SEQUENCE_RULE_PROPOSED, INVARIANT_PROPOSED, TAG_SPLIT_PROPOSED, TAG_MERGE_PROPOSED, TAG_DEPRECATION_PROPOSED, ENTITY_MERGE_PROPOSED, RELATION_PROPOSED, STATUS_CHANGE_PROPOSED. Changes identify candidate element, layer, source, cause and rationale; future ratification records who/when/grounds and creates a new edition. Never rewrite old evidence to fit the new rule.

Candidate-specific conventions: keep real wire names; distinguish conceptual notation from emitted Events; classify existing code as observed; pair core behavior with record and structural evidence; no invented signals for passive objects; no lock metadata asserting work not done. The complete Topology, Bus-owned history and Producer-only application input are settled user requirements, not open proposals.

| ID / proposal kind | Concrete issue and disposition |
|---|---|
| P1 — STATUS_CHANGE_PROPOSED + RELATION_PROPOSED, Layers 0/3/5/6 | **Observed defect:** payload_resolution accepts nonreserved Lifecycle input with producer=null; A also verifies live injection and at-rest direct append. **Required replacement:** actual input Producer invocation, schema validation, provenance and full Bus cycle. **Resolved meaning:** while paused or no Runtime is active, pending transport input is outside Bus history; after resume the designated actual Producer emits it under its schema and provenance. The exact target Runtime.resume uses ordinary initial work for the policy's actual Producer and schema; no raw input Event API or new ingress primitive. Transport resources stay outside Bus history until that invocation emits. Verify live/paused/idle/restart cases; no downstream compatibility condition applies. |
| P2 — STATUS_CHANGE_PROPOSED, Layer 0 | Latest technical/product APIs prescribe Fragment and a Bus-less Topology; kernel v17 calls record a ninth piece. U resolves these contradictions: remove partial/duplicate compositions; Topology includes Bus; persisted history belongs to Bus. This is settled direction, requiring propagation into the next integrated target/specification. |
| P3 — INVARIANT_PROPOSED + PAYLOAD_FIELD_PROPOSED, Layers 2/7 | **Resolved in r3:** exact conditional lifecycle/data schemas and canonical boundary rules in S2 and Layer 2, with named observed defects and intentional @2 changes. Remaining work is implementation and execution verification, not schema discovery. |
| P4 — INVARIANT_PROPOSED, Layers 0/3/5 | **Decided in F:** exclusive Topology/component lease; same components reused with a fresh single-use Runtime; explicit fresh-state reset or resume reconstruction; no clones. Carry that rule into the next API edition and verify repeated-run/reentrant-use cases. Do not reopen it merely because the older input API was wrong. |
| P6 — STATUS_CHANGE_PROPOSED, Layers 1/2/7 | **Concrete discrepancy:** T §10 (line 741) states InjectionApplied records a Route contribution at firing time; C Bus.stage_routes (lines 269–294) emits it on staging, even if no Trigger consumes the message. Candidate required meaning follows the spec: contribution applied at an instantiation boundary. Current staging emission is observed evidence only, not proof input included the value. **Resolved target:** emission at successful explicit consumption, with instance/input_sha256/source_seq correlation in schema @2. Implementation/tests must establish conformance; old @1 evidence remains staging evidence. |
| P5 — SEQUENCE_RULE_PROPOSED, Layers 4/5 | **Resolved r3 target:** FIFO full cycles and post-cycle starts; policies observe recorded Events once in increasing seq order, excluding only TerminationMatched bookkeeping. Descendant/lifecycle facts remain visible. Consequence observations append after captured lower-seq batch; stop prevents further consultation/activation. Verify actual cascade/failure/cancellation traces against this required contract; observed old latest-only consultation is not authority to hide events. |

The accompanying target JSON uses K2 section names for machine-readable entities, payloads, correlations, relations and requirements. This readable document remains authoritative for conceptual review and integrated rationale. The JSON is not a production vocabulary and does not invent emissions to satisfy a naming checker.

## Candidate review record

The draft covers all eleven K2 layers, supplies explicit component relationships and the append cycle, accounts for all twelve core wire kinds, distinguishes observed payloads from required semantics, and states counterpart evidence for every core tag. Schema-shape and isolated materialization checks are reported below; no runtime conformance, refactor execution or production lock is claimed. The conditional-schema and input representations are resolved target requirements; runtime execution evidence is still separate. The prior edition-1 implementation plan remains historical and does not override this edition. This complete edition and its JSON/schema counterparts are target-specification artifacts, not production changes.


## Schema artifact verification

The standalone data schema passes Draft 2020-12 meta-validation. [SCHEMA-EXAMPLES.json](SCHEMA-EXAMPLES.json) contains 145 positive/negative shape cases covering all twelve kinds and their conditional variants; [SCHEMA-VALIDATION.json](SCHEMA-VALIDATION.json) records 145 passing cases. Reproduce with `uv run --no-project --with jsonschema python validate_schema_examples.py` from this directory, using an ephemeral tool environment rather than changing project dependencies. These checks exercise JSON Schema shape only. They do not establish x-relations, safe-diagnostic execution, canonical Python-boundary behavior, content-addressed bytes, lifecycle/cycle execution or runtime conformance. The [builder contract](BUILDER-SCHEMA-CONTRACT.md) is supervisor source to embed in the self-contained implementation card together with exact declarations; it is not another file the builder must retrieve.
