# Core Substrate grammar — candidate r1

2026-12-14. An integrated K2 grammar of the corrected core model. **Candidate, not locked.** This document does not change a production vocabulary, wire schema, source file or implementation card. It is not a conversion of the old vocabulary into a new JSON shape, and it does not certify that the existing refactor plan is ready to execute.

Substrate composes typed streaming computations through an ordered Bus. A **Topology is the complete composition**, including that Bus and the actual Producers, Views, Predicates, Triggers, Routes and TerminationPolicy and their relationships. Events carry the computation between these pieces. The Bus owns its history and its saved representation. **`Runtime.run(topology)` executes that object.** Every application input, including human or external input, enters as an actual Producer emission. These sentences constrain the grammar below, rather than being introductory aspirations.

## Sources, precedence and notation

Paths below are relative to this document. Section citations identify the relevant passages; the dated user decisions are distinguished by their quoted subject because several share a date.

| Ref | Source and role |
|---|---|
| U | [BLACKBOARD](../../../../../BLACKBOARD.md), 2026-12-14 user decisions: complete Topology including Bus; explicit class and builder construction; Runtime executes rather than constructs; remove Registration; recover operations into actual pieces; remove Fragment; core correctness alone; refactor established computation; saved history belongs to Bus; human input is a Producer. These override contradictory older documents. |
| K | [Kernel v17](../../../../../../docs/specs/kernel_spec/v17.md), “The load-bearing commitment,” “The bus,” “The primitives,” “Substrate composes with itself,” “Replay,” and “Decisions made.” Substantial source for the computation; its ninth-piece claim is superseded by U. |
| T | [Technical draft 6](../../../../../../docs/specs/technical_spec/draft6.md), §§3.4, 5.2, 6.1–6.3, 7–10, 16. Source for envelope, cycle and failure details; its incomplete Topology/Fragment API is superseded by U. |
| R | [Integrated research r10](../../../research-and-design-rationale/RESEARCH-2026-12-14-core-type-system-r10.md), §§2–5. Corrected composition and operation ownership; its discussion of external admission is further constrained by the later Producer-input decision. |
| A | [Latest-spec/code assessment](../../../research-and-design-rationale/RESEARCH-2026-12-14-model-code-correspondence-r1.md), “Evidence and implications” and “The input correction and current plan.” Names the verified contradictions rather than silently treating all latest specs as consistent. |
| F | [Prior target edition 1](../FINAL-2026-12-14-core-substrate-refactor-r1.md), §5 state and execution contracts and §6 Runtime. Its explicit exclusive component lease, reuse/reset and single-use Runtime decisions remain usable; its ExternalInput API is superseded. |
| C | [Lifecycle structures](../../../../../../src/substrate/runtime/lifecycle_events.py), [kind constants](../../../../../../src/substrate/_support/kinds.py), [payload resolution](../../../../../../src/substrate/runtime/payload_resolution.py), [Bus](../../../../../../src/substrate/bus.py), [record writer](../../../../../../src/substrate/record/record_writer.py). Read as observed implementation evidence, not as an authority to preserve its representation. |
| G | [K2 grammar](../../../../../../../sdd-kit-k2-beta/reference/grammar.md), [Vocabulary Session](../../../../../../../sdd-kit-k2-beta/procedures/vocabulary-session.md), and [AGENTS](../../../../../../../sdd-kit-k2-beta/AGENTS.md). Eleven layers, statuses, correlation, relations and proposal taxonomy. |

**Entry status:** unless explicitly labelled otherwise, entries below are `required` candidate requirements derived from U/K/T. `observed` means inspected code does it, without endorsing it. `decided` labels a representational choice made in this candidate. `open` means a concrete choice is still needed; it is not a synonym for the existing computation being undefined. Sources apply to all rows in the paragraph/table they introduce unless a row narrows them.

**Notation is not a wire format.** `Producer[I, O]`, `View[E, S]`, tuples and arrows describe type relationships and operations; they are not promised Python signatures or new runtime tags. The twelve established reserved wire kinds retain `substrate.PascalCase`. K2's uppercase tag convention must not cause extra emissions or rename the runtime vocabulary. The accompanying machine-readable candidate preserves these wire names under an explicit project convention. This candidate does not claim checker conformance or change a checker.

## Layer 0 — ontology and explicit composition

The eight named computational pieces are Producer, Event, Bus, View, Predicate, Trigger, Route and TerminationPolicy. Topology is their composition, not a ninth execution primitive. Not every piece is a mutable entity: Event is a fact/value, and a Predicate may be a stateless callable. K2's entity inventory must not force fabricated lifecycle events for passive values. Sources: U; K “The primitives”; R §2.

| Concept | Meaning and owned responsibility | Relationships / state |
|---|---|---|
| Topology | Complete, executable composition of actual pieces before Runtime starts. | Contains the Bus, Producers, Views, Predicates, Triggers, Routes, termination policy and initial invocations; declares event schemas and their relationships. Ordered collections preserve declared evaluation order. |
| Producer[I, O] | Computation receiving sealed typed input I and streaming values of declared output schema O to its Bus. | Declares input/output contract and invocation behavior. Each invocation has identity, sealed input and lifecycle. Human streams, sensors, files and remote services use this same concept. |
| Event[E] | Immutable typed fact after Bus acceptance, carrying E plus ordering/provenance metadata. | Belongs to a Bus history and run; references its emitting Producer invocation for application facts. A pending emission is not yet a sequenced Event. |
| Bus | Sole coordination and append authority for its Topology: bounded admission, total order, append/reaction cycle, history and persistence. | References the actual reacting Views/Routes/Triggers/policy; owns admission and control queues, sequence and saved-history relationship. Indexes accelerate access to those same pieces. |
| View[E, S] | Deterministic incremental projection of subscribed Events into state S. | Owns update behavior and value; Bus updates it synchronously. The supplied component is not an inert handle for a second authoritative projection. |
| Predicate[E] | Cheap deterministic condition over an applicable Event and projected/staged state. | Has explicit subscriptions and evaluation budget; quarantine is state of its evaluation eligibility. Expensive judgment is a Producer. |
| Trigger[E, I] | Connects a Predicate, firing policy and input builder to the actual Producer[I, O] it starts. | Owns firing eligibility, input resolution/sealing and invocation selection; depends on the as-of-N state. A name serializes this relationship but does not replace it in memory. |
| Route[E, M] | Transforms a matching Event into a typed staged message M for future invocation input. | Holds its actual Slot[M] relationship; never mutates an already-started Producer's input. Push staging and explicit pull access follow K. |
| TerminationPolicy | Interprets lifecycle, designated application facts and quiescence into continuation/cancellation/pause/finalisation. | Explicitly scoped to run or Producer; per-Producer decisions precede aggregate per-run decision. Policy behavior belongs here; Bus carries its recorded consequences. |
| Runtime | Execution facility for the supplied Topology. | Owns task/resource execution facilities; executes component operations without constructing another computation or owning displaced Trigger/Route/Bus behavior. |
| Run | A situated execution of a Topology, with a run identity and outcome. | Frames Events, invocation identities and replay baseline; distinct from saved bytes. |
| Producer invocation / ProducerRef | A running or historical instance of a Producer, identified within a Run. | Ref contains kind, instance, parent; initial invocation provenance roots at RunStarted, triggered invocation at TriggerFired. Cross-run identity includes run identity. |
| Slot[M] | Typed staged-input location used by Routes and input builders. | Supporting component relation/state, not an additional execution primitive. |
| FiringPolicy / Cooldown / Subscription | Values defining eligibility, timing and event selection. | Once, PerEvent, PerKey, WhileTrue; logical or explicit wall-clock cooldown. Not autonomous event speakers. |
| Schema / BlobRef / topology manifest | Boundary and storage values describing typed Events, externalized bytes or recorded composition. | A manifest is a serialized observation of Topology, not a second executable Topology. |
| Saved history / Record reader | Persisted view of the Bus and a reader of it. | Under Bus/history ownership; segments, manifest, blobs and diagnostic sidecars are storage facilities, not peer topology primitives. |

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
  initial: (actual Producer[I, O], sealed I)*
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

## Layer 2 — typed payload and data boundaries

**Event envelope (required):** `seq: nonnegative int`, `kind: declared kind`, `schema: kind@version`, `producer: ProducerRef|null`, `t: float`, `payload: declared typed value or BlobRef`; saved framing adds CRC. `ProducerRef = {kind: str, instance: str, parent: str|null}`. Application Events have a real non-null emitting ProducerRef. Kernel lifecycle Events have null envelope producer and carry subject identity in the appropriate payload. Sequence, not timestamp, establishes order. Source: T §3.4; K Producer/Event; U input correction.

`CanonicalValue` below means a value representable under the project's canonical encoding rules; it does not mean arbitrary Python objects. `?` means absent allowed, not automatically nullable. The following table is **observed** from C lifecycle structures, retained as evidence of established payload meaning. It is not a claim that every legacy field is a final candidate wire-schema decision. Required semantic constraints immediately follow it.

| Payload | Required fields | Optional fields |
|---|---|---|
| RunStarted | run_id: str; topology: typed manifest; baseline, config: CanonicalValue | name, previous_run_id: str |
| TriggerFired | trigger_id: str; firing_key: CanonicalValue; factory, instance, input_sha256: str | resolved_input: CanonicalValue; input_blob: BlobRef |
| InputBuildFailed | firing_key: CanonicalValue; error: str | trigger_id, route_id: str |
| ProducerStarted / ProducerCompleted | producer: ProducerRef | none |
| ProducerEmittedInvalidEvent | producer: ProducerRef; reason: {unknown_kind, schema_violation, non_canonical_value}; raw_payload: CanonicalValue | at_path: str |
| ProducerFailed | producer: ProducerRef; error: str | inner_run_id: str; budget_exceeded: CanonicalValue |
| ProducerCancelled | producer: ProducerRef | cause, caller: str |
| InjectionApplied | route_id, target_input_slot, message_sha256: str | none |
| PredicateQuarantined | predicate_id, trigger_id, reason: str; measured_us: float; k: int | error: str |
| TerminationMatched | policy, decision: str | resume_condition: CanonicalValue |
| RunFinalised | no unconditionally required field in observed Struct | reason: {view_failure, kernel_error, stuck_quiescent}; view, error, policy, finalisation_payload_dropped: str; seq: int; finalisation_payload: CanonicalValue |

**Required refinements:** exactly one Trigger/Route identifier locates InputBuildFailed; no invocation selected by a failed Trigger input build starts. A failed Route transform stages no contribution but does not suppress an independent eligible Trigger. TriggerFired carries exactly one inline-input or blob-input representation, including legitimate inline null, and its hash identifies canonical resolved input. Its `factory` names the selected Producer kind on disk; it does not require an in-memory factory indirection. Subject ProducerRefs resolve within the enclosing Run. Predicate quarantine distinguishes exception and budget causes, with exception text or measured budget evidence respectively. A summary must have enough outcome evidence to identify what boundary happened; a normal RunFinalised may have an empty payload when preceding TerminationMatched and the run sequence establish its outcome. The evidence requirement applies to the correlated sequence, not a new mandatory terminal field (C run_finalisation.finalisation_payloads; runtime/terminator). Sources: T §§6.2–6.3, 7,9; K lifecycle/replay; C.

The policy decision domain is `{cancel-others, let-finish, finalise-run, pause-await-input, continue}` (K TerminationPolicy). The serialization/emission rules for each decision, and the complete typed shapes of resume_condition, baseline/config, budget_exceeded and final outcomes require the bounded reconciliation P3 below. They are not guessed enums. Existing permissive code types are observed gaps, not automatically required schemas.

Application Producers declare `I` and every member of `O`; Trigger input resolution returns I; a Route returning M targets Slot[M]; a View consuming E exposes S directly. A multi-kind Trigger selects by the actual event kind/schema, never by the first entry of a union. Runtime validation occurs at Producer-to-Bus submission; the Bus remains the mandatory authority even if the emitting adapter also validates. Invalid emissions are recorded in their diagnostic wrapper and cannot bypass the schema by entering the control queue. Sources: U; K admission; R §5.

## Layer 3 — situated execution and boundaries

RunStarted opens each Run and is its first event. Its run_id, manifest, baseline and effective configuration identify the interpretation of subsequent Events. A Producer invocation is nested inside that Run; ProducerStarted opens its observable lifecycle and one of Completed/Failed/Cancelled closes it on a healthy completed trace. A paused Run is not a finalised Run. TerminationMatched with pause-await-input is a nonterminal boundary with a stated resume condition. Re-entry preserves the recorded history and reconstructed computation state. Pending transport input is not Bus history. On resume an actual designated Producer consumes that source and emits under its declared schema and provenance. Buffering transport input outside execution does not invent an application Event; the next API plan specifies the concrete interface (P1). Sources: K termination/replay; T §7; A input correction.

An inner Topology has its own Run and Bus. Export is a Producer emission in the outer Run, not shared sequence identity. Correlation therefore includes the relevant run identity; an instance string alone cannot join two Runs. A failed medium may leave a Run without RunFinalised: report incomplete/torn history, not a fabricated terminal. Sources: K composition/persistence; T §5.2.

## Layer 4 — temporal grammar and the complete append cycle

The following order is required for each admitted emission. **Correlation: Bus identity + Run identity + assigned seq N.** Source: K append cycle; T §§6.1–6.3; R §3.

1. Producer submits through bounded Bus admission. Full admission blocks submission; control facts generated by the writer bypass the payload credit bound.
2. Bus validates the selected Producer's declared schema. An invalid value becomes ProducerEmittedInvalidEvent with diagnostic evidence.
3. Bus assigns sequence N and appends the resulting Event to its history/persisted representation.
4. Bus invokes matching Views synchronously. Their values now reflect Events through N.
5. Matching Routes transform event N and stage messages in their actual Slots. A transform failure records route-scoped InputBuildFailed and stages no contribution; other Routes and independently eligible Triggers continue.
6. Subscribed non-quarantined Predicates evaluate in declared order against the same as-of-N projected/staged state. Eligible Triggers resolve and seal inputs, enqueue TriggerFired and schedule the selected Producer invocation. A failed builder enqueues InputBuildFailed and schedules no invocation.
7. Generated control facts drain FIFO; each receives a full append/reaction cycle and its own sequence before further admitted application traffic. Cascades retain this ordering.
8. Scheduled Producer bodies start outside the synchronous cycle. Runtime supplies execution facilities; the actual Producer-to-Bus connection carries their outputs. At the appropriate between-cycle boundary termination policy is consulted; an idle/quiescence path also consults it.

**Fatal View failure is an explicit exception to ordinary reaction processing:** append RunFinalised carrying view_failure, view identity, failing seq and error when recording is possible; stop the remaining reactions and discard pending control work. The terminal write must not recursively invoke the failed View. A failed medium still forbids fabricating a terminal. Sources: T §6.3; C Bus._view_failure and process_event.

Step 8's current implementation consults the policy after the admitted event/control cascade and scheduled-work flush, using the latest event; this timing is **observed** in C `Bus.run_writer_loop`. Exact interleaving of scheduled starts and control facts must be preserved/tested against the source cycle, not inferred from a diagram. No new policy-evaluation order is silently introduced here.

| Temporal rule | Correlation / units / source |
|---|---|
| No awaits or reentrant submit in the synchronous reaction cycle; reject reentrant calls from View, Predicate, Route transform or input builder. | Same Bus/cycle; T §6.2. |
| A Route contribution from N is available to input builders responding to N. | Same Bus/cycle and actual Slot; K Route. |
| All Predicates in a cycle see the same as-of-N snapshot; Producer bodies start afterwards. | Same Bus/cycle; K append cycle, T §6.2. |
| Logical cooldown advances on matching subscribed appends, not elapsed time or unrelated events. | Trigger identity; configured append count, K Trigger. |
| Wall-clock cooldown is explicit and records replay ceiling 3b. | Trigger/Run; configured duration, K Trigger. Expiry eligibility is not itself an invented Bus event. |
| Predicate budget exceedance accumulates according to configured hysteresis; exceptions quarantine immediately. | Predicate/Run; microseconds and count, T §9 and §6.3. |
| No Event follows the final RunFinalised of a Run; pause has no such terminal effect. | Run; K termination, T §5.2. |

**Parameters:** admission capacity (positive count), predicate_budget_us (microseconds), predicate_hysteresis_k (positive count), each Trigger's cooldown basis/value, persistence fsync policy/interval, blob threshold and optional watchdog duration. Their effective values belong to component configuration and the Run baseline. This candidate establishes no new defaults. T §19 declares configurable normative defaults: admission 1024 Events, predicate budget 100μs, hysteresis 3, fsync interval 100ms and blob threshold 64KiB. Those values are declared once in the candidate JSON rather than repeated in each invariant; concrete API placement follows in planning. Final executable configuration must have one authoritative value per parameter and retain its recorded historical value.

## Layer 5 — state transitions and relations

Every rule below is correlated explicitly. Unrelated Producers may interleave; these are not global allowed-next lists. Sources: K lifecycle, Trigger, TerminationPolicy, Replay; T §§5–10.

| State/transition | Allowed behavior and correlation |
|---|---|
| Run opening → running | RunStarted precedes application and subsequent lifecycle Events in that Run. |
| Invocation selected → started | Initial selection roots in RunStarted; triggered selection records TriggerFired with resolved input before its invocation's visible work. Correlate by Run + invocation instance. |
| Started → emissions* → Completed / Failed / Cancelled | Exactly one terminal on a healthy completed invocation trace; no subsequent application emission for that terminated invocation. Invalid-emission diagnostics can occur while it runs. Correlate by Run + subject/emitter instance, not by raw equality of differently located payload fields. |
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
| derives | Manifest projects component identifiers/schemas/configuration from the actual Topology. It is evidence, not an executable replacement. |

**Replay scope:** the definition above states what 3b means when supported. It does not reverse [amendment A1.1](../../../../../../docs/specs/product_spec/draft7_amendment_A1_replay_3b.md), which defers its implementation; inspected `record/replay.py` still refuses level 3b explicitly. This core correction must not silently add a replay feature or report the deferred path as passing.

There is no universal compensates relation: cancelling a Producer does not undo its external effects or remove recorded Events. An application saga must name its own compensating Producer, trigger, evidence and postcondition. Source: K append-only commitment/non-goals; G relations.

## Layer 6 — operators and responsibility boundaries

Domain and runtime grammar coincide substantially here because the product is a runtime. Dual classification is explicit: Producer, Bus, View, Predicate, Trigger and TerminationPolicy are both meaningful model concepts and active operators; Runtime is an execution operator, Run is framing, Event is a value.

| Operator | Consumes / does / produces |
|---|---|
| Producer | Sealed I and its configured source/resources → streams declared O → submits through its actual Bus relationship. Invocation success/failure/cancellation has the corresponding lifecycle consequence. No independent semantic forwarding operator. |
| Bus | Producer submissions and kernel control facts → validates, orders, appends and conducts the reaction cycle → recorded Events and component reactions. Owns persistence relationship and control priority. |
| View | Subscribed Event[E] → deterministic state S. Produces a value, not a fabricated view-rendered signal. |
| Route | Selected Event[E] → typed staged M in Slot[M]; failed transform → InputBuildFailed. Application of staged contribution is evidenced by InjectionApplied. |
| Predicate / Trigger | Event and actual View/Slot state → gate/firing-policy decision and sealed I → TriggerFired or InputBuildFailed; quarantine → PredicateQuarantined. |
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
| Input sealing | Re-read/hash the recorded resolved input; verify later Routes cannot mutate running input. Mutable input-state isolation must be checked against the applicable isolation amendment, not assumed from copying a name. |
| Typed boundary accuracy | Positive and negative examples for multi-event Producer/Trigger, Route→Slot and View value types; runtime rejects wrong schema/kind/noncanonical values and records the reason. |
| Incident evidence | Invalid emission has subject, reason and safe raw value; failed build has location and error; Producer failure has subject/error; quarantine has cause and corresponding diagnostic. |
| Summary evidence | RunStarted gives baseline/schema interpretation; TerminationMatched identifies policy/decision; finalisation and its correlated preceding policy frame identify outcome or failure context. A normal empty RunFinalised is permitted. Missing terminal due to failed medium is explicit, not success. |
| Blob evidence | A referenced blob exists, matches its content hash/size and was stored before the referencing frame. Input hash validates resolved canonical input. |
| External-effect evidence | An application event claiming an external effect names its authoritative artifact and carries the artifact's own identifying value. A recorded claim alone does not prove a charge, file write or model response. |
| Authoring evidence | A small direct-construction example and equivalent builder example execute without Registration, Fragment, external bypass or private runtime calls. A materially different composition exercises the same model. These examples remain to be built. |

### Dual-contract audit

The saved Bus history is the artifact-side counterpart; there is no UI in this core grammar. Structural object assertions complement it because a correct-looking trace alone cannot prove correct ownership.

| Behavior tag(s) | Artifact counterpart / structural evidence |
|---|---|
| RunStarted | First frame and manifest match the supplied complete Topology, schemas and baseline. |
| TriggerFired | Resolved-input bytes/hash and invocation reference; actual Trigger→Producer relationship. |
| InputBuildFailed | Located diagnostic frame; absence of an invocation from that failed attempt. |
| ProducerStarted | Subject invocation exists. An ordinary start executes its body; explicit pre-start cancellation may record Started then Cancelled without entering the body (runtime/producer_supervisor.py:79–92). The paired trace must identify that path rather than claim body execution. |
| ProducerEmittedInvalidEvent | Diagnostic frame replaces invalid application fact; original invalid kind does not enter valid application history. |
| ProducerCompleted / ProducerFailed / ProducerCancelled | Per-invocation terminal frame and matching observed execution outcome. |
| InjectionApplied | Required: Route/Slot/hash evidence at firing, correlated to the resolved input. Observed staging-time emission does not yet prove actual consumption; see P6. |
| PredicateQuarantined | Diagnostic frame and subsequent absence of consultations of that quarantined Predicate. |
| TerminationMatched | Policy decision frame and matching continuation/pause/cancellation/finalisation behavior. |
| RunFinalised | Last frame of a normally recordable terminal Run, outcome/result correspondence; failed-medium exception tested separately. |

Every tag has a counterpart. These are requirements for future executions, not claims that the existing code passes.

## Layer 8 — report binding

Each implementation report binds **Observed** to actual `(grammar edition, run_id, seq, kind, payload)` evidence and source/component observations; **Expected** to the numbered layer/rule here; **Delta** to a concrete mismatch; **Hypothesis** to a proposed explanation clearly separated from observation. Lifecycle/application behavior belongs in Observed/Expected, incident diagnostics in Notes, structural artifacts in the artifact contract, and proposed changes in Grammar Drift. There is no fabricated Rendered section for this non-UI core. No execution was performed for this candidate: its observations are source inspections only. Source: G Layer 8 / dual contract.

## Layer 9 — version and status

```text
document_id: core-substrate-grammar
edition: r1
date: 2026-12-14
status: candidate
locked: false
locked_at: null
locked_by: null
prior_candidate: null
production_vocabulary_changed: false
```

This candidate is a new statement of the corrected core model, not a claim that historical vocabulary v0.1 was absent. Observed payload evidence remains tied to the inspected source revision and existing records; it does not become retrospective proof that those records satisfy this candidate. A future locked machine-readable grammar must resolve the proposals below, reconcile concrete payload schemas, map notation to wire identifiers and receive actual checks. This document does not execute K2's final lock/sign-off step because the requested deliverable is a candidate. Source: G entry status/version; explicit task scope.

## Layer 10 — growth, contradictions and bounded remaining work

Use G's ten proposal kinds: NEW_TAG_PROPOSED, PAYLOAD_FIELD_PROPOSED, SEQUENCE_RULE_PROPOSED, INVARIANT_PROPOSED, TAG_SPLIT_PROPOSED, TAG_MERGE_PROPOSED, TAG_DEPRECATION_PROPOSED, ENTITY_MERGE_PROPOSED, RELATION_PROPOSED, STATUS_CHANGE_PROPOSED. Changes identify candidate element, layer, source, cause and rationale; future ratification records who/when/grounds and creates a new edition. Never rewrite old evidence to fit the new rule.

Candidate-specific conventions: keep real wire names; distinguish conceptual notation from emitted Events; classify existing code as observed; pair core behavior with record and structural evidence; no invented signals for passive objects; no lock metadata asserting work not done. The complete Topology, Bus-owned history and Producer-only application input are settled user requirements, not open proposals.

| ID / proposal kind | Concrete issue and disposition |
|---|---|
| P1 — STATUS_CHANGE_PROPOSED + RELATION_PROPOSED, Layers 0/3/5/6 | **Observed defect:** payload_resolution accepts nonreserved Lifecycle input with producer=null; A also verifies live injection and at-rest direct append. **Required replacement:** actual input Producer invocation, schema validation, provenance and full Bus cycle. **Resolved meaning:** while paused or no Runtime is active, pending transport input is outside Bus history; after resume the designated actual Producer emits it under its schema and provenance. The concrete transport/invocation interface is next API-planning work, not an unresolved computational principle. Verify live/paused/idle/restart cases; no downstream compatibility condition applies. |
| P2 — STATUS_CHANGE_PROPOSED, Layer 0 | Latest technical/product APIs prescribe Fragment and a Bus-less Topology; kernel v17 calls record a ninth piece. U resolves these contradictions: remove partial/duplicate compositions; Topology includes Bus; persisted history belongs to Bus. This is settled direction, requiring propagation into the next integrated target/specification. |
| P3 — INVARIANT_PROPOSED + PAYLOAD_FIELD_PROPOSED, Layers 2/7 | Observed lifecycle Structs leave some enums and nested values broad, and permit an all-optional final payload. Reconcile complete conditional schemas from actual emitters, established failure paths and user requirements. Keep established wire names; identify genuine schema changes explicitly. Do not claim strict validation from the existence of a permissive Struct. |
| P4 — INVARIANT_PROPOSED, Layers 0/3/5 | **Decided in F:** exclusive Topology/component lease; same components reused with a fresh single-use Runtime; explicit fresh-state reset or resume reconstruction; no clones. Carry that rule into the next API edition and verify repeated-run/reentrant-use cases. Do not reopen it merely because the older input API was wrong. |
| P6 — STATUS_CHANGE_PROPOSED, Layers 1/2/7 | **Concrete discrepancy:** T §10 (line 741) states InjectionApplied records a Route contribution at firing time; C Bus.stage_routes (lines 269–294) emits it on staging, even if no Trigger consumes the message. Candidate required meaning follows the spec: contribution applied at an instantiation boundary. Current staging emission is observed evidence only, not proof input included the value. Reconcile emitter timing and correlated input evidence explicitly in implementation planning. |
| P5 — SEQUENCE_RULE_PROPOSED, Layers 4/5 | K/T state full FIFO control cycles and post-cycle starts; C exposes actual schedule flush/policy timing. Trace one cascade with multiple scheduled starts, input failure, View failure and cancellation to make the exact representation preserve those established boundaries. Traces establish observed behavior. Where observation disagrees with normative semantics, record the discrepancy and resolve on U/K/T; observation alone cannot promote a defect to a requirement. |

The accompanying candidate JSON uses K2 section names for machine-readable entities, payloads, correlations, relations and requirements. This readable document remains authoritative for conceptual review and integrated rationale. The JSON is not a production vocabulary and does not invent emissions to satisfy a naming checker.

## Candidate review record

The draft covers all eleven K2 layers, supplies explicit component relationships and the append cycle, accounts for all twelve core wire kinds, distinguishes observed payloads from required semantics, and states counterpart evidence for every core tag. No runtime checks, schema checker, refactor execution or lock are claimed. The latest contradictions are retained explicitly above; the prior edition-1 implementation plan remains a historical candidate until the input correction is integrated. Only this document and its candidate JSON counterpart were authored in this task.
