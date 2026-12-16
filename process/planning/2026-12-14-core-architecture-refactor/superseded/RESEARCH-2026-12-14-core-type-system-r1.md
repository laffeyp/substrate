# Core Substrate: a type system that describes the orchestrator

2026-12-14 · Research edition 1 · Current synthesized document

Scope: Substrate's public authoring model, its execution representation and the relationship to Substrate UI. This is a new project following the completed paired refactor and UI organization follow-up. It does not reopen their execution cards. No production code is changed by this research.

Inspected baseline: Substrate `3e5e040c98ab60fda03cfb104e7338713cf87bfe`; UI `67c0089e` (main). Local checker: mypy 2.1.0. Evidence: [reproducible probe](edition-1/evidence/probe.py.txt), [captured results](edition-1/evidence/results.txt), and the existing typed-topology, builder-equivalence and registration tests (20 passed).

## 1. The governing requirement

The type system must express the actual relationships in Substrate. It must not merely decorate implementation details. Producer input and output, event schema, trigger context, view value, route destination and topology membership must remain coherent across authoring, preparation and execution.

Python can express much more of this than the present API does. The acceptance criterion is that the complete contract is enforced: statically where expressible, and explicitly at runtime for dynamic composition and data. An unchecked `Any`, cast or dictionary lookup is not evidence that a relationship holds. Each necessary dynamic boundary needs a named adapter, validation and a test.

This is an abstract computational orchestrator. The topology declares a computation; the runtime executes it through the ordered Bus append cycle. Session is a substantial consumer of that library, not an alternative runtime or a reason to move product-specific language analysis into Substrate.

## 2. Topology, registration, runtime and Bus

The current execution path is:

```text
Direct Topology(...)   or   TopologyBuilder(...).build()
                         |
                  same Topology value
                         |
                 Runtime.run(topology)
                         |
                 topology.to_registration()
                         |
        names + schemas + callback adapters + live views
                         |
          Runtime constructs Bus and ProducerSupervisor
                         |
      append record -> update views -> stage routes
                    -> evaluate triggers -> schedule work
```

The objects labelled `Registration` are another representation of the same computation, not a second topology underneath it. The docstring saying that the kernel sits below declaration describes an implementation dependency arrangement, and still names the former `declaration` module. It is poor conceptual documentation for the current layout.

`to_registration()` does useful work: resolves producer and view names, forms schema maps and subscriptions, supplies default policy/cooldown/termination, validates schemas, converts typed callbacks into runtime callbacks, constructs views, and obtains producer state. Runtime depends on the `Registrable` protocol's single method; this is structural interface conformance, not inheritance or a parent/child topology relationship.

However, registration mixes preparation with run instantiation. It contains mutable collections and live views. `p.state()` executes once per registration and its returned body is reused for that run's firings. Existing tests cover that sharing. A future immutable execution plan must not accidentally cache these instances across runs or call the state factory anew for every firing. Explicit firing policy objects are reused; mutable firing bookkeeping is created in the runtime. The source comment promising a fresh firing policy per run is therefore inaccurate.

**Why Topology has no Bus field:** Topology is a reusable declaration; a running Bus has queues, sequencing, record access and execution state. Runtime creates it for a run. Putting a live Bus into the declaration would blur that useful distinction. A topology operates over the Bus; that does not require a pre-existing Bus instance in its dataclass. Whether topology authors need a separate Bus configuration surface is a distinct API question, not justification for sharing live state.

The Bus is the active mechanism for ordered append and reaction; the record preserves what happened. The tape analogy is useful for the discrete execution history, but does not imply a mutable Turing-machine tape or make the entire graph execute simultaneously.

**Recommended direction to specify next:** retain one declarative topology and one runtime, with explicit preparation inside execution. First compare a better typed preparation adapter with a split between a prepared plan and per-run instances. Do not simply rename mutable Registration to an immutable-sounding ExecutionPlan. Do not expose a second authoring language. Removal of the adapter needs evidence that its schema binding and per-run semantics remain intact.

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
| Topology groups valid declarations | heterogeneous tuples and runtime checks | Keep heterogeneous collections without losing guarantees at construction; validate dynamic references |
| External event matches declared schema | external classes and runtime admission | Explicit schema/decoder validation; incoming bytes cannot be trusted by annotations |
| Runtime executes the prepared topology | Registrable and Registration | Accurate protocols, lifecycle/state ownership and controlled type erasure |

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

No full core/UI Any inventory is claimed by this first edition. The next specification must account for every relevant annotation and consumer, rather than optimize an Any count. No complete import-cycle analysis has yet established which local imports can move safely.

## 5. Fragment and builder are composition, not new engines

Fragment currently contains only producers, views, triggers and routes. `Topology.as_fragment()` drops initial work, termination, baseline and external declarations. That may be a useful partial-computation abstraction, but its omission policy must be deliberate and documented. A fragment is not independently runnable. Composing one requires the surrounding topology to supply run configuration and retain valid references.

Namespacing requires coherent rebinding, not just new name attributes. Producer references, view handles captured by callbacks, route destinations and event naming all need an explicit contract. The reproduced producer-reference failure is the first concrete case; it does not prove the other cases have been solved. Decide whether fragments are instantiated through a factory with handles, or transformed with a complete reference mapping, before specifying an implementation.

TopologyBuilder produces the same Topology. Tests cover equivalent execution records, snapshot behavior and returned handle identity. A search of Substrate src/tests and UI topologies/tests found builder use in its implementation/exports and equivalence tests, not in shipped topology callers in that searched scope. This is not grounds for removing it: builder and direct composition can remain two ways to construct the same object. Historical research and external consumers were not exhaustively inventoried.

## 6. What an envelope is

A producer emits a domain payload. The Bus gives it execution metadata: sequence, kind, schema, producer reference and time. That wrapper plus payload is an event envelope. `build_envelope` is simply the function assembling the seven fixed fields for persistence; it is not a special kind of typing.

There are distinct representations to type: producer payload, in-memory Event, serialized record envelope, and encoded bytes. `bus.py` already distinguishes memory payload from disk payload. Blob references and conversion rules mean that giving all of them one JSON alias without investigation would be wrong.

A fixed-field TypedDict or record type can improve the envelope contract; typed decoded payloads can improve callback contexts. Choose after tracing record readers, blob handling and canonical encoding. Annotations must not change persisted keys, schema identity, byte encoding or replay behavior. A cast asserts a type; it does not validate bytes. msgspec's conversion/decoding API supplies actual schema validation. Frozen Structs prohibit field reassignment but do not by themselves make all nested values deeply immutable. [msgspec API](https://msgspec.dev/api).

## 7. Names and file organization should expose these concepts

`reg` means registration; `ProducerKindReg`, `TriggerReg`, `RouteReg` and `InitialReg` abbreviate representation names. The user's direction is to use complete, descriptive names. First decide what these objects actually represent, then name their classes, variables and files accordingly. Do not blindly rename persisted IDs or keys along with Python identifiers. `Ctx` should likewise be assessed as `TriggerContext`, resolving the existing raw-context name collision explicitly.

`definition.py` is an implementation-category name. Candidate conceptual homes are `topology/topology.py`, `topology/fragment.py`, `topology/initial.py`, `producer/producer.py`, `view/view.py` and `trigger/trigger.py`. Keep trigger policies, cooldowns and context grouped under trigger; keep projection implementations grouped under view with descriptive names. These are candidates, not a final target manifest. Avoid making a new generic helpers/types folder that conceals the relationships again.

`view/standard.py` contains reusable projection implementations; it does not define a second kind of View. Separate the handle, projection behavior protocol and supplied projections in the explanation and eventual file map. `Trigger` appearing after its policies is legal Python, but a principal concept file should make its principal class easy to find. The mid-file imports with E402 suppressions deserve cleanup; historical extraction comments do not explain the current architecture.

PEP 8 places ordinary imports at the top. Function-local and TYPE_CHECKING imports can have real cycle, optional-dependency or initialization reasons. Do not turn that into either a blanket excuse or a blanket prohibition: identify each dependency and retain only demonstrated exceptions. [PEP 8 imports](https://peps.python.org/pep-0008/#imports).

## 8. Checker strength and the meaning of complete enforcement

The project already runs strict mypy. Strict is a bundle of checks, not a promise that explicit Any is forbidden; the diagnostic probe demonstrates acceptance of the bad View factory and termination value under installed mypy 2.1.0. Tightening configuration without establishing relationships would produce busywork. Add targeted positive/negative API examples and boundary tests first, then use stricter settings where they enforce that contract. Check configuration against the installed version, since the current online manual is newer. [mypy configuration](https://mypy.readthedocs.io/en/stable/config_file.html).

Static typing can check callback argument/result relationships and decoded value access. It cannot alone prove every dynamically collected producer belongs to a topology, that arbitrary incoming data conforms, that a run terminates, or that replay preserves bytes. Those remain explicit validation and behavioral contracts. The goal is no unacknowledged gap between the conceptual model and enforcement, not a claim that annotations replace execution tests.

## 9. Boundaries and next specification

Substrate owns the reusable contracts, runtime, Bus and generic adapters. UI's `topologies/session` implements them using imported library types; its runtime setup already constructs the library Runtime. Session-specific capabilities, language analysis and application lifecycle remain in UI. The separate package-boundary project must eventually verify the typing contract through built packages, not just neighboring source trees.

The next design edition must include: a complete relationship/enforcement table, exact signatures, every final filename and symbol move, every Any's disposition, per-run/per-firing ownership, migration of real consumers, compatibility treatment and a correctness acceptance matrix. Known semantic defect fixes must be identified separately from mechanical naming/annotation changes. Only then can implementation cards be fully specified. [Phased plan](PLAN-2026-12-14-core-type-system-r1.md).

Independent read-only correctness review confirmed the translation's value, the ProducerShape mismatch and the per-run state-sharing constraint. Those findings are integrated here; there is no separate corrections document to reconcile.
