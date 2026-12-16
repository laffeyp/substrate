# Core type system research and specification plan

2026-12-14 · Edition 1 · Research complete for the first bounded investigation; implementation not started.

Canonical understanding: [research edition 1](RESEARCH-2026-12-14-core-type-system-r1.md). Each later research/design edition is complete and incorporates corrections; preserve earlier editions under superseded when replacing them. Do not execute from a research document plus a separate corrections list.

## Epic 1 — Specify the relationships

**Sprint T1 — Evidence inventory.** Account for public exports and real consumers in core, examples, adapters, CLI, record/replay and UI session. Classify every relevant Any, bare type, cast, suppression and structural protocol: necessary heterogeneous boundary, unchecked domain relationship, serialized data, or unrelated application data. Produce current symbol/file inventory and a relationship matrix. For every row state its static check, runtime check and counterexample. Existing four negative tests and the three diagnostic failures are starting evidence, not exhaustive coverage.

**Sprint T2 — Authoring contract.** Specify exact Producer/Body/ContextBody, View/projection, Trigger/context/predicate, Route/Slot, Join, Initial and Fragment signatures. Prototype checker behavior outside production source with positive and negative examples. Resolve mixed-event dispatch without assuming arbitrary Struct unions can be decoded without a discriminator. Define fragment rebinding, external-event propagation and run-configuration omission. Confirm inference for producer outputs cannot silently widen away required constraints. Decide descriptive names with no reg/Reg shorthand.

**Sprint T3 — Execution and data contract.** Specify declaration preparation, per-run instance creation and per-firing state. Decide whether a distinct prepared representation is worth its cost; preserve once-per-run producer-state creation and fresh view behavior. Trace Event, envelope, canonical encoding, blob references, raw record readers and typed consumers. Specify validation, supported serialized values, schema lookup and precise adapter contracts. Inventory all callers of Registrable/to_registration before choosing compatibility policy.

Exit: every relationship has a complete enforceable contract; counterexamples are checked with the installed toolchain. No unexplained type-erasure hole or hidden state-sharing change.

## Epic 2 — Freeze the exact corrective refactor

**Sprint T4 — Target and migration edition.** Produce exact final file list, symbol-to-file map, import/export migration, consumer changes and compatibility treatment. Include core, tests, fixtures, tools and UI impacts. Separate naming moves from annotation changes and semantic fixes. State retained artifacts and any proposed revert explicitly. Candidate names in research are not an executable target.

**Sprint T5 — Correctness review and integrated edition.** Independent adversarial review checks conceptual fidelity, actual Python typing behavior, runnable examples, fragment composition, multi-event callbacks, per-run sharing, replay/record preservation and downstream package use. Give reviewers the planning context; execution builders subsequently receive only kit AGENTS.md plus a self-contained card. Fold findings into the next complete edition before execution. Review is about correctness, not approval theater or SDD style.

Exit: each implementation card has exact files/signatures/moves, bounded scope, prerequisites, observations and commands. No builder must invent architecture to complete a card.

## Epic 3 — Implement and propagate (not yet carded)

Execute semantic fixes with regression tests, core contracts/adapters, descriptive file organization and downstream consumer migration in dependency order determined by the frozen specification. Keep separate commits for behavior corrections and mechanically verifiable moves where dependencies permit. Use appropriately sized builders; escalate only on demonstrated difficulty. There is no commitment to parallel implementation before independent file scopes exist.

Acceptance must include:

- Positive and negative static API fixtures for every relationship, not merely green mypy on implementation files.
- Mixed-event trigger and route decoding; malformed projection factory rejection; namespaced fragment references, captured handles, slots and external declarations.
- Builder/direct-topology equivalence and repeated execution without leaked views, firing state or producer state.
- Existing library tests, import contracts, conformance and CI matrix; preserved canonical bytes, replay and record compatibility.
- UI type checks and session behavior through the same public library contracts. Hidden UI tests by default; no visual desktop takeover.
- Package-consumer checks coordinated with the separate packaging project; no release implied by this plan.
- An exact physical target audit and full-name scan, including stale documentation and canonical-home references. Working agreement contains historical kernel paths: reconcile current reference documentation as part of the specified migration, without rewriting historical blackboard entries.

## Present limits

The first research card proves specific gaps and explains the architecture. It is not a whole-repository type audit, a final file manifest, a completed corrective refactor, or release authorization. Source changes wait for the exact specification; current diagnostics remain recorded, not silently treated as fixed.
