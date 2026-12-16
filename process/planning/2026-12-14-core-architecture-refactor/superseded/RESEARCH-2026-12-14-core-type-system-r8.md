# Core Substrate: the correct computational model

2026-12-14 · Research edition 8 · Current working document

Supersedes [edition 7](RESEARCH-2026-12-14-core-type-system-r7.md).

## 1. The goal and the standard of correctness

Define core Substrate correctly on its own terms: what it is, what its parts are, how they compose, and how the resulting computation runs.

**Correctness of that model is the only design criterion at this stage.** Existing implementation, consumers, compatibility, migration cost and the amount of code that survives do not constrain it. Working end to end does not establish conceptual correctness. Existing code can be discarded where the correct model requires it.

The type system will express and enforce the resulting relationships. It cannot supply the missing architectural definition. Naming, file organization and implementation follow that definition too.

This document is the evolving definition. It distinguishes settled requirements from questions that still need an exact answer. It does not claim that a slogan or a list of nouns is a complete design.

## 2. Settled architectural requirements

Substrate is an abstract computational orchestrator. Its architecture is **Topology and Runtime**.

**Topology is explicitly composed of all its parts and their relationships, including its Bus. Its object representation is that composition.** The parts are actual computational components with behavior, not inert descriptions whose relationships are implemented somewhere else.

**Runtime.run(topology) runs that topology.** Runtime does not complete an incomplete topology, reconstruct it in another representation, or become the hidden implementation of the topology's computational relationships.

Builder construction and direct Python class construction produce the same complete Topology. Each part has an explicit construction operation or argument and an identifiable place in the resulting object. Defaults construct actual parts within that composition; they do not make parts implicit or optional. The exact signatures must express the model directly.

There is no Registration, Registrable, to_registration or replacement executable topology representation. There is no Fragment, as_fragment or renamed partial-topology container. Pass and compose the actual topology.

The Bus belongs to the topology. Producer emission into it, event admission and append, projection, routing, triggering and the resulting computation belong to the topology's pieces. Extracting those operations into another class does not change what they are.

## 3. Define each part by its actual job

The following is the working definition of the named pieces. It is a construction requirement, not merely explanatory vocabulary. Each row needs exact behavior, state and relationships before the model is complete.

| Part | Computational role | Relationships that must be explicit |
|---|---|---|
| Bus | Admit events and advance the ordered append-and-reaction cycle | Producer emission; Event ordering; View updates; Route and Trigger evaluation; the event history |
| Event and its schema | Express a fact in the computation with a defined payload shape and event identity | What a Producer emits; what subscriptions observe; what the Bus records |
| Producer | Perform a computation on an input and emit its outputs into the topology's Bus | Input type and source; output schemas; Bus connection; lifecycle |
| View | Maintain a projection of the topology's event history | Subscription; update operation; projected value and its type |
| Predicate | Decide a condition over the specified event/context and projected state | Inputs it observes; boolean result; the Trigger that uses it |
| Trigger | Determine when a Producer is invoked and with what input | Subscribed events; Predicate; firing policy; target Producer; input construction |
| Route and input slot | Transform an observed event into staged input | Event schema; transformation; destination slot and its value type; consuming computation |
| Initial work | Specify how computation begins | Actual Producer and its input within this topology |
| Termination policy | Decide when the computation stops, pauses or requests cancellation | Topology state observed; decision; effects on its Producers and Bus |

This table is not a declaration that any of these details may be hidden behind runtime glue. The next definition must make their relationships executable and directly inspectable in the composed object.

It must also establish which of these are primitive components and which are explicit compositions or associated values. That distinction must follow their semantics, not current file placement. No additional abstraction is justified merely because an existing class has a name.

## 4. Define one complete execution cycle

A correct model must explain a computation one discrete step at a time. The Bus's history records what happened; a graph picture alone does not explain execution.

The working sequence to make precise is:

1. Initial work identifies a Producer and its input.
2. The Producer performs its computation and emits a payload through its connection to the Bus.
3. The Bus admits and orders the event and records it.
4. The subscribed Views update their projections.
5. Routes transform the event and stage values in their declared slots.
6. Triggers evaluate their conditions and firing rules against the appropriate event and state, then determine subsequent Producer invocations.
7. Those Producers emit further events through the same topology relationships.
8. The topology's termination behavior determines whether computation continues, pauses or ends.

The precise semantics are still to be specified. In particular: when conditions observe state; how concurrent emissions become ordered; when new producer work may begin; how events produced during processing enter the cycle; how failure and cancellation interact with ordering; and when termination is evaluated. These are questions about the correct computation, not requirements to reproduce incidental implementation behavior.

For every step, specify:

- The actual component and operation responsible.
- Its inputs and outputs, including their types.
- The state it reads and changes.
- The next relationship it activates.
- Its failure behavior.

No arrow in this sequence may be explained only by “some runtime helper forwards it.” The involved topology components must implement the relationship.

## 5. Define the Runtime boundary from the complete topology

Runtime runs the composed computation. Its exact responsibilities must be derived after the topology's behavior is explicit, rather than inferred from code currently stored under runtime/.

Questions to settle:

- What execution facility does a Producer need to run, and how does it obtain that facility without giving away its Bus relationship?
- Which mechanics of asynchronous execution, waiting and cancellation belong to Runtime, and which decisions and event consequences belong to the topology's components?
- How does Runtime begin, drive and finish execution of the topology without constructing missing computational parts?
- How are execution resources and live state established for components already present in the topology?
- What does Runtime return, and how is that result related to the topology's outcome?

**ProducerSupervisor is not an accepted architectural unit.** Its current responsibilities must not be assigned wholesale to either side. Producer output reaching the Bus is topology behavior. Task-handle management may be an execution facility, but that does not make event flow, budget semantics or lifecycle consequences Runtime's job. The correct model decides whether any such helper should exist at all.

Likewise, Runtime's need to execute work does not justify Registration. Internal bookkeeping must refer to the actual components; it cannot become a second composition that replaces them.

## 6. Composition, state and identity

The complete object model must answer these questions directly:

- How is the topology's Bus supplied and connected to every participating component?
- How are components and event kinds identified, and how are their references checked?
- Which state belongs to each component, and which state belongs to one execution?
- What does running a topology more than once mean? Is reuse, resetting or explicit instantiation part of the model?
- What does composing actual topologies mean for their Buses, initial work and termination? Define that operation before assuming that flattening lists is composition.
- How does external input become an event through the topology's own admission boundary?
- How do a Producer's failure or cancellation become facts in the computation?
- How do record persistence and restoration relate to the Bus and the topology's state?

These questions do not reopen explicit composition or introduce Fragment again. They require the complete Topology to have coherent semantics. The representation and the thing represented must agree.

## 7. Types express the established relationships

Once the operations and composition are defined, the type contracts must reflect them:

| Relationship | Required type-level meaning |
|---|---|
| Producer input and output | Its invocation accepts its input type; emitted payloads satisfy its output schemas |
| Trigger and Producer | The Trigger's input construction produces the target Producer's input |
| Event and callback | A callback receives the actual payload type of the event it handles |
| View and read | Reading a particular View returns that View's declared value type |
| Route and slot | The transformation result satisfies the destination slot's value type |
| Predicate and context | The Predicate sees exactly the event/state interface its condition requires |
| Component and topology | Construction establishes the actual component references and Bus relationships |

Python generics can express correlated input/output types; protocols can express required behavior. Static types and explicit validation must together enforce the model wherever composition or input is dynamic. Any type erasure must be explained at the specific boundary; it cannot silently remove a relationship. [Python generics](https://typing.python.org/en/latest/spec/generics.html), [protocols](https://typing.python.org/en/latest/spec/protocol.html).

A generic such as View[T] is useful when T genuinely specifies the value obtained by reading that View. Annotation counts, a green checker or replacing Any mechanically do not establish a correct architecture.

## 8. Core indirection audit: what else should disappear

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

Remove the stacked wrapper model and registration special case from the core design. Define actual topology composition first: how Buses, initial work, termination and outputs relate. If executing a separate nested run is a required operation, express that operation directly through the real topology/Producer contracts. Do not let this existing wrapper stack or record-polling implementation define composition by default. This does not establish that separate-run export and same-Bus composition are identical; their semantics must be explicit.

### C. Additional semantic gaps, not excuses to delete real behavior

**Event naming currently hides different admission cases.** `runtime/payload_resolution.py` calls one pending wrapper Lifecycle, but `Runtime.inject_event` also puts ordinary external events in that wrapper. `resolve_pending` has a branch for non-reserved Lifecycle kinds precisely because the name does not identify the actual case. Define producer emission, external admission and lifecycle facts accurately; remove the catch-all wrapper's false meaning. A pre-append payload and an ordered Event may legitimately differ because ordering has not happened yet. That difference must describe real state, not duplicate the topology.

**Ambient Runtime access hides a dependency.** `runtime/run_result.py` exposes current_record_root through CURRENT_RUNTIME and a private Runtime field. It is not a topology primitive. The correct model must explicitly decide what execution/record access a component receives rather than treating ambient access as its unstated contract. The same applies to Bus/terminator back-references to Runtime private state.

**External input currently has a separate record-writing path.** `append_at_rest` in runtime/external_event.py can build and append record frames without the live Bus. This is a substantive semantic question: what is an external input while a topology is not running, and when does it become an admitted event? The correct Bus/event model must answer it. Do not preserve a second append authority simply because the helper exists, or silently assume offline input already underwent the topology's append cycle.

### D. What this audit does not call meaningless

The removal criterion is unnecessary mediation or a false computational concept, not the mere existence of another Python class or function. Actual schema validation, ordering, typed payloads, projections, subscription selection, task execution, persistence and failure semantics need precise definitions. A dispatch index can reference actual components; encoded bytes can represent recorded events. Neither needs to become a replacement topology.

Builder construction is explicitly required and produces the same Topology; it is not a second execution model. A useful grouping function, failure-handling function or protocol can express actual component behavior without introducing a new primitive. They must be judged by that role.

**The main removable structure is the repeated loss and reconstruction of component identity and behavior.** The present code repeatedly turns components into descriptions, names and wrappers, then recovers behavior elsewhere. Removing that structure is more fundamental than trimming forwarding methods. No line-count saving or effort estimate is claimed by this inspection.

## 9. What constitutes a sufficient definition

Before implementation planning, this document and its concrete specification must provide:

- An exact definition of every component, including its behavior and state.
- A complete object composition showing actual references between those components.
- Direct Python construction and builder construction of that same object.
- A complete execution trace with a named component operation at every transition.
- An explicit Runtime interface whose responsibilities follow from that trace.
- Clear semantics for state lifetime, event ordering, failure, termination and composition.
- Type contracts and validation rules that express those semantics.

The review question is: **Does this model directly and coherently express the abstract computational orchestrator?** If not, revise the model. Do not defend it through existing code, downstream cost, historical precedent or the fact that the application works.

Implementation layout and the amount of existing code retained will follow the correct model. Consumer migration and implementation effort are outside this document's current work. Their absence is intentional, not an unfinished acceptance condition.

[Current design work plan](PLAN-2026-12-14-core-type-system-r8.md). Earlier investigations remain in superseded editions as historical evidence; they do not constrain this definition.
