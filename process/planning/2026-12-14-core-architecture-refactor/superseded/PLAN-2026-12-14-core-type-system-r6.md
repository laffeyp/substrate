# Core topology architecture correction: research and specification plan

2026-12-14 · Edition 6 · Research complete for the first bounded investigation; implementation not started.

Canonical understanding: [research edition 6](RESEARCH-2026-12-14-core-type-system-r6.md). Each later research/design edition is complete and incorporates corrections; preserve earlier editions under superseded when replacing them. Do not execute from a research document plus a separate corrections list.

Supersedes [plan edition 5](PLAN-2026-12-14-core-type-system-r5.md).

Governing definition: **Topology is explicitly constructed from all its named parts and relationships, including its Bus. Its object representation is that composition. `Runtime.run(topology)` executes it directly.** Every part must be explicit in construction and identifiable in the resulting object. Builder and class construction are equivalent routes to that object. This is non-negotiable; defaults, activation timing and internal indexes cannot weaken it. Remove Registration, Registrable, to_registration and the parallel registration component records entirely; no renamed equivalent. Remove Fragment, Topology.as_fragment and Fragment.namespaced; pass/compose the actual Topology, without a partial substitute. Topology components implement their own computational relationships, including producer emission into the Bus. Existing helpers mix responsibilities; classify their operations individually. Typing follows and enforces this architecture.

## Epic 1 — Specify the complete topology and its relationships

**Sprint T0 — Concept-to-object contract.** Inventory every named topology constituent and its relationships. Specify complete Python class-construction and builder examples, each explicitly composing every named part. Produce a table mapping every part to its constructor argument, builder operation, resulting object member/reference and execution use. Include its Bus and show how any defaults construct actual components in the same object. Prove builder equivalence for component relationships, not just output records. Distinguish conceptual membership from activation lifetime. Trace the existing Runtime/Bus back-reference, task supervision, policy execution and record access. Topology construction supplies its Bus and the pieces implement the actual computation. Expand the research operation map across all core source; trace initial invocation through emission, append, views, routes, triggers, subsequent invocation and termination. For each operation name its topology component, method, state, and retain/move/simplify/delete disposition. Separate any Runtime execution facilities only after this mapping; do not assign mixed helpers wholesale to Runtime. Eliminate the independent producer-to-Bus forwarding layer. Produce a current-to-target responsibility map showing what moves, what disappears and which internal mechanisms remain. Trace the origin of registration before claiming a historical necessity or optimization. Reject a bus field that execution ignores and a new container that merely renames the old indirection.


**Sprint T1 — Evidence inventory.** Account for public exports and real consumers in core, examples, adapters, CLI, record/replay and UI session. Classify every relevant Any, bare type, cast, suppression and structural protocol: necessary heterogeneous boundary, unchecked domain relationship, serialized data, or unrelated application data. Produce current symbol/file inventory and a relationship matrix. For every row state its static check, runtime check and counterexample. Existing four negative tests and the three diagnostic failures are starting evidence, not exhaustive coverage.

**Sprint T2 — Types enforce the corrected composition and behavior.** Derive types from the complete topology contract, including the Bus/component relationship. Specify exact Producer/Body/ContextBody, View/projection, Trigger/context/predicate, Route/Slot, Join, Initial and Topology signatures. Prototype checker behavior outside production source with positive and negative examples. Resolve mixed-event dispatch without assuming arbitrary Struct unions can be decoded without a discriminator. Specify migration of every Fragment consumer to actual topology composition, including external-event, initial-work and termination behavior. Remove fragment conversion/rebinding; do not redesign it. Confirm inference for producer outputs cannot silently widen away required constraints. Decide descriptive names with no reg/Reg shorthand.

**Sprint T3 — Execution and data contract.** Specify how Runtime executes the complete Topology directly, activating its components and maintaining per-run/per-firing state. Remove Registration, Registrable, to_registration and the parallel registration records. Map every field, callback and consumer to the actual topology components or Runtime execution operations; do not create a replacement intermediate topology model. Internal lookup/serialization operations must not replace the topology with another composition; preserve once-per-run producer-state creation and fresh view behavior. Trace Event, envelope, canonical encoding, blob references, raw record readers and typed consumers. Specify validation, supported serialized values, schema lookup and precise adapter contracts. Inventory all callers of Registrable/to_registration and specify their migration to direct Topology use. Compatibility planning must not preserve the removed model as the execution architecture. Estimate effort from this inventory; do not assume either a trivial edit or a necessary abstraction.

Exit: every relationship has a complete enforceable contract; counterexamples are checked with the installed toolchain. No unexplained type-erasure hole or hidden state-sharing change.

## Epic 2 — Freeze the exact corrective refactor

**Sprint T4 — Target and migration edition.** Produce exact final file list, symbol-to-file map, import/export migration, consumer changes and compatibility treatment. Include core, tests, fixtures, tools and UI impacts. Separate naming moves from annotation changes and semantic fixes. State retained artifacts and any proposed revert explicitly. Candidate names in research are not an executable target.

**Sprint T5 — Correctness review and integrated edition.** Independent adversarial review checks conceptual fidelity, actual Python typing behavior, runnable examples, complete topology composition without Fragment, multi-event callbacks, per-run sharing, replay/record preservation and downstream package use. Give reviewers the planning context; execution builders subsequently receive only kit AGENTS.md plus a self-contained card. Fold findings into the next complete edition before execution. Review is about correctness, not approval theater or SDD style.

Exit: each implementation card has exact files/signatures/moves, bounded scope, prerequisites, observations and commands. No builder must invent architecture to complete a card.

## Epic 3 — Implement and propagate (not yet carded)

Execute semantic fixes with regression tests, core contracts/adapters, descriptive file organization and downstream consumer migration in dependency order determined by the frozen specification. Keep separate commits for behavior corrections and mechanically verifiable moves where dependencies permit. Use appropriately sized builders; escalate only on demonstrated difficulty. There is no commitment to parallel implementation before independent file scopes exist.

Acceptance must include:

- Every named part maps to an explicit construction argument or builder operation, a component/member/reference in the resulting Topology, and its actual use in execution. No omitted, implied-only or decorative component.
- No Fragment/as_fragment/Fragment.namespaced or renamed partial topology container in the target. Every caller migrated; initial work, external events and termination preserved explicitly.
- No Registration/Registrable/to_registration or parallel registration component records in the target execution model. No renamed substitute. Each former responsibility has a topology or Runtime destination.
- Topology components implement the complete computational/event-flow cycle. No independent Runtime supervisor forwards producer payloads, supplies trigger/route relationships or implements missing topology policy semantics.
- Every inspected helper operation has a component/facility destination and retain/move/simplify/delete disposition. Any retained Runtime task mechanics are separated from topology behavior. Verify the cycle by method/state trace and behavioral tests.
- Both construction APIs yield the same complete composition. Defaults instantiate real composed parts. Runtime does not invent missing parts or consume a substitute registration topology.
- Positive and negative static API fixtures for every relationship, not merely green mypy on implementation files.
- Mixed-event trigger and route decoding; malformed projection factory rejection; preserved component references, captured handles, slots and external declarations when composing complete topologies.
- Builder/direct-topology equivalence and repeated execution without leaked views, firing state or producer state.
- Existing library tests, import contracts, conformance and CI matrix; preserved canonical bytes, replay and record compatibility.
- UI type checks and session behavior through the same public library contracts. Hidden UI tests by default; no visual desktop takeover.
- Package-consumer checks coordinated with the separate packaging project; no release implied by this plan.
- An exact physical target audit and full-name scan, including stale documentation and canonical-home references. Working agreement contains historical kernel paths: reconcile current reference documentation as part of the specified migration, without rewriting historical blackboard entries.

## Present limits

Research proves specific gaps and records the corrected architectural definition. T0 must settle the exact object model before implementation planning can be complete. It is not a whole-repository type audit, a final file manifest, a completed corrective refactor, or release authorization. Source changes wait for the exact specification; current diagnostics remain recorded, not silently treated as fixed.
