# Builder contract: lifecycle/data validation for core schema @2

Supervisor source for embedding directly in CR021. The builder receives the card's exact owned declarations plus this entire contract; it does not need to open a grammar, schema JSON or planning file. These rules constrain those declarations and their validator. A permissive Struct by itself does not discharge conditional validation. No production implementation is claimed here.

## Boundary and version rules

1. All twelve established `substrate.*` kind names remain unchanged. New target emissions use `kind + "@2"`; shared lifecycle schema version is 2. Reject unknown reserved kind or unsupported schema version on the write boundary. Historical @1 records decode with their historical contract, read-only; never apply @2 required fields retroactively, relabel records, synthesize missing facts or interpret legacy staging `InjectionApplied` as consumed input.
2. Every closed object below rejects extra keys. Optional means omitted unless its type explicitly permits null. A present `resolved_input:null` is valid and differs from absent. Boolean is not an integer for Python-boundary integer/range checks.
3. CanonicalValue recursively allows null, bool, string, finite float, safe Python int, arrays and string-key objects. Python ints are within `[-9007199254740991,9007199254740991]`; floats are finite. Enforce canonical/RFC8785 encoding including Unicode validity, not merely JSON encoding. Serialized integral floats cannot be distinguished from Python ints by JSON Schema alone: enforce original Python type/range at admission. CanonicalObject is the extensible string-keyed object form.
4. IDs/names/hash-bearing references specified nonempty cannot be empty strings. A ContentHash is exactly `sha256:` plus 64 lowercase hex digits. BlobRef is exactly `{"$blob": ContentHash, "bytes": safe nonnegative int}`; check bytes exist and match hash/length when resolving. Reference shape alone is not evidence bytes exist.
5. ProducerRef is exactly `{kind: nonempty str, instance: nonempty str, parent: nonempty str|null}`; parent key always exists. Resolve subject/emitter identities within the current Run. Root parent is null. Cross-run references require the enclosing run identity, not instance alone.
6. Encoded Event keys are exactly seq, kind, schema, producer, t, payload and crc. Canonical JSON plus newline is the storage format; CRC32 covers canonical JSON of the six Event fields without crc. Seq is safe nonnegative int, t finite numeric supplementary metadata, crc eight lowercase hex digits. Reserved lifecycle producer is null; applicable payload carries subject ProducerRef. Application producer is a real non-null invocation. Checksum validity is distinct from field/schema validity; neither a mapping nor a checksum alone proves a valid Event. A pending external transport input is not an Event.
7. The encoded Event payload can be offloaded as BlobRef. Validate the reference and hydrated typed lifecycle payload. A blob reference cannot bypass the selected lifecycle schema. Validation is before append, including trusted control emissions. Application emissions cannot enter the lifecycle/control route to bypass validation.

## Exact supporting data

- ProducerCodeMetadata: required qualname nonempty string and author_version string|null; optional source_sha256 ContentHash. ProducerCodeMetadatas are best-effort identity, not proof of behavior.
- WallCap: limit finite >0, reason nonempty string. EventCap: limit safe integer >=0, reason nonempty string; zero forbids every yield of that kind. Budget has optional wall_seconds WallCap|null and event_counts map[kind,EventCap]|null. No unknown keys. Event cap counts yielded schema class names before admission.
- ProducerKindManifest requires kind, schema_version safe integer >=1, schemas map[kind,full JSON-Schema object], deterministic bool, fingerprint. export_map nonempty map[inner-kind,outer-kind] required for nested-topology Producer and omitted for ordinary Producer; optional budget. Select inner kinds from actual typed map keys, derive declared outputs from its values, and validate each transformed result against that specific mapped schema. A declaration has one coherent schema version; do not select the first schema's version and silently ignore disagreement.
- TriggerManifest requires id, subscription list[kind], firing_policy exactly Once/PerEvent/PerKey/WhileTrue, starts Producer name, predicate Predicate name, cooldown. Executable target cooldown is exactly `{basis:"logical",appends:safe integer>=0}`. Historical/future WallClock descriptor is `{basis:"wall-clock",seconds:finite>0}` but Topology validation rejects it, including nested WhileTrue cooldown, before lease/resource/IO. No wall-clock scheduler belongs in this card/refactor.
- RouteManifest requires id and slot. TopologyManifest requires producer_kinds, triggers, routes, views, predicates, slots, policies, initial_producers lists. There is no Topology-level exports aggregate at @2; per-nested-Producer typed maps are authoritative. Component names are unique in their category. Trigger starts/predicate, Route slot, initial producer and declared event references resolve to actual components. Initial descriptions never mean initial work reruns on resume. Never merge different nested Producer mappings into an ambiguous aggregate or infer a map from arbitrary transform code.
- RunConfig requires fsync exactly NoFsync/Interval/Always; admission safe integer >=1; budget_us finite >0; hysteresis_k safe integer >=1; replay_ceiling exactly "3a" for this executable target; vocab_version exactly "0.9"; blob_threshold_bytes safe integer >=0; poll_interval_ms finite >0; watchdog_seconds finite >0 or null. fsync_interval_ms is required safe integer >=1 exactly when fsync=Interval and absent otherwise. Record effective supplied settings, not inferred defaults. API poll_seconds converts to milliseconds. Historical @1/WallClock/3b evidence remains readable under its own contract. Level3b remains explicitly deferred, not implemented here.
- ResumeConditionDescriptor is exactly `{producer:nonempty str,kind:nonempty nonreserved event-kind str}`. Resolve the actual Producer and confirm it declares that schema. In-memory condition holds actual Producer/schema objects; descriptor is serialized evidence only, never an alternate ingress component. Resume initial work refers to the condition's actual Producer and its typed input. No raw Event injection, at-rest application append or fake ProducerRef.

## Twelve lifecycle payloads

### 1. RunStarted

Required run_id nonempty string, topology TopologyManifest, baseline CanonicalObject, config RunConfig. Optional name string and previous_run_id nonempty string; omit unavailable fields, never null. RunStarted is first Event of the new Run; it need not have seq zero when Bus history contains prior Runs. Baseline has no invented required fixture/seed keys.

### 2. TriggerFired

Required trigger_id nonempty string, firing_key CanonicalValue, factory actual Producer name, instance nonempty string, input_sha256 ContentHash; exactly one of resolved_input CanonicalValue or input_blob BlobRef. No both/no neither. Hash canonical resolved input and verify byte identity with the isolated input supplied to the invocation. `factory` is recorded name, not an in-memory factory indirection.

trigger_id is actual Trigger or reserved `__initial__`/`__resume__`; root firing_key equals root identifier and parent is null. Preserve existing __initial__ name. Reject user Trigger IDs equal to either reserved root identifier at Topology validation. Resume root selects new actual input invocation in the paused Run; do not rerun topology.initial. These are provenance identifiers, not new Event tags or Trigger objects.

Input isolation follows canonical-copy amendment: accepted trees are None/scalars, lists/tuples, sets/frozensets, string-key maps, frozen msgspec Structs and BlobRefs. Check accepted types, canonicalize/hash/store, then validate typed decode and independently reconstruct once more in the kernel from those retained bytes. Body never receives a user decoder's cached mutable graph; final root Struct reconstructs to its concrete schema and plain JSON is decoded fresh. Frozen Struct restores own type; other values arrive JSON shape. Own private mutation is allowed; no mutable sharing with Views, Slots or another Producer. Do not restore mappingproxy/tuple deep-sealing behavior. Unsupported input takes InputBuildFailed path.

### 3. InputBuildFailed

Exactly one branch:

- Trigger/root: trigger_id, firing_key CanonicalValue, error nonempty string; no route_id. Includes firing-policy/key callback, input builder, type/copy/canonicalization failure. No invocation is selected by that failed attempt. Policy callback failure has firing_key null; root failure carries its reserved root key. Safely normalize an invalid attempted key before diagnostic serialization.
- Route: route_id, firing_key exactly null, error nonempty string; no trigger_id. No contribution staged from that transformation. Other Routes and independent eligible Triggers still execute; do not globally suppress firing.

### 4. ProducerStarted

Exactly producer ProducerRef. An ordinary invocation starts its body. Explicit cancellation before task entry emits Started then Cancelled exactly once without calling body; Started alone is not body-execution proof.

### 5. ProducerEmittedInvalidEvent

Required producer ProducerRef, reason exactly unknown_kind/schema_violation/non_canonical_value, raw_payload CanonicalValue. Optional at_path string when boundary check identified a path. Safe raw value is diagnostic rendering, not accepted application output. Record diagnostic instead of invalid application kind; enforce safe conversion below.

### 6. ProducerCompleted

Exactly producer ProducerRef, after completed invocation. Do not write any invocation terminal after Bus terminal/closure merely to repair lifecycle counters. A normally finalised or paused Run may leave Started unmatched when its active invocation is cancelled by later host cleanup. Resume does not restore those old tasks or synthesize their terminal events. The Run boundary proves the Run stopped, not that an individual body completed or emitted a cancellation event.

### 7. ProducerFailed

Exactly one shape:

- Ordinary: producer, error nonempty string; optional inner_run_id nonempty string only when an actual embedded failure supplies it. No budget_exceeded field.
- Own wall-budget expiry: producer, error exactly "budget_exceeded", budget_exceeded exactly `{axis:"wall_seconds",limit:finite>0,reason:nonempty str}`.
- Event cap: producer, error exactly "budget_exceeded", budget_exceeded exactly `{axis:"event_counts",kind:nonempty str,limit:safe integer>=0,reason:nonempty str}`.

A body-raised TimeoutError is ordinary failure unless this invocation's own timer expired. Arbitrary ordinary error text equal to "budget_exceeded" is not budget evidence; presence of the typed budget_exceeded object distinguishes it. No null optional values or cross-branch field mixes.

### 8. ProducerCancelled

Required producer ProducerRef; optional cause string and caller string. caller requires cause. Unknown annotation strings remain legal: policy/external are not an exhaustive enum. Omit absent caller, never emit null. Pre-start pair and post-terminal cleanup rules above apply; cancellation request itself is not proof the task stopped.

### 9. InjectionApplied

Required route_id, target_input_slot nonempty strings; message_sha256 ContentHash; instance nonempty string; input_sha256 ContentHash; source_seq safe nonnegative int. Names identify actual Route/Slot, source_seq identifies source Event, hash identifies that transformed message, instance/input hash identify the consuming successful invocation/input.

Emit only for a staged contribution explicitly consumed during a successful input build. Staging alone, predicate reads, ordinary nonconsuming reads, no firing and failed input build emit no applied fact. Do not equate the message hash with the whole resolved-input hash. Correlate these facts with the same TriggerFired and preserved contribution snapshot, not whatever later occupies the Slot. Historical @1 staging emission is explicitly weaker evidence.

### 10. PredicateQuarantined

Required actual predicate_id and consulting trigger_id nonempty strings, k safe positive int; exactly one cause branch:

- Exception: reason="exception", measured_us=0, error nonempty string. Immediate quarantine, no hysteresis waiting. Zero is a no-measurement sentinel.
- Budget: reason="budget", measured_us finite >0; no error. measured_us exceeds effective budget and consecutive exceedances reached configured k. A non-exceeding evaluation resets the consecutive count.

Do not duplicate Trigger ID into Predicate identity. Shared Predicate quarantine belongs to that actual Predicate and disables all consulting Triggers, with the emitted trigger_id identifying the consultation which caused it.

### 11. TerminationMatched

Decision return enum is continue/let-finish/finalise-run/cancel-others/pause-await-input. CONTINUE emits no matched fact. Exact wire shapes:

- Run: policy nonempty string, decision let-finish/finalise-run/cancel-others; no scope/subtree/resume_condition.
- Pause: policy, decision="pause-await-input", resume_condition ResumeConditionDescriptor; no scope/subtree. Missing/null/undeclared condition is invalid.
- Scoped: policy, decision let-finish/cancel-others, scope actual Producer name, subtree bool; both scope fields required, no resume_condition. Scoped pause/finalise-run invalid.

Policy observations occur once per recorded Event in increasing seq order after cycle/control drain. Exclude TerminationMatched itself only; its cascade and cancellation/failure/application descendants remain observable. New consequence observations append after captured lower-seq batch; stop prevents further consultation/activation. Per-Producer scope is composed before run decision; run finalise overrides scoped decisions. Let-finish suppresses new scoped Trigger work but allows already-active/pending work to finish; record the transition, do not emit a matched fact on every drain poll. Cancellation with no selected victim must not claim a cancellation occurred. Explicit subtree flag records propagation choice; default cancellation is flat.

### 12. RunFinalised

Exactly one of:

- Normal empty `{}` when finalisation callback absent/returns None; preceding finalising TerminationMatched proves ordinary outcome.
- Normal `{finalisation_payload:non-null CanonicalValue}` when callback succeeds; outer/inner offload follows BlobRef contract.
- Normal `{finalisation_payload_dropped:nonempty str}` when callback raises or yields noncanonical value. Do not also carry finalisation_payload.
- `{reason:"view_failure",view:nonempty str,seq:safe nonnegative int,error:nonempty str}`.
- `{reason:"kernel_error",error:nonempty str}`.
- `{reason:"stuck_quiescent",policy:nonempty str,error:nonempty str}`.

No cross-branch fields. View failure append does not invoke failed View again; stop reactions and discard pending control work. No Event follows terminal. Failed medium permits absent terminal and incomplete history, not invented success. Stuck-quiescent cannot fire while actual source Producer, scheduled work or eligible unfinished work remains. Watchdog is disabled when configured null; do not inherit an unconditional two-poll failure under a live/paused input source.

## Safe invalid-data/error conversion

Try msgspec.to_builtins; on conversion failure try guarded repr of original. Walk successful builtins, preserving canonical scalars and recursively mapping arrays/objects. Stringify unsafe integers, nonfinite floats, unsupported objects and nonstring keys with guarded repr. Guard cycles, recursion errors, repr/str exceptions and final canonical encoding. If rendering cannot produce canonical evidence, use literal string `<unrepresentable>`; do not call failing repr again to describe its failure. Verify final canonical bytes before writing/offloading diagnostic. Error description similarly falls back to exception type name if its stringification fails. Diagnostic representation can be lossy; never claim it is the original valid application object. Real process-wide resource failure is not a successful diagnostic record.

## Required verification witnesses

Exercise every valid branch and adjacent invalid branches: absent/extraneous/nullable fields, unknown enums, wrong scope, integer/bool confusion, nonfinite/unsafe values, both/neither resolved-input forms, blob identity failure, arbitrary invalid object with hostile repr/cycles, body TimeoutError versus own budget, pre-start cancellation, Route failure alongside independent Trigger, empty normal terminal, fatal View nonreentry, partial storage failure, and applied contribution correlated to successful input. Verify missing Interval duration and fake Producer/resume schema references fail; all WallClock configurations fail before resources. Verify old @1 reads remain historical, never rewritten as @2 or upgraded to consumption evidence. Shape tests do not replace real lifecycle/Bus-cycle execution checks in their owning implementation cards.

## Planned 0.9 materialization

RunConfiguration is the Python type represented by schema key RunConfig. vocab_version is exactly "0.9"; lifecycle schema version is 2. The implementing card creates process/signals/0.9.json and 0.9-lifecycle.schema.json, packages the same self-contained schema at src/substrate/event/lifecycle-v2.schema.json, and changes current.json to 0.9.json only with actual implementation lock metadata. Preserve 0.8 and all historical evidence. Rebase candidate payload_schema references to 0.9-lifecycle.schema.json and source/rationale paths to their final location; never copy candidate status/null lock into a claimed locked artifact or retain stale relative paths. No such production mutation occurred during planning.

## Event storage representation boundaries

Decoding additionally re-encodes the parsed seven fields canonically and requires exact byte equality, including the terminating newline. A checksum-valid encoding with noncanonical bytes is invalid event data, not an incomplete final write eligible for truncation.

To distinguish application data from storage references, payload encoding forces blob storage whenever application canonical JSON has exactly the root keys {$blob, bytes}, regardless of the configured size threshold. This includes valid-looking and malformed-looking marker values. Reading resolves exactly one outer storage reference; the decoded application data is not recursively interpreted as another reference. This encoding rule applies to newly written history and is not asserted retroactively for historical bytes.
