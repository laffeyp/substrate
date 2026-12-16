# Core Substrate refactor — final-form specification, edition 1

2026-12-14. **CORRECTNESS REVIEW COMPLETE; READY FOR IMPLEMENTATION; NOT IMPLEMENTED.** This complete edition governs the accompanying BREAKDOWN, final-state-r1 and implementation-r1. Research r10 explains intent; this document specifies the target. The same artifact structure as the completed paired refactor is used. Its old architecture is not carried forward.

## 1. Scope and fixed decisions

The system is already defined and works. Refactor its software form to express the actual computation directly. Target correctness is independent of downstream compatibility. Core means Event, Bus and history, Producer, View, Predicate, Trigger, Route/Slot, TerminationPolicy, Topology, Runtime and their shared domain contracts. Core exports, tests and verification are included. Concrete examples/topologies, models/tools, CLI, conformance consumers and Substrate UI are excluded. Their eventual adaptation follows core completion; no compatibility shims constrain or obscure this target.

Topology explicitly composes its actual components, including Bus. Record persistence/read access is under Bus, not a ninth peer primitive. Runtime.run(topology) runs those components. Delete Registration, Registrable, all *Reg records, to_registration, Fragment/as_fragment/namespaced, raw/typed context duplication, registration-only factories and lowering, the independent Firing/RunTerminator/ProducerSupervisor semantic owners, and the Embedded/EmbeddedSubstrate wrapper stack. No replacement compiled/prepared topology. Protocols describe existing instances; they never allocate replacements.

Every execution builder receives the original kit AGENTS.md and one self-contained card. No inherited planning transcript. Supervisor owns documents, global ledgers, sequencing and integration. Small builders handle mechanical moves; standard builders handle behavioral/type changes. Adjust model size based on actual performance. No implementation starts while exact contracts or integrated correctness review are unresolved.

## 2. Target architecture and dependency rule

`src/substrate/{event,bus,producer,view,predicate,trigger,route,termination,topology,runtime,errors}/` are the conceptual homes. Each principal class lives in a correspondingly named file. No generic definition.py or shared contracts.py. Record files become `bus/history/`; projection readers remain grouped underneath history/projections. The exact files are in final-state-r1/TREE.md and FILE-STATE.tsv, not inferred from this summary.

- Event owns immutable ordered facts, schema subscriptions, wire envelope shape and lifecycle schemas.
- Producer owns invocation behavior: body execution, budgets, output submission and producer lifecycle facts.
- View owns projection state and update/value behavior.
- Predicate owns its typed condition; Trigger owns subscription, firing policy, input resolution, cooldown and quarantine state.
- Route owns transformation into its actual Slot; Slot owns staged value.
- TerminationPolicy owns decisions and selection of affected invocations. Bus records consequences and owns authoritative semantic status/outcome.
- Topology owns composition identity, exclusive execution lease and lifecycle orchestration over its actual parts. Bus owns admission, sequence/cycle, invocation scheduling queue, history and counters.
- Runtime owns only asyncio task handles, delivery of selected cancellation requests, waiting/draining, execution timing and guaranteed cleanup. It does not inspect event kinds, look up producers, call user bodies or forward their payloads.

Type-only cycles between actual collaborating components are allowed under TYPE_CHECKING. Runtime implementation is not imported at runtime by component modules, except producer/nested.py may lazily import Runtime inside its nested body to run the explicitly separate inner topology; Topology.drive receives the actual Runtime via a type-only annotation. Runtime has no registration knowledge. Core has no imports of examples, adapters, concrete topologies, CLI or UI.

## 3. Exact authoring interfaces

Names below are target API, not suggestions. Keyword-only constructors are used except where explicitly shown. Public names are exported from their concept packages and package root. Collection order is stable tuple order. Component membership uses identity, never structural equality.

```python
Event[Payload]  # frozen dataclass: seq, kind, schema, producer, t, payload
ProducerRef    # frozen payload: kind, instance, parent
Subscription[Payload](schemas: tuple[type[Payload], ...], *,
                      producer_names: frozenset[str] = frozenset())
Subscription.select(event: Event[object]) -> Event[Payload] | None

Producer[Input, Output: Struct](
    *, name: str, emits: tuple[type[Output], ...],
    seal_input: Callable[[Input], Input],
    body: Body[Input, Output] | None = None,
    create_body: Callable[[], Body[Input, Output]] | None = None,
    budget: Budget | None = None, deterministic: bool = False,
    author_version: str | None = None, schema_version: int = 1)
# Exactly one of body/create_body is required. Body accepts Input positionally
# and returns AsyncIterator[Output]. create_body is real per-execution state creation.
Producer.invocation(input: Input, *, instance: str, parent: str | None)
    -> ProducerInvocation[Input, Output]

View[Payload, Value](
    *, name: str, subscription: Subscription[Payload],
    initial_value: Callable[[], Value],
    reduce: Callable[[Value, Event[Payload]], Value],
    deterministic: bool = True)
View.update(event: Event[object]) -> None
View.value -> Value  # property; no name lookup or decode

Predicate[Payload](*, name: str,
    test: Callable[[TriggerContext[Payload]], bool])
Predicate.evaluate(context: TriggerContext[Payload]) -> bool

Slot[Value](*, name: str, validate: Callable[[object], Value])
Slot.stage(value: Value) -> None
Slot.read() -> Value | Missing
# Missing is a singleton sentinel distinct from a staged None.

Route[Payload, Value](*, name: str, subscription: Subscription[Payload],
    slot: Slot[Value], transform: Callable[[TriggerContext[Payload]], Value])
Route.stage(event: Event[object]) -> None

Trigger[Payload, Input, Output: Struct](*, name: str,
    subscription: Subscription[Payload], predicate: Predicate[Payload],
    producer: Producer[Input, Output],
    build_input: Callable[[TriggerContext[Payload]], Input],
    policy: FiringPolicy, cooldown: Cooldown = Logical(0))
Trigger.evaluate(event: Event[object]) -> ProducerInvocation[Input, Output] | None

Initial[Input, Output: Struct](producer: Producer[Input, Output], input: Input)
TerminationPolicy(name, fn, resume_condition=None, finalisation=None,
                  *, members=(), resumable=True)
```

Output bounds require actual frozen msgspec.Struct payload schemas at validation, as today. Event uses a frozen generic dataclass in memory; envelope encoding explicitly converts its fields to the existing wire shape. Generic envelopes are covariant where fields are immutable. ProducerRef/BlobRef/lifecycle wire Structs retain their data fields. Plain names replace ambiguous derived/name/key/namespace identity schemes in the core constructor; stable identity is explicitly supplied. Wire names remain the provided strings and event schema identity uses existing kind/schema conventions.

Subscriptions contain schema types and optionally producer names. A match requires a permitted schema and, when producer_names is nonempty, the matching producer kind/instance. Schema-only subscriptions observe that schema from any producer. Preserve current union-by-kind-or-producer subscription behavior for low-level history filters as `Subscription.matches_identity`; do not silently use that broader filter to assert a narrowed payload type. Callback dispatch always selects the actual payload by checked isinstance and returns the same Event instance. A single internal cast justified by this check is permitted. Multi-schema callbacks use explicit unions; never decode all events as the first schema.

One `TriggerContext[Payload]` contains `event: Event[Payload]` and an active-cycle token. `context.view(view)` returns the actual View.value; `context.slot(slot)` returns Slot.read. Context verifies identity membership in the bound topology and that its cycle token is still active. Access after callback scope raises ExpiredContextError. Callbacks are synchronous and no await is allowed inside a cycle; thus all accesses see the as-of-N snapshot. There is no raw context, decoder-on-read or callback lowering.

Heterogeneous collections use non-generic behavior Protocols **implemented by the same objects**: ProducerComponent metadata/bind/begin_execution; ViewComponent update/begin_execution; PredicateComponent name/bind/begin_execution; TriggerComponent evaluate/begin_execution; RouteComponent stage/begin_execution; SlotComponent begin_execution. All include the common bind/lifecycle/read-only identity properties; full signatures and relationship accessors are in final-state-r1/API.py.txt, embedded by relevant section in cards. These protocols live beside the actual concept classes. Invocation is the protocol `instance`, `producer_reference`, `async execute()`, `request_cancellation(reason)` and `cancel_before_start(reason)` implemented by ProducerInvocation. It describes actual sealed scheduled work, not a parallel Producer definition. No Any in public authoring signatures. Payload serialization uses explicit canonical-value types and checked schema decoding at boundaries.

## 4. Complete Topology and builder

```python
Bus(*, record_root: Path, persistent: bool = False,
    fsync: FsyncPolicy = Interval(100), admission: int = 1024,
    predicate_budget_us: int = BUDGET_US, hysteresis: int = HYSTERESIS_K,
    poll_seconds: float = 0.01, diagnostics: bool = False)

Topology(*, bus: Bus, events: tuple[type[Struct], ...],
    producers: tuple[ProducerComponent, ...], views: tuple[ViewComponent, ...],
    predicates: tuple[PredicateComponent, ...], slots: tuple[SlotComponent, ...],
    triggers: tuple[TriggerComponent, ...], routes: tuple[RouteComponent, ...],
    initial: tuple[InitialWork, ...], termination: TerminationPolicy,
    external: tuple[type[Struct], ...] = (), baseline: Mapping[str, CanonicalValue] = {})

TopologyBuilder(*, bus: Bus, termination: TerminationPolicy)
# add_event/add_producer/add_view/add_predicate/add_slot/add_trigger/add_route/
# add_initial/add_external return the identical supplied object, preserving type.
# set_baseline returns Self. build returns the exact Topology class above.

Runtime()
async Runtime.run(topology: Topology, *, name: str | None = None) -> RunResult
async Runtime.resume(topology: Topology, *, event: Struct) -> RunResult
```

`initial` is required and nonempty for a fresh executable topology. Constructor validates duplicate names/schema names, event membership, identities of referenced producer/predicate/slot, subscriptions and explicit external schemas; routes may observe declared external events. All primitive instances and Bus bind to this Topology without copying. Reusing a mutable component in another Topology is rejected. Each component exposes its actual `bus`/topology relationship after binding. No IO or create_body/initial_value callbacks run during mere construction.

Topology explicitly stores every listed field. Runtime receives exactly that object. Bus stores a reference to its actual Topology to traverse views/routes/triggers, not copied registration lists. History is `topology.bus.history`, a Bus-owned persistence object configured at Bus construction, opening resources on activation. Record root is accessed explicitly through that relationship; remove CURRENT_RUNTIME/current_record_root.

Topology methods are `validate`, `acquire_execution`, `begin_execution`, `resume_execution`, `drive`, `activate_scheduled`, `request_cancellation`, `inject_event`, `finish_execution`, `release_execution`. Constructor calls validate/bind only. `drive(runtime)` awaits Bus admission, runs a complete cycle/control cascade, applies the recorded policy observations, and only then activates permitted scheduled invocations through Runtime.spawn. No await occurs between those steps. Runtime calls acquire/begin or resume/drive/finish/release in try/finally. Bus has no Runtime back-reference.

## 5. State and execution contracts

The same Topology and component instances may be run again with a fresh Runtime. Exclusive topology/component lease prevents concurrent execution/reentrant reset. Acquiring it precedes state callbacks and resource opening. Each fresh execution resets Bus queues/counters/outcome, View values from initial_value, Slots to Missing, Trigger fired/seen/cooldown/quarantine state and Producer invocation maps. A new empty history starts at sequence zero; run on a completed history starts a linked new run with next sequence max+1 and fresh projections/state. A paused history requires resume; incomplete/unrecoverable history rejects run with an explicit history error. Never truncate history or reset sequence over retained frames. create_body executes exactly once per execution; that callable is shared across the Producer's invocations in that execution. A plain body is explicitly a stateless/shared callable contract. No topology/component clones.

Bus exposes read-only history/topology/phase/resource_state/run_id/last_event/final_event/finalisation_payload/counts/inflight/started_total/ended_total/scheduled_pending properties. Topology explicitly stores external and baseline as well as its other constructor fields. RunResult is a frozen dataclass with the canonical constructor in API.py.txt. All domain errors derive from SubstrateError, retaining the common catch boundary; specific ValueError/RuntimeError mixins are additional. Bus owns `phase`, `run_id`, `last_event`, `final_event`, `finalisation_payload`, counts, pending invocations and control FIFO. Runtime owns only task handles and elapsed/active mechanics. ProducerInvocation owns its sealed input, instance/parent identity, begun/completed flags, output counts and cancellation reason. ProducerInvocation.execute body flow submits its outputs directly through its bound Bus; Runtime.spawn never consumes or forwards outputs.

Fresh startup records RunStarted then initial TriggerFired/InputBuildFailed with input/hash/provenance, scheduling only successful initials; no task starts until bootstrap cycles finish and status permits. `ProducerInvocation.execute` records Started, enforces caps, iterates the body, submits output, and records exactly one Completed/Failed/Cancelled while Bus accepts lifecycle consequences. Host cleanup after closing updates invocation completion but writes no post-terminal lifecycle frame. Cancelling before task entry calls the invocation's cancel_before_start to emit Started+Cancelled exactly once. Task bookkeeping in Runtime only delivers cancellation and notifies that invocation operation; it builds no event payloads.

Event caps count yielded schema class names before submission. Budget timeout is distinguished from body-raised TimeoutError; only expiration of its own timeout becomes budget_exceeded. Explicit failure events preserve relevant producer/parent/reason fields. Producer.seal_input is the explicit typed input-copy operation, called once per invocation before recording/scheduling. Accepted input shapes remain None/scalars, lists/tuples, sets/frozensets, string-key mappings and frozen msgspec.Struct/BlobRef; resources remain in construction closures. Check both original and sealed input with existing check_input/canonical validation, require canonical byte equality and reject shared mutable containers recursively. The sealed input is a private copy, not necessarily recursively immutable (the existing producer may mutate its own private copy). Hash/store those canonical bytes and pass that same sealed typed input to the body. Reject unsupported values with InputTypeError. No universal arbitrary-object copy promise and no producer registry.

The cycle remains validate/resolve → sequence+append → update Views → stage Routes → evaluate Predicates/Triggers → FIFO generated control drain. All user projection/route/predicate/input callbacks are synchronous. Reentrant submission during cycle raises. Match/event ordering is declared order. New tasks start only after cycles/control drain and only while phase permits. Subscriptions index actual references, not substitute component records.

### Explicit correctness corrections included in this refactor

These are named corrections, not unstated preservation of defects:

- C1: mixed-event callbacks dispatch actual validated payload types; remove first-schema decoding. Route follows the same rule.
- C2: fatal failure prevents initial or triggered work from starting; failure outranks pause/finalise requests.
- C3: one Bus terminal-recording operation maintains final_event/counts/outcome consistently. Fatal paths append a terminal frame without user reactions; normal policy finalisation records its control facts, then prohibits further producer activation. Fsync failure does not manufacture a successful terminal frame.
- C4: termination sees every processed event in its sequence order, not only the last cascade event. After a top-level cycle/cascade, Bus provides its immutable ordered processed-event batch; policy consults each event with its captured TerminationContext counters/quiescence. Each captured context contains inflight, scheduled_pending and immutable counts at that event; quiescent is false on event observations. At the boundary, process observations in sequence order before spawning any new task. CANCEL_OTHERS is non-stopping, selects active/pending victims excluding the event subject and applies idempotent flat cancellation in observation order; later observations continue. First pause/finalise decision stops observation consultation; after each policy-generated recording operation recheck FAILED before assigning a lesser outcome. Cancellation selects actual active and pending invocation identities at that boundary; pending cancellation emits the same Started/Cancelled pair without executing its body. Admission idle quiescence requires zero pending and zero inflight. Cancellation decisions are applied at that boundary. Exclude all policy-generated consequence frames and their generated cascade from further policy consultation. While recording a stop decision, Views and Routes may observe its frames but Trigger scheduling is suppressed; pending work is discarded/cancelled with no activation. Failure during those reactions immediately aborts normal finalisation and cannot be overwritten. Startup/resume use the same boundary. This fixes finalise_on being hidden by InjectionApplied/TriggerFired.
- C5: external live input rejects inactive/closed Bus; external admission validates topology membership/schema/reserved namespace. It is not mislabeled Lifecycle.

Bounded existing behavior retained and documented, not claimed as fully general: WallClock remains a replay-ceiling flag in current behavior; no new timer scheduler is introduced here. Idle quiescence uses no live invocations/admission/control/scheduled work and the existing two-poll stuck guard. Full wall-clock timer behavior is outside this refactor; no claim that it is implemented. Close admission and prohibit activation before cleanup; cancel/join all Runtime tasks (including producers blocked on admission), then close history/sidecars, and only then release all leases in an outer finally. Cleanup cancellation after terminal closure is host cleanup; lifecycle writes are refused after closure rather than silently enqueued forever.

Resume follows the actual existing contract: lock/recover history; fold all historical events into fresh actual Views; restore global sequence and latest run counters/identity; start a new run linked by previous_run_id only after prior finalisation; append supplied external event; do not rerun initials. Slots, trigger policy bookkeeping and process-local invocations reset, matching existing process restart behavior. No claim of restoring tasks or all computation state. A paused same-process call still uses the same explicit reset/restore contract, not accidental leftover memory.

### Exact common methods and policy context

Every actual component has read-only `name`, `topology`, `bus`, `bind(topology: Topology) -> None`, and `begin_execution() -> None`; repeated binding to the same topology is harmless, different owner raises ComponentOwnershipError. View.value before begin_execution raises InactiveComponentError; no constructor callback side effects. Bus has bind and lifecycle methods; its name is `bus`. Predicate begin_execution has no mutable state unless explicitly associated with its Trigger.

`Invocation` exposes read-only `instance: str`, `producer_reference: ProducerRef`, `async execute() -> None`, `request_cancellation(reason: CancellationReason) -> None` and `cancel_before_start(reason: CancellationReason) -> None`. Topology installs the reason through request_cancellation before Runtime.cancel for active work; pending work uses cancel_before_start. Both are idempotent and live on the actual invocation, never Runtime private metadata. CancellationReason is a frozen value (cause, caller); cancellation facts are synchronously enqueued through Bus.enqueue_control_event outside a cycle, with an idempotent begun/terminal guard. `InitialWork.prepare() -> Invocation | None` validates/seals its typed input, creates identity, emits initial TriggerFired or InputBuildFailed through its bound Bus and returns the actual invocation. Topology queues it only if phase remains RUNNING after that cycle.

Runtime exact host methods: `spawn(instance: str, execution: Coroutine[object, object, None], on_cancel_before_start: Callable[[], None]) -> None`, `cancel(instance: str) -> bool`, `async join() -> None`, `async cancel_all() -> None`. They manage handles/callback delivery only. Coroutine annotations may use Coroutine[Any, Any, None] only if checker requires it at asyncio boundary, documented and confined there; authoring contracts remain checked. Runtime is single-use; reusing components uses a fresh Runtime.

`TerminationContext` is frozen: event: Event[object] | None; quiescent: bool; running: int; scheduled_pending: int; started/completed: int; kind_counts: Mapping[str,int] copied at observation; `counts(kind: str) -> int` queries that immutable copy. TerminationPolicy.fn: Callable[[TerminationContext], Decision]; finalisation: Callable[[TerminationContext], CanonicalValue] | None. `decide(context) -> Decision`, `finalisation_payload(context) -> CanonicalValue | None`, `select_cancellations(event, invocations) -> tuple[Invocation,...]` own policy behavior; Bus applies the resulting status/events. Bus semantic phase is RUNNING/PAUSED/FINALISED/FAILED; separate resource state is INACTIVE/ACTIVE/CLOSING/CLOSED.

Partial activation failures (body/value factory, lock, recovery, history open) propagate a contextual exception if no RunStarted was recorded. Always close whatever opened and release every acquired lease, including callbacks that fail halfway. Once RunStarted exists, failure uses Bus.fail and returns failed RunResult unless persistence itself failed; FsyncError propagates without manufacturing a terminal record. `finish_execution` is idempotent and tolerates partial initialization.

## 6. Bus methods and history

Bus public operations: `bind`, `begin_execution`, `resume_execution`, `submit_emission`, `inject_event`, `next_admission`, `process_event`, `append_event`, `enqueue_control_event`, `stage_routes`, `evaluate_triggers`, `schedule`, `take_scheduled`, `consult_termination`, `finish`, `fail`, `close`, `append_at_rest`. Admission entries accurately distinguish producer output, external input and lifecycle control. ExternalInput is defined once in bus/admission.py; delete old ExternalEvent validation-wrapper class and put its validation operations on Bus admission. bus/external_input.py contains only offline append helpers, no second ExternalInput. Event payload decoding occurs once at admission/replay using the actual schema catalog. Views and callbacks read the typed event without another conversion.

BusHistory owns root, RecordWriter, lock, manifests/blobs/read/recovery operations; `open`, `append`, `put_blob`, `read`, `close` implement persistence. It is instantiated inside the actual Bus and is not another Topology constructor primitive. Pure framing/encoding/blob/index code is moved under bus/history without conceptual changes. Record remains a read interface to saved history. Serialized TopologyManifest is observation data, never executable registration.

Offline append is exposed only through the actual Bus's `append_at_rest(event)` and its history. Preserve the present recorded-input/pause-marker behavior and explicit fact that no live Views/Routes/Triggers execute until resume; it is not replayed as a new historical trigger cycle. It rejects a running locked Bus. Delete standalone Runtime external_event/append authority. Source-dependent live admission uses the topology schema catalog; offline decode validates against that same catalog.

## 7. Actual component behavior, recipes and composition

Trigger.evaluate owns predicate quarantine, firing policy/cooldown state, input sealing and invocation creation. Policy state lives on Trigger, not ordinal-index maps on a separate Firing. Policies retain Once/PerEvent/PerKey/WhileTrue behavior; PerKey canonicalizes the key before dedup. Route.stage owns slot mutation and InjectionApplied/InputBuildFailed records. View.update owns actual projection; recipes construct this class directly (kind_buffer/count/latest/producer_buffer), not handles around different projection classes.

Predicate recipes return actual Predicate objects with explicit names. `group_by` and `count_at_least` implement the useful Join behavior using typed View values; delete Join and raw/typed API pairs. completed reads the typed lifecycle event producer reference, fixing the current untyped envelope/payload confusion. Slot.stage calls its supplied typed validator (object -> Value) and stores the validated value; nullable/container schemas therefore require no impossible type[union] descriptor. Reads return the stored value without decoding; Missing and staged None remain distinct.

Nested execution is `nested_topology[Input, Inner: Struct, Output: Struct](*, name: str, make_topology: Callable[[Input], Topology], subscription: Subscription[Inner], transform: Callable[[Event[Inner]], Output], emits: tuple[type[Output], ...], seal_input: Callable[[Input], Input], poll_seconds: float = 0.005) -> Producer[Input, Output]`. It returns a normal Producer. make_topology supplies a fresh inner topology with its actual Bus/record_root; subscription and transform explicitly type the exported schemas. There is no EmbeddedInput/InnerRootRequired or export-map wrapper; provenance comes from the actual inner Bus identity/history. Only this implementation may lazily import Runtime, inside its ordinary producer body. It starts the inner Runtime task, polls inner Bus history using the inner schema catalog, selects the actual typed events, transforms and yields them. Finally it cancels/joins the inner task if needed; failed inner outcome raises NestedRunFailed carrying inner_run_id/root. The function constructs/runs the inner topology through a supplied factory (fresh instances/Bus), follows its history and yields export payloads as normal Producer outputs. Keep the existing distinct-inner-Bus/record, failure provenance and outer backpressure-at-export semantics. Delete Embedded, EmbeddedSubstrate, EmbeddedShape and their registration detection. This is genuine nested execution, not flattening two independent Buses or introducing Fragment. No namespace-cloning feature in target.

## 8. Validation, scope boundaries and acceptance

Core tests use local synthetic computations directly assembled from these components, no example/session imports. Existing core assertions are ported to direct constructors; data fixtures stay byte-identical except separately justified defect expectations. Legacy consumer tests are not rewritten in this phase and their failure cannot veto the target. Core acceptance is not claimed as whole-project/CI acceptance. No merge/release or weakening global gates is authorized here.

Gate commands and finite file scopes are in cards and CHECKPOINTS. The complete canonical signature inventory is final-state-r1/API.py.txt and TARGET-SYMBOLS.tsv; handwritten summaries never override it. Positive/negative mypy probes already demonstrate direct heterogeneous objects, typed union event selection, View/Slot values and reset of identical objects. They are feasibility evidence, not a production implementation. Exact production protocols/signatures are this document's contract; tests must check the extended behavior too.

Final target audit verifies: every core source and top-level symbol accounted for; exact target files; no obsolete representations/imports; no components rebuilt by Runtime; actual identity references; direct Bus emission; typed values; explicit persisted-history ownership; exclusive/repeated execution; one observable append cycle; named C1–C5 regression checks; clean core type/import gates. Out-of-scope files remain unchanged and downstream adaptation begins only after this core closes.

Companion artifacts: [tree](final-state-r1/TREE.md), [file ledger](final-state-r1/FILE-STATE.tsv), [symbol ledger](final-state-r1/SYMBOL-MOVES.tsv), [breakdown](BREAKDOWN-2026-12-14-core-substrate-refactor-r1.md), [execution cards](implementation-r1/cards). Resource/history tables explicitly state no whole-commit rollback is selected. Restore behavior from current code where real, not historic architecture by revert.
