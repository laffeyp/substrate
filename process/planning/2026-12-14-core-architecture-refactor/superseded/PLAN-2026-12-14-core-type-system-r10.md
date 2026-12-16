> SUPERSEDED planning outline. The complete current specification is [FINAL edition 1](edition-1/FINAL-2026-12-14-core-substrate-refactor-r1.md), with its BREAKDOWN, final-state-r1 and implementation-r1.

# Core Substrate refactor plan

2026-12-14 · Edition 10 · Definition established; exact target and cards next.

Supersedes [edition 9](PLAN-2026-12-14-core-type-system-r9.md). Governed by the [defining document](../research-and-design-rationale/RESEARCH-2026-12-14-core-type-system-r10.md).

## Purpose

Refactor the already-defined Substrate computation into code that directly expresses its complete topology. Do not invent new execution semantics. Use the kernel append-cycle specification, technical writer specification, recorded decisions and working computation as evidence. Verify document claims against actual operations before relying on them; do not promote storage details or helper names into extra primitives. Current representations and downstream compatibility do not constrain the target.

Settled: the persisted record belongs to the Bus; Topology explicitly composes its actual components, including that Bus; Runtime.run(topology) executes that composition; builder and class construction yield the same complete object. Remove Registration and Fragment, duplicate component/context representations and displaced topology behavior. Types enforce the resulting direct relationships.

## Epic 1 — Exact target specification

**Sprint S1: Object and operation target.** Specify concrete classes, constructor arguments, builder operations, methods, references and state for each actual component. Map the known append cycle to those methods. Keep persisted history and its writer/reader implementation under the Bus relationship, not as another peer-level topology constructor component. Define the Runtime interface as execution of that composition. This specifies representation of established behavior; it is not semantic discovery.

**Sprint S2: Files and removal map.** Produce the complete final file tree and a current-symbol-to-target disposition: retain, move, rewrite or delete. Expand defining-document section 4 to every affected core operation, including duplicate factories/contexts, mixed supervisor/terminator/firing classes and nested wrappers. List exact deletions; do not infer code savings from class counts.

**Sprint S3: Type and correctness contract.** Specify exact generic/protocol signatures and positive/negative type examples. Map existing computation invariants to focused behavioral checks: ordering, as-of-event state, route-before-trigger, deferred producer starts, FIFO control cascades, failure, cancellation and termination. Identify any actual spec/code discrepancies and existing defects separately. Do not label the known semantics as undecided.

Exit: exact target interfaces, file tree, complete operation/removal map and acceptance matrix agree. No consumer compatibility veto on the core shape.

## Epic 2 — Review and executable breakdown

**Sprint S4: Correctness review.** Review the integrated specification against the known computation and explicit-composition requirements. Verify each proposed removal's behavior has its proper component expression. Incorporate findings into one complete edition.

**Sprint S5: Epic/sprint cards.** Break the approved-by-correctness target into dependency-ordered bounded cards, each with exact files/symbols, permitted changes and checks. Distinguish structural refactor work from named defect fixes. Builders receive kit AGENTS.md and a self-contained card; they do not design the missing architecture.

Exit: implementation requires execution of specified transformations, not reinterpretation of the system.

## Epic 3 — Implement and verify

Execute the cards, propagate API changes as necessary, verify the computation, and audit actual objects/files against the exact target. Keep the established cycle legible in code. Resolve failures and deviations against the specification; do not reinstate removed representations for convenience.

This edition authorizes planning work only. It does not claim that the exact target, full removal map, cards or implementation already exist. Consumer updates follow the core design and do not determine it.
