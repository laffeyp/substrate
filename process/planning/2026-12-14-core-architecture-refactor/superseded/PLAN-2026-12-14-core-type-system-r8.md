# Core Substrate: establish the correct model

2026-12-14 · Edition 8 · Architecture definition in progress; no implementation plan yet.

Supersedes [edition 7](PLAN-2026-12-14-core-type-system-r7.md). Governed by the [current research document](RESEARCH-2026-12-14-core-type-system-r8.md).

## Objective

Define the correct core Substrate model. Correctness is the sole criterion at this stage. Existing consumers, compatibility, behavior preservation, migration cost and code retention do not determine the architecture.

Settled: explicit and behaviorally complete Topology, including its Bus; Runtime.run(topology); equivalent builder and class construction; no Registration or Fragment or renamed substitute. Typing expresses the model after its semantics are established.

## 1. Define the components

For Bus, Event, Producer, View, Predicate, Trigger, Route/Slot, initial work and termination: specify what each is, its operations, state, inputs/outputs and references. Establish which are primitives and which are compositions or associated values. Assign behavior by what it means, not by its current source file.

Use research section 8 to reject duplicate Producer/View/Route/context representations, registration-only factory/lowering wrappers, raw/typed dual APIs and the embedded wrapper stack. Treat Join as a composed behavior rather than an extra primitive. Separate genuine behavior from class names that currently conceal it.

Deliverable: a complete component contract, with no computational relationship left to an unnamed helper.

## 2. Define composition and execution together

Construct a complete topology and walk a small computation step by step. Show the actual object references and the component operation responsible for every transition from initial work through emission, append, projection, routing, triggering and termination. Settle ordering, concurrency, reentrancy, failure and cancellation semantics. Also settle the distinction between same-topology composition and nested execution, pending payload versus ordered Event, and external input while execution is stopped. The current record-polling and at-rest append implementations are not semantic authority.

Deliverable: one coherent object model and execution trace. Revise either until they agree.

## 3. Establish Runtime's exact job

Derive the execution facilities the complete topology requires. Define Runtime's interface and distinguish its mechanics from component behavior. Do not assume ProducerSupervisor or any existing helper survives. No event-flow or policy semantics may be supplied by an external layer to compensate for incomplete topology components.

Deliverable: precise Topology/Runtime boundary, including activation, state lifetime and result semantics.

## 4. Express the model in Python

Specify direct class construction and builder construction of the same complete topology. Define signatures and types for actual relationships. Use small isolated examples to check that Python can express those contracts; change the representation if it fails to express the model faithfully.

Deliverable: concrete construction examples, signatures, type relationships and dynamic validation rules. No registration translation or partial topology representation.

## 5. Review conceptual correctness

Review the complete definition against its own computational semantics. Check every component, connection, transition and state lifetime. Test counterexamples to ordering, invalid connections, failure, composition and termination. Integrate corrections into the next complete document edition.

Acceptance: the model directly expresses the orchestrator and its execution, without unexplained indirection or displaced topology behavior. Compatibility with existing code is not an acceptance condition.

## After the model is correct

Only then define final files and implementation work. Propagation through the rest of the codebase follows that model; it does not participate in deciding the model. No estimate of retained code, rewrite size or migration effort is required to complete this architectural work.
