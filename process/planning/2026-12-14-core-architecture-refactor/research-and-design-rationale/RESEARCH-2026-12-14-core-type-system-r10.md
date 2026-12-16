# Core Substrate refactor: make the code express the system

2026-12-14 · Defining document, edition 10 · Target software representation in progress

Supersedes [edition 9](../superseded/RESEARCH-2026-12-14-core-type-system-r9.md).

## 1. This is a refactor of an existing, defined computation

Substrate already has defined components, an execution cycle and a working implementation. The problem is the software representation: the complete topology is spread across partial declarations, duplicate registration records and helpers that implement relationships missing from the named components.

**We are changing the form of this system so that its code directly expresses what it already is. We are not inventing new computational semantics.** Earlier editions incorrectly described established semantics as questions still to be decided. That framing is withdrawn.

The target is judged by fidelity to Substrate and the Architect's explicit representation requirements. Existing API shapes, consumers, compatibility and implementation effort do not constrain that target. This freedom to replace implementation does not mean that the computation is undefined or that its established behavior is disposable.

The distinction is between established semantics and a still-to-be-written exact software specification: constructor signatures, methods, references, state placement, filenames and removal/change lists. Typing supports that work by expressing the actual relationships.

## 2. Established components and required representation

The topology composes Producer, Event, Bus, View, Predicate, Trigger, Route and TerminationPolicy, with their actual relationships. Initial work and input slots are expressed as part of that construction.

**The run record is a view of the Bus's history saved to disk. It is part of the Bus, not an additional peer-level topology component.** The earlier ninth-component requirement is withdrawn. This describes persisted history; it does not introduce a new requirement to implement persistence as a separate computational View object.

This distinction is grounded in the code: `Bus.append_envelope` assigns sequence and calls `RecordWriter.append`; the writer frames and writes the envelope, handles flushing and segment/blob storage; `Record` reads the saved history. Those are storage and reading responsibilities under the Bus/history relationship. Separate implementation files can make those responsibilities legible without creating an additional topology primitive.

Historical documents are evidence to check against actual operations and the Architect's definition, not authority to add concepts. Their claims about component counts or boundaries must be verified in the code before inclusion in this refactor definition.

| Existing piece | Its role, to be expressed directly in code |
|---|---|
| Producer | Computes on an input and emits typed payloads through its connection to the Bus |
| Event | A typed fact with ordered envelope metadata once admitted and appended |
| Bus | Admission, sequencing, ordered append-and-reaction cycle, and its persisted history |
| View | Incrementally maintained projection of the Bus history |
| Predicate | Condition over the event and the applicable projected/staged state |
| Trigger | Uses its condition and firing policy to select a Producer invocation and resolve its input |
| Route | Transforms an observed event into staged input for future producer instantiation |
| TerminationPolicy | Interprets computation state into continuation, cancellation, pause or finalization decisions |

**Topology explicitly composes all its actual parts and their relationships, including the Bus with its persisted history. The object is that composition, and its parts implement its computational behavior.** Builder and Python class construction produce the same complete topology. Defaults construct actual components; they do not hide omissions.

**Runtime.run(topology) executes that composition.** It does not supply missing topology pieces, reconstruct them from registration records or implement their missing relationships in a separate semantic layer. Runtime execution facilities are distinguished from the Producer-to-Bus, Route, Trigger and termination behaviors they run.

Registration, Registrable, to_registration, parallel registration component records, Fragment and as_fragment are removed from the target. No renamed replacement model. ProducerSupervisor is not accepted wholesale as either a primitive or a Runtime responsibility: its operations are assigned to their actual component roles.

## 3. The existing execution semantics

These rules are already specified. They are the reference for expressing the append cycle directly in code, not a new design proposal. [Kernel v17, “The bus” and “The append cycle”](../../../../docs/specs/kernel_spec/v17.md); [technical draft 6, sections 6.1–6.3](../../../../docs/specs/technical_spec/draft6.md).

1. **Admission.** Producers submit emissions through bounded admission. A single writer drains them. Concurrent arrival order is scheduling nondeterminism; the assigned sequence records the outcome. Backpressure blocks submission when admission is full.
2. **Validate.** Check an emission against its Producer's declared schema. Invalid emission is represented as the specified invalid-event fact and continues through the cycle, rather than disappearing from the record.
3. **Sequence and append.** Assign the next sequence number and append the event to the record.
4. **Update Views synchronously.** The subscribed projections now represent state as of that event, N.
5. **Stage Routes.** Matching routes stage input before conditions are evaluated, so a Trigger responding to event N can observe values staged by event N. Routes affect future instantiations, not sealed input of already-running Producers.
6. **Evaluate Predicates and fire Triggers.** Evaluate in declared order against the same as-of-N View and staged-input snapshot. Resolve and seal the selected Producer input against that snapshot, enqueue TriggerFired, and schedule the invocation. An input-builder failure emits InputBuildFailed and does not schedule that invocation.
7. **Drain generated control events FIFO.** Each gets its own full append cycle, before the next payload admission is processed. Control events bypass bounded admission so that the writer cannot deadlock against its own queue. Synchronous reentrant submission during a cycle is prohibited.
8. **Start scheduled Producers after the cycle.** They do not start inside the synchronous append cycle.

The specifications call the condition ordering “registration order.” This means the declared component order; preserving that ordering does not require a Registration object.

**Failure and cancellation are already observable events and policy behavior.** The technical specification states the View-failure, predicate-quarantine, input-builder-failure and route-transform-failure paths. The kernel specifies flat cancellation by default; descendant cancellation is an explicit policy composition. These are existing rules, not open design questions.

**Termination is already part of execution.** The kernel defines the policy and quiescence conditions. In the current `Bus.run_writer_loop`, an admitted event and its control cascade are processed, scheduled work is flushed, and the policy is consulted using the latest event; an idle poll also consults it on the quiescent path. This describes inspected implementation timing, not a claim that every specification clause and implementation detail has been audited for agreement. Any concrete discrepancy is a named correctness finding; it does not reopen the definition of Substrate.

This refactor must expose that sequence through the actual Bus, Views, Routes, Predicates, Triggers, Producers, policy and record. It must remove representation changes between them, not replace the cycle with new semantics.

## 4. How the unnecessary structure is removed

The following is the concrete structural direction. It precedes the exact symbol/file manifest; it is not a compatibility or consumer-migration gate.

| Existing chain or misplaced operation | Target expression | What disappears |
|---|---|---|
| Topology → Registration → runtime tables | Runtime receives and executes the complete Topology and its actual components | Registration, Registrable, to_registration and parallel component records |
| Topology → Fragment → collection flattening | Pass and compose Topology through its normal construction API | Fragment, as_fragment and fragment namespacing machinery |
| Trigger.start Producer → name → lookup → factory returning body | Trigger retains the actual Producer relationship; its invocation uses that Producer's behavior | Registration-only identity round-trip and callable-returning wrappers |
| View handle → make → separate projection → name lookup → decode | Actual View component exposes update and typed projection value, with explicit execution state | Dual authoritative View/projection representation and mandatory lookup/decode chain |
| Typed callback → raw context → lowering wrapper → Ctx | One typed interface to the actual event and applicable topology state | Raw/typed context duplication and registration-only callback lowering |
| Route.into Slot → registered string slot → lookup/conversion | Route operates on its actual typed Slot relationship | RouteReg and registration-only transform/reference reconstruction |
| Supervisor forwards output and produces lifecycle consequences | Producer/Bus relationship implements emission and lifecycle behavior | Independent forwarding layer; mixed helper survives neither by name nor wholesale assignment |
| Firing and terminator helpers own topology decisions | Trigger/Predicate and termination components express their behavior in the cycle | Separate semantic orchestration layer and forwarding delegates |
| Body versus ProducerShape | One accurate input/output behavior contract | Competing payload-versus-envelope producer contracts |
| Join raw and typed APIs | View-plus-Predicate composition through the same typed component interface | Duplicate APIs and extra-primitive status |
| Stacked Embedded wrappers and registration branch | Direct expression of the existing nested-topology execution through real components | Redundant wrapper stack and special registration representation |

Moving behavior into its correct component does not imply one enormous Topology class. The target remains modular: each actual part has its own coherent implementation. Internal indexing, execution state and serialization perform real work, but refer to the actual components and data rather than establishing another topology model.

## 5. Core indirection audit: what else should disappear

This is an inspection of the current core to identify contradictions with the model, not a consumer or migration inventory. The code establishes the chains below. Existing implementation and tests do not make the abstractions necessary.

### A. Remove parallel forms of the same component

**1. Producer reference → name → registration record → factory → callable.**

In `topology/definition.py`, a Trigger's actual `start` Producer becomes `TriggerReg.starts`, a string. Scheduling carries that string; `runtime/producer_supervisor.py` looks it up in `registration.producer_kinds` and invokes `factory()` to recover the body. `_fixed_factory()` often exists only to return a callable already present on the Producer. For stateful producers, another closure returns the already-created body.

Remove the identity round-trip and registration-only factory wrappers. The Trigger must refer to the actual Producer whose behavior executes. Define genuinely necessary state instantiation on that Producer; do not confuse that requirement with factories that only undo an earlier representation change. Names identify components for observation or data boundaries; they do not substitute for their in-memory relationships.

**2. View handle → factory → separate projection → string lookup → decoder.**

`view/definition.py` defines View as name/make/decode. The update/value behavior lives on objects such as KindBuffer in `view/standard.py`. Registration creates those objects and stores them by name. `Ctx.__getitem__` converts the supplied View back into a name, looks up another object, reads its value, then runs the handle's decoder.

Remove the requirement for an inert View handle and a second authoritative projection representation. The composed View must expose its actual projection behavior and typed value. Specify state lifetime directly. Decoding persisted or incoming data is a distinct operation; it does not justify an obligatory round-trip for every in-memory View read.

**3. Typed callback → lowering wrapper → raw TriggerContext → Ctx → payload conversion.**

`_support/contracts.py` defines raw TriggerContext; `trigger/context.py` defines Ctx around it. `_lower()` in `topology/definition.py` wraps the callback solely to construct Ctx. The current caller creates the raw context from registration tables, then the callback regains a typed view of information the topology already described.

Remove this registration-induced dual context and lowering layer. Define one coherent typed interface to the actual event and topology state. A context can be useful; two contexts connected only to undo type erasure are not two computational concepts. Schema validation belongs at the actual data boundary. The recorded multi-event schema-selection defect illustrates how this translation can misrepresent the event.

**4. Route/Slot references → strings and transform wrapper → staged dictionary → Slot decode.**

`Route.into` is an actual Slot. Registration reduces it to `RouteReg.slot`, wraps `transform` through `_lower_transform`, and the Bus writes a string-keyed staged value. Context access later uses the original Slot to recover and decode it. `_lower_transform` accepts `_slot_of` but does not use it.

Remove the duplicate Route record, registration-only transform wrapper and replacement of explicit relationships with string-mediated reconstruction. Define the real Route-to-Slot behavior and slot value type directly. Staging a value remains a real operation; the chain of alternative representations does not.

**5. Producer body protocols that describe different things under the same role.**

`producer/definition.py` describes Body as typed input to an async iterator of output payloads. `_support/contracts.py` describes ProducerShape as Any input to an async iterable of Event envelopes. Actual emission validation expects producer payload Structs, with envelope creation performed later. The second protocol is not a more fundamental producer; it is inconsistent with the behavior being modeled.

Remove the competing producer contract. Specify one coherent Producer behavior/input/output relationship. A protocol may express that behavior without becoming an additional runtime object. ContextBody also declares a `run: Any` parameter, while Producer.body is typed as Body and the inspected invocation calls `start(inp)` only. It has no implemented invocation path in that inspected core chain; omit this alternate contract unless the correct model explicitly defines it.

### B. Stop treating named helpers as additional Substrate concepts

**6. Firing, RunTerminator and ProducerSupervisor as independent behavior owners.**

`Firing.evaluate` implements predicate evaluation, firing policy, input construction and subsequent producer selection. `RunTerminator.consult` implements termination policy decisions and their Bus consequences. ProducerSupervisor mixes task mechanics with producer output, budgets and lifecycle events. These classes do not establish three additional computational primitives.

Return their topology behavior to Trigger/Predicate, termination policy, Producer and Bus as appropriate. Remove the separate orchestration layer that supplies relationships missing from those components. Internal methods or helpers may still organize an implementation, but cannot become another semantic model or own displaced topology behavior.

The Bus currently calls Runtime `_flush_scheduled()`, which only forwards to the supervisor, and mutates Runtime's private last/final-event and phase fields. Remove the forwarding hop and split authority as part of defining the actual component transitions. Do not replace this chain with differently named delegates.

**7. Join as a supposed new primitive, with raw and typed APIs.**

`topology/join.py` implements grouping of View values followed by a count predicate. It exposes `group/ready` for raw TriggerContext and `group_in/ready_in` for Ctx; the latter converts typed event data back to builtins. Its own description says it is a View plus a predicate. `on` supplies a name through `kind`; the grouping implementation does not use it to enforce or filter event type.

Remove the parallel raw/typed API and any claim that Join is an additional core primitive. If grouped-count gating is useful, express it as an ordinary composition of the actual View and Predicate contracts. The behavior is real; a separate core concept and contradictory context surfaces are not required to express it.

**8. Embedded → EmbeddedSubstrate → embedded_substrate → EmbeddedShape special case.**

`producer/embedded.py` wraps a topology in EmbeddedSubstrate, wraps that in an Embedded Producer, delegates start through those layers, and creates an async producer callable. Registration then detects EmbeddedShape and takes a special branch. The implementation starts another Runtime, reads its record through LiveRecord, selects exported events and transforms their payloads.

Remove the stacked wrapper model and registration special case from the core design. Express the already-described nested topology execution directly through the real topology/Producer contracts, including its distinct inner and outer Buses and exported events. Do not let this existing wrapper stack or record-polling implementation define composition by default. This does not establish that separate-run export and same-Bus composition are identical; their existing semantic distinction must remain explicit in the target objects.

### C. Additional representation problems to correct

**Event naming currently hides different admission cases.** `runtime/payload_resolution.py` calls one pending wrapper Lifecycle, but `Runtime.inject_event` also puts ordinary external events in that wrapper. `resolve_pending` has a branch for non-reserved Lifecycle kinds precisely because the name does not identify the actual case. Define producer emission, external admission and lifecycle facts accurately; remove the catch-all wrapper's false meaning. A pre-append payload and an ordered Event may legitimately differ because ordering has not happened yet. That difference must describe real state, not duplicate the topology.

**Ambient Runtime access hides a dependency.** `runtime/run_result.py` exposes current_record_root through CURRENT_RUNTIME and a private Runtime field. It is not a topology primitive. The target object interface must explicitly express what execution/record access a component receives rather than treating ambient access as its unstated contract. The same applies to Bus/terminator back-references to Runtime private state.

**External input currently has a separate record-writing path.** `append_at_rest` in runtime/external_event.py can build and append record frames without the live Bus. This is another operation whose existing admission, recording and resume behavior must be mapped explicitly into the target Bus/record structure, not treated as a reason to invent new external-input semantics. Do not preserve a second append authority simply because the helper exists, or silently assume offline input already underwent the topology's append cycle.

### D. What this audit does not call meaningless

The removal criterion is unnecessary mediation or a false computational concept, not the mere existence of another Python class or function. Actual schema validation, ordering, typed payloads, projections, subscription selection, task execution, persistence and failure semantics have real semantics that the target must express directly. A dispatch index can reference actual components; encoded bytes can represent recorded events. Neither needs to become a replacement topology.

Builder construction is explicitly required and produces the same Topology; it is not a second execution model. A useful grouping function, failure-handling function or protocol can express actual component behavior without introducing a new primitive. They must be judged by that role.

**The main removable structure is the repeated loss and reconstruction of component identity and behavior.** The present code repeatedly turns components into descriptions, names and wrappers, then recovers behavior elsewhere. Removing that structure is more fundamental than trimming forwarding methods. No line-count saving or effort estimate is claimed by this inspection.

## 6. The refactor specification and execution process

This is the first defining document for the corrective refactor. The next artifacts follow the same discipline as the previous refactor:

1. **Exact target:** final object interfaces, constructor/builder examples, named methods, state placement and final file tree. Show one complete existing computation through those methods.
2. **Concrete change/removal map:** every current core symbol assigned retain, move, rewrite or delete against that target; identify obsolete representations and wrappers explicitly. No builder discovers the architecture during implementation.
3. **Epic and sprint breakdown:** dependency-ordered, bounded work with exact file/symbol scope and correctness checks. Builder context is kit AGENTS.md plus the self-contained card.
4. **Correctness review:** review the integrated target against the established semantics and explicit composition requirements; fold findings into a complete new document edition.
5. **Execution and audit:** implement the specified form, verify the known computation through it, and audit the actual file/object structure against the target. Propagate the resulting API changes through consumers as execution work, not as constraints on the core target.

Known defects are separately identified correctness work, not silently preserved as “behavior” or silently mixed into mechanical moves. Existing working behavior is evidence of the computation; current indirection is not an architectural requirement.

No claim of minimal effort, required full rewrite or deletion count is made before the exact removal map exists. What is settled is the system being expressed and the direction of the refactor. The work remaining is to specify and execute its software form.

[Current complete refactor specification](../superseded/edition-1/FINAL-2026-12-14-core-substrate-refactor-r1.md). The earlier r10 planning outline is superseded.
