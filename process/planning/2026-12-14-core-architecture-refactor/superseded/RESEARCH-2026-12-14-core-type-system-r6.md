# Core Substrate: restore the topology’s composition and behavior

2026-12-14 · Research edition 6 · Current synthesized document

Supersedes [edition 5](RESEARCH-2026-12-14-core-type-system-r5.md). This is a core architecture correction. Typing is a means of expressing and enforcing the corrected model, not the scope of the problem.

Scope: recover the topology's complete composition **and behavior** from their current distribution across declaration objects, registration records, Bus and runtime helpers. Classify individual operations by what they do. Their present filenames, extraction history and class names do not establish their proper responsibilities. Existing end-to-end behavior is the preservation baseline; no production code changes are included in this edition.

Inspected baseline: Substrate `3e5e040c98ab60fda03cfb104e7338713cf87bfe`; UI `67c0089e` (main). Local checker: mypy 2.1.0. Evidence: [reproducible probe](edition-1/evidence/probe.py.txt), [captured results](edition-1/evidence/results.txt), and the existing typed-topology, builder-equivalence and registration tests (20 passed).

## 1. The governing requirement

**A topology is explicitly composed of all its named parts and their relationships, including the Bus. Its software representation must be that composition: the represented parts are the actual parts. This is non-negotiable. `Runtime.run(topology)` runs that complete object.**

Every constituent must have a direct place in construction and in the resulting object. A Python class constructor and a builder are two ways to construct the same composition. Neither may omit parts for Runtime to supply, hide them behind an alternative topology model, or substitute names/configuration for the actual component relationships. Defaults must construct and expose real components in that same composition; they do not make composition optional.

**The topology is executable composition, not a passive description whose behavior is supplied elsewhere.** Producers emit into its Bus; its Bus admits and appends events, updates its Views, stages its Routes and evaluates its Triggers/Predicates; those relationships determine subsequent producer work and termination. These behaviors belong to the actual topology components.

**There is no Registration or Fragment in the target architecture.** Runtime runs the complete topology. It does not implement the topology's missing relationships in an independent forwarding/supervision layer. Registration, Fragment, as_fragment and duplicate or partial topology models are removed. Pass and compose the actual Topology. Runtime may supply execution facilities, but component behavior must remain implemented by the topology's pieces.

This definition governs the code; the present code is not the definition. The type system must express the actual relationships in Substrate. It must not merely decorate implementation details. Producer input and output, event schema, trigger context, view value, route destination and topology membership must remain coherent across authoring, preparation and execution.

Python can express much more of this than the present API does. The acceptance criterion is that the complete contract is enforced: statically where expressible, and explicitly at runtime for dynamic composition and data. An unchecked `Any`, cast or dictionary lookup is not evidence that a relationship holds. Each necessary dynamic boundary needs a named adapter, validation and a test.

This is an abstract computational orchestrator. The topology contains the computation and its Bus relationships; the runtime executes that composition through its ordered append cycle. Session is a substantial consumer of that library, not an alternative runtime or a reason to move product-specific language analysis into Substrate.

## 2. The complete topology and the current mismatch

The conceptual shape to express directly is:

```text
Topology
  Bus
  Event schemas
  Producers
  Views
  Predicates
  Triggers
  Routes and their input slots
  Initial work and termination policy
  Relationships connecting these pieces through this Bus

Runtime.run(topology)
```

This is the required object composition. Each named part must be explicitly composed through constructor arguments or corresponding builder operations, and must be directly identifiable in the resulting topology. The construction API must show the parts and how they connect. Merely saying that an omitted part is implied by another component does not meet the requirement.

The specification must show both complete Python construction forms side by side, including the Bus, event schemas, producers, views, predicates, triggers, routes/slots, initial work and termination policy. It must identify the resulting members and references for each part. Exact parameter and method names are still to be specified; explicit composition itself is already decided. Runtime must execute those components and their relationships.

**The current Topology class represents only part of that composition.** Runtime supplies the Bus and other execution machinery, while Registration re-expresses producer/view/trigger/route declarations. The collective system works; its conceptual structure is inadequately expressed by the object named Topology. The correction is to reshape this working implementation around the complete topology, not to invent a new orchestrator.

### Current path: construction/execution boundary violations to remove

```text
Topology(...) or TopologyBuilder(...).build()
  -> Runtime.run(topology)
  -> topology.to_registration()
  -> Registration with names, schemas, callbacks and live views
  -> Runtime constructs Bus(registration, record, runtime, ...)
  -> Runtime constructs ProducerSupervisor(registration, bus)
  -> Bus runs the append cycle, calling back into Runtime
```

### ProducerSupervisor exposes mixed responsibilities

The existing helper's origin as an extraction from Runtime does not justify its placement. In `_producer_task`, the loop consumes producer output and calls `self._bus.submit_emission(ref, obj)`. The same helper writes producer lifecycle messages into the Bus inbox, reads pending work from `bus.scheduled`, applies budgets, and implements cancellation policy behavior. These are not all one generic task-management responsibility.

The statement in edition 4 that producer supervision belongs wholesale to Runtime is withdrawn. In particular, forwarding producer output and expressing completion/failure/cancellation on the Bus implement topology behavior. They must belong to its Producer/Bus/lifecycle relationships. The target does not retain an independent component whose job is to forward between topology pieces because the pieces lack that relationship themselves.

### Initial operation-level responsibility map

These rows are based on inspected method bodies. They are a first concrete map, not a claim that every source file has been audited. Destinations name the existing topology concepts; exact methods and file paths come in the corrective specification.

| Current location and operation | What it actually does | Required conceptual destination |
|---|---|---|
| ProducerSupervisor._producer_task: iterate `start(inp)`, call `Bus.submit_emission` | Connects producer output to the Bus | Producer emission and the topology's Producer-to-Bus relationship; remove independent forwarding layer |
| ProducerSupervisor._producer_task and flush_scheduled callbacks: enqueue Started/Completed/Failed/Cancelled | Expresses producer lifecycle on the Bus | Producer lifecycle behavior through the topology's Bus |
| ProducerSupervisor.flush_scheduled: consume `bus.scheduled`, resolve producer and input | Executes work selected by topology relationships | Trigger/initial-work-to-Producer relationship within the topology |
| ProducerSupervisor._producer_task: time/event caps and budget-failure payloads | Enforces a producer's declared behavior limits and records their outcome | Producer budget/lifecycle behavior; execution facilities may provide clocks/timeouts |
| ProducerSupervisor.cancel_others: choose victims and emit TerminationMatched | Implements a topology policy and its Bus consequences | Termination-policy/Producer/Bus relationships |
| ProducerSupervisor: asyncio task creation, task handles, awaiting cancellation | Supplies asynchronous execution mechanics | Assess separately as Runtime facilities; do not carry event forwarding or policy semantics along with the mechanics |
| Bus.process_event and append_event | Resolve/admit payload, append an ordered event, update projections, route, trigger | Topology's Bus append cycle and the involved components |
| Bus.stage_routes | Transform event, stage slot input and emit route lifecycle outcomes | Route/Slot/Bus behavior within the topology |
| runtime/trigger_firing.py Firing.evaluate | Evaluate predicates/policies, resolve producer input, create firing events and schedule work | Trigger/Predicate/Producer relationships within the topology |
| Runtime._bootstrap | Sends opening events through Bus and selects initial producer work | Topology initial-work and Bus lifecycle behavior; separate host resource setup |
| Runtime._resume_bootstrap | Refolds views, restores Bus counters and injects resume event | Restoration of the topology's Bus/Views and external-input behavior |
| Runtime.inject_event | Validates external event and writes to Bus inbox | Topology's declared external-event admission path; any host-facing facade delegates to it |
| RunTerminator.consult | Evaluates policy against Bus state, emits termination/finalization, selects cancellation | Topology termination policy and its Bus/Producer consequences |
| Bus.append_event/_view_failure and Runtime private fields | Split append outcomes and failure/phase state across back-references | Specify coherent topology state transitions; remove dependence on incidental Runtime private storage |
| Runtime._drive locking, execution environment, await/cleanup and result return | Hosts execution and manages host resources | Candidate Runtime facilities, separated from topology assembly and computational behavior |

A helper may contain both topology semantics and host execution mechanics. Split by operation; do not move the entire helper merely because one method fits a destination. Nor does consolidation mean putting everything in one giant Topology class. The named topology components retain their own behavior and are explicitly composed into Topology.

### Construction and execution boundary

Construction establishes the complete topology and its connected components. Execution advances that topology's behavior. Runtime may provide facilities for running the already composed work, but it does not become the home of producer-to-Bus flow, trigger wiring, routing, projection or termination semantics. A complete object made of inert component descriptors would still fail this requirement if unrelated runtime helpers supplied all the computation.

The corrective specification must trace a full cycle: initial producer invocation, emission, admission/append, view update, route staging, predicate/trigger evaluation, subsequent producer invocation and termination. For every transition, name the actual topology component that implements it, the method called and the state it changes. Then identify the limited services Runtime supplies. Derive that boundary from this trace rather than assigning all existing runtime files to Runtime by default.

### Registration is removed: redistribute its work

Today, `to_registration()` creates a second description of producers, views, triggers and routes, using names, dictionaries and wrapped callbacks; it also validates schemas, resolves defaults and creates some live state. Topology already supplies the authoritative composition. Runtime needs to execute that composition, not receive it translated into a parallel model.

**Remove Registration, Registrable, Topology.to_registration(), and the parallel ProducerKindReg/TriggerReg/RouteReg/InitialReg model.** Do not rename them PreparedTopology, ExecutionPlan or another intermediary. Their conceptual removal is settled. Research and specification determine the exact migration, not whether this decision survives.

| Existing registration responsibility | Destination in the two-part architecture |
|---|---|
| Producer, view, trigger, route and initial declarations/references | Topology's actual components and their explicit relationships |
| Defaults defining which components/policies exist | Topology/component construction, complete before execution |
| Composition/schema validity | Validation of the actual topology and its components; CLI validates that same object |
| Stable names and event schema declarations | The actual components; persistence uses their identities without making another composition |
| Per-run view and producer execution state | Runtime activation/execution of the supplied topology components, preserving state lifetimes |
| Callback invocation and decoding | Actual topology components implement their relationships and validate payloads at their boundaries; Runtime runs that behavior |
| Dispatch lookup indexes | Private execution indexes over actual topology components, not substitute component records |
| Producer-to-Bus output, budgets and lifecycle outcomes | Topology Producer/Bus behavior, not an independent Runtime forwarding layer |
| Async task handles, waiting and host execution facilities | Runtime mechanics where needed, separated from topology decisions and event flow |
| Record encoding and external input validation | Runtime's I/O boundaries, using the topology's schema/component contracts |

A lookup index references the authoritative components. It does not duplicate them into parallel producer/trigger/route definitions. Persisted event envelopes represent recorded data, not another executable topology. These distinctions prevent legitimate execution bookkeeping or serialization from becoming an excuse to retain registration under another name.

The target is **`Runtime.run(topology)` runs the explicitly composed, behaviorally complete Topology**. The named topology parts implement its event flow and computation; Runtime supplies execution facilities. It does not construct missing topology parts or translate the composition into a different executable model.

### Removal scope and effort

The architectural decision is straightforward. The implementation effort has not yet been measured. Current consumers include Runtime, Bus, producer supervision, payload resolution, CLI validation and embedded topology typing. Removing registration and restoring topology behavior requires mapping operations to real components and eliminating redundant layers, with preserved behavior. Classify each operation as retain, move, simplify or delete. A wholesale rewrite is not established as necessary; neither is a minimal-effort migration established. The next inventory must enumerate exact references, destinations and tests; it must not reopen the decision to remove Registration. No evidence currently supports a promise of minimal effort, and no evidence makes the current abstraction necessary.

### Engineering history and optimization: what is actually established

Commit `b0f08497` describes splitting kernel/topology.py into registration.py and topology.py, moving code verbatim and updating 34 importing files. This establishes a file extraction, not an optimization rationale or a proof that the two-model architecture is necessary. It does not establish the original reason registration was introduced; that provenance is still to be traced before attributing a motive.

The current SubscriptionIndex builds per-kind/per-producer buckets and preserves subscriber ordering when combining them. This is a concrete lookup mechanism worth preserving or measuring. No inspected evidence establishes that the complete Registration representation is required for that optimization. Indexing can be derived from a topology without replacing the topology as the semantic model.

The Bus also has a Runtime back-reference and calls lifecycle, scheduling and termination operations through it; the operation map above shows why those relationships need correction. Thus moving its constructor alone will not complete the correction. The specification must trace these interactions and decide their explicit interfaces, without introducing a new generic container merely to hide the same coupling.

### Behavioral constraints during reshaping

Producer `state()` currently runs once per registration/run, and its returned body is reused across that run's firings. Existing tests cover this. Views are constructed through their factories. Explicit firing-policy objects are reused; mutable firing bookkeeping is created in runtime Firing. Preserve these lifetimes unless a separately justified behavior change is intended. Do not cache mutable instances across runs or accidentally recreate the producer body on every firing.

The Bus advances ordered append and reaction; the record preserves what happened. The tape analogy describes discrete execution history, not simultaneous execution of the whole graph. All of these mechanics must remain legible as execution of the topology's own composition.

## 3. Relationships the public API should guarantee

| Relationship | Current mechanism | Required refinement |
|---|---|---|
| Producer accepts Input and emits Output | `Producer[In, Out]`, `Body[In, Out]` | Preserve correlation through factories and runtime adapters; model actual payloads, not Event envelopes |
| Initial value matches producer input | `Initial[In]` | Preserve construction checking; runtime verifies membership after dynamic assembly |
| Trigger receives subscribed payload and builds target input | `Trigger[E, In]`, `Ctx[E]`, Producer input | Preserve single-event relationship; define sound heterogeneous-event dispatch |
| View handle yields Value | `View[T]`, context indexing overload | Keep this useful relationship; type the projection factory and its raw-value decoder |
| Route converts EventPayload to SlotValue | `Route[E, S]`, `Slot[S]` | Carry both sides through preparation; handle multiple subscribed schemas correctly |
| Predicate receives the trigger's payload context | `Predicate[E]` | Keep event correlation and reject misspelled/wrong fields |
| Join selects items from an appropriate projection | unparameterized Join, `View[Any]`, mapping key | Specify item and key types and the meaning of `on`; check actual consumers |
| Topology is the complete composition | current partial declaration plus runtime-supplied Bus | Explicitly construct every named part and expose its relationships in the object; validate dynamic references |
| Components share the topology’s Bus | implicit single Bus supplied at run start | Express and enforce their common Bus relationship; no decorative disconnected field |
| External event matches declared schema | external classes and runtime admission | Explicit schema/decoder validation; incoming bytes cannot be trusted by annotations |
| Runtime runs the topology | currently consumes Registrable and Registration | Direct execution of the complete composition; no Registration, Registrable or duplicate component model |

`View[T]` is not a randomly typed View. `T` names its result type, analogous to `View<T>` in TypeScript. `add_view[T](view: View[T]) -> View[T]` preserves the exact relationship. Reading `context[view]` returns that same T. The probe uses `assert_type` to confirm both relationships. Existing negative tests reject wrong producer input, a misspelled payload field, misuse of a view value and a mismatched trigger input builder. Preserve those gains.

A heterogeneous topology legitimately contains producers with different input and output types. `Producer[Any, Any]` in a container erases those differences for storage; it should not make individual producers untyped. Replacing it everywhere with `Producer[object, object]` does not solve the problem: a producer accepting an integer is not a callable accepting every object. The solution is checked construction and narrowly contained heterogeneous execution adapters.

Python's gradual typing explicitly permits unchecked operations on Any. `object` requires narrowing before specific operations, but is not a drop-in substitute for every generic argument. The design should use generic correlations, structural protocols, explicit unions and runtime schema validation together. [Python typing concepts](https://typing.python.org/en/latest/spec/concepts.html), [generic types](https://typing.python.org/en/latest/spec/generics.html), [protocols](https://typing.python.org/en/latest/spec/protocol.html).

## 4. Verified problems and limits of the evidence

| Finding | Evidence | Consequence |
|---|---|---|
| Multi-event trigger selects the first schema for every callback | `topology/definition.py`, `to_registration`; probe subscribes to First and Second and supplies Second | Callback fails with `ValidationError: Object missing required field first` before it can consume the actual event |
| Namespaced fragment retains old producer references | `Fragment.namespaced` independently replaces each member; probe includes a trigger | Constructing the resulting topology rejects the trigger as starting an undeclared producer |
| View factory has no checked structural contract | `make: Callable[[], Any]`; mypy accepts factory returning plain object | Preparation raises AttributeError for missing subscription |
| Topology termination is Any | mypy accepts a string as termination | Public constructor does not enforce its actual policy contract; probe does not execute that invalid topology |
| ProducerShape describes envelopes as producer yields | `_support/contracts.py` says AsyncIterable[Event]; supervisor forwards yielded objects; payload resolution validates registered Structs | Protocol contradicts the producer payload model and needs correction |
| Route translation also selects first subscribed schema | `_lower_transform` called with `_on_kinds[0]` | Same mechanism warrants its own regression case; not separately runtime-probed here |
| Join loses item/key/view relationship | `topology/join.py` uses bare type, View[Any], mapping callback and list[Any] | Needs a consumer-derived generic contract; `on` is not proof of filtering or item correspondence |

These are bounded reproductions, not a claim that the daily-driver session fails in ordinary use. Its particular wiring can avoid them. Twenty existing focused tests still pass, demonstrating why new counterexamples are needed.

No full core/UI Any inventory is claimed by this research. The next specification must account for every relevant annotation and consumer, rather than optimize an Any count. No complete import-cycle analysis has yet established which local imports can move safely.

## 5. Remove Fragment; pass the topology itself

**Remove Fragment, Topology.as_fragment() and Fragment.namespaced().** They are not concepts to repair or preserve. Topology is the composition value passed between callers; neither a reduced topology container nor a renamed fragment belongs in the target.

Current Fragment duplicates the producers/views/triggers/routes fields. `as_fragment()` discards initial work, termination, baseline and external declarations. `namespaced()` copies component objects without coherently preserving their relationships; the recorded probe demonstrates a dangling producer reference. This is evidence about the current failure, not a mandate to build a better fragment-rebinding system.

The earlier proposed work to repair fragment namespaces, factories and omission rules is withdrawn. It would strengthen an unwanted abstraction instead of removing it. Existing naming needs must be handled on the actual topology/components without introducing another partial composition model.

### Inspected consumers and migration requirements

| Current consumer | What it does now | Required migration |
|---|---|---|
| examples/fanout_review.py | Calls inner.as_fragment(), reads its four collections, then separately recovers initial work and termination from inner | Pass/use the complete inner Topology directly; eliminate the intermediate projection |
| examples/conversation/engine.py and examples/natural_conversation.py | Instrument helpers return Fragment; conversation flattens their collections | Compose with actual topology/components using the normal construction API; no reduced container |
| topologies/best_of_n/__init__.py | Returns a Fragment for reuse | Migrate consumers to complete Topology composition and account explicitly for start/input/termination behavior |
| UI topologies/session/build_and_review_runs/topology_fragment.py | compose_run returns a report Producer plus Returned Trigger in a Fragment | Integrate the actual components through session Topology construction; remove fragment API and rename the file for its real behavior |
| Public exports and fragment-specific tests | Export/test Fragment and as_fragment/namespaced behavior | Remove retired API; replace obsolete contracts with tests of actual topology composition and preserved application behavior |

The search covered Substrate src/tests and UI topologies/daemon, not every historical or external consumer. A full migration inventory remains required. Some helpers currently rely on their caller for the initial work or triggering event. A mechanical `Fragment` to `Topology` text replacement is not a complete migration: construction must explicitly express the actual full computation and its connections. Do not manufacture dummy initial work, silently drop policies, or create another partial object to satisfy a constructor. Specify these caller changes in the exact target design.

### Builder and class construction

TopologyBuilder and direct Python construction produce the same complete Topology. Existing builder tests cover record equivalence, snapshot behavior and returned handle identity. The corrected design must also demonstrate identical component relationships and complete Bus composition. No Fragment conversion is involved in either path.

A search of Substrate src/tests and UI topologies/tests found builder use in its implementation/exports and equivalence tests, not in shipped topology callers in that searched scope. That usage finding does not change the requirement to support the two construction forms. Historical research and external consumers were not exhaustively inventoried.

## 6. What an envelope is

A producer emits a domain payload. The Bus gives it execution metadata: sequence, kind, schema, producer reference and time. That wrapper plus payload is an event envelope. `build_envelope` is simply the function assembling the seven fixed fields for persistence; it is not a special kind of typing.

There are distinct representations to type: producer payload, in-memory Event, serialized record envelope, and encoded bytes. `bus.py` already distinguishes memory payload from disk payload. Blob references and conversion rules mean that giving all of them one JSON alias without investigation would be wrong.

A fixed-field TypedDict or record type can improve the envelope contract; typed decoded payloads can improve callback contexts. Choose after tracing record readers, blob handling and canonical encoding. Annotations must not change persisted keys, schema identity, byte encoding or replay behavior. A cast asserts a type; it does not validate bytes. msgspec's conversion/decoding API supplies actual schema validation. Frozen Structs prohibit field reassignment but do not by themselves make all nested values deeply immutable. [msgspec API](https://msgspec.dev/api).

## 7. Names and file organization should expose these concepts

`reg` means registration; `ProducerKindReg`, `TriggerReg`, `RouteReg` and `InitialReg` abbreviate representation names. The user's direction is to use complete, descriptive names. Those registration record classes are removed, not expanded into longer names. Their necessary data/behavior belongs to the actual components or Runtime. Use complete descriptive names for the remaining concepts. Do not blindly rename persisted IDs or keys along with Python identifiers. `Ctx` should likewise be assessed as `TriggerContext`, resolving the existing raw-context name collision explicitly.

`definition.py` is an implementation-category name. Candidate conceptual homes are `topology/topology.py`, `topology/initial.py`, `producer/producer.py`, `view/view.py` and `trigger/trigger.py`. Keep trigger policies, cooldowns and context grouped under trigger; keep projection implementations grouped under view with descriptive names. These are candidates, not a final target manifest. Avoid making a new generic helpers/types folder that conceals the relationships again.

`view/standard.py` contains reusable projection implementations; it does not define a second kind of View. Separate the handle, projection behavior protocol and supplied projections in the explanation and eventual file map. `Trigger` appearing after its policies is legal Python, but a principal concept file should make its principal class easy to find. The mid-file imports with E402 suppressions deserve cleanup; historical extraction comments do not explain the current architecture.

PEP 8 places ordinary imports at the top. Function-local and TYPE_CHECKING imports can have real cycle, optional-dependency or initialization reasons. Do not turn that into either a blanket excuse or a blanket prohibition: identify each dependency and retain only demonstrated exceptions. [PEP 8 imports](https://peps.python.org/pep-0008/#imports).

## 8. Checker strength and the meaning of complete enforcement

The project already runs strict mypy. Strict is a bundle of checks, not a promise that explicit Any is forbidden; the diagnostic probe demonstrates acceptance of the bad View factory and termination value under installed mypy 2.1.0. Tightening configuration without establishing relationships would produce busywork. Add targeted positive/negative API examples and boundary tests first, then use stricter settings where they enforce that contract. Check configuration against the installed version, since the current online manual is newer. [mypy configuration](https://mypy.readthedocs.io/en/stable/config_file.html).

Static typing can check callback argument/result relationships and decoded value access. It cannot alone prove every dynamically collected producer belongs to a topology, that arbitrary incoming data conforms, that a run terminates, or that replay preserves bytes. Those remain explicit validation and behavioral contracts. The goal is no unacknowledged gap between the conceptual model and enforcement, not a claim that annotations replace execution tests.

## 9. Boundaries and next specification

Substrate owns the reusable contracts, runtime, Bus and generic adapters. UI's `topologies/session` implements them using imported library types; its runtime setup already constructs the library Runtime. Session-specific capabilities, language analysis and application lifecycle remain in UI. The separate package-boundary project must eventually verify the typing contract through built packages, not just neighboring source trees.

The next design edition must include: the complete operation-to-topology-component map and full append-cycle trace, a retain/move/simplify/delete disposition for each relevant operation, the complete Registration/Fragment-removal reference/destination inventory, complete constructor and builder examples with a part-to-argument/operation-to-member-to-execution map, a complete relationship/enforcement table, exact signatures, every final filename and symbol move, every Any's disposition, per-run/per-firing ownership, migration of real consumers, compatibility treatment and a correctness acceptance matrix. Known semantic defect fixes must be identified separately from mechanical naming/annotation changes. Only then can implementation cards be fully specified. [Phased plan](PLAN-2026-12-14-core-type-system-r6.md).

The prior independent read-only review identified work performed during translation, the ProducerShape mismatch and the per-run state-sharing constraint. Its evidence identifies behavior to preserve while removing Registration completely. The Architect’s subsequent correction governs this edition: topology is explicitly constructed from every named part, including its Bus; the object is that composition, and Runtime runs it. Existing verified findings are retained within that corrected premise.
