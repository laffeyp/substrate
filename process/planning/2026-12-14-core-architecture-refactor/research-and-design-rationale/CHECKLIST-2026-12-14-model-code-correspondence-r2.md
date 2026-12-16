# Reusable software-shape and refactor checklist — edition 2

2026-12-14. Proposed acceptance checklist distilled from the completed paired refactor and current core correction. Companion: RESEARCH-2026-12-14-model-code-correspondence-r1.md. This is not evidence these checks already pass, and it does not add a reading burden to builders: supervisors embed applicable criteria in cards.

## Before choosing the shape

- [ ] Identify each area and its applicable architecture: desktop shell, UI, transport, library, custom computational model. Name the pattern and why it fits; do not force custom concepts into a familiar application template.
- [ ] Select current authoritative documents. Check versions, unincorporated amendments and contradictions. Verify claims against current source.
- [ ] State the model's nouns, relationships, operations, ownership and invariants. Include event sources, lifetimes, control facts and persistence.
- [ ] Map each concept to actual types, methods and module homes. Explain each implementation abstraction that has no direct conceptual counterpart. Remove duplicate authoritative representations.
- [ ] Demonstrate the public API with a tiny runnable topology and a second independent composition. Trace one full event cycle and a failure. Passing UI behavior alone is insufficient.

## Concept audit: named mistakes

- [ ] Reification/concept inflation: is a named thing an independent component, or merely an operation, value or representation of something already named? Describe the latter directly.
- [ ] Equivocation: does one word alternate between a live object, reference, serialized bytes, execution interval or state observation? Separate meanings explicitly.
- [ ] Redundant representation: is the same authoritative composition or metadata constructed twice? Keep one owner and justified encoding boundaries.
- [ ] Category error: distinguish pending emissions from accepted Events, identity references from executions, interfaces from additional instances.
- [ ] Overstated guarantee: distinguish shallow frozen metadata, isolated mutable copies, persisted immutable bytes, read-only author contracts and guarantees actually enforced by code.
- [ ] Obscured ownership: keep supporting mechanisms grouped beneath their actual owner. Do not make readers, writers or codec helpers peer computational primitives.
- [ ] Audit both prose and structured grammar, then propagate resolved distinctions through exact types, file/symbol maps, cards and acceptance tests. Preserve historical names only as identified provenance.

## Before implementation

- [ ] Specify every final file and principal declaration. Group related internals with their concept; eliminate misleading names and loose concept-specific helpers.
- [ ] Inventory current files/symbols. Decide retain, move, rewrite, remove or verified restoration for each scoped item. Use history to avoid needless edits; never assume a whole-commit revert is safe.
- [ ] Separate behavior preservation from explicit corrections. Show exactly how failures, cancellation, restart and persistent history behave.
- [ ] Specify epics, dependencies, exact file ownership and integration checkpoints. Say when temporary broken imports become coherent.
- [ ] Give each builder AGENTS plus one self-contained card. Check owned interfaces are embedded, not merely linked elsewhere. Size work/models to evidence.
- [ ] Have an independent reviewer inspect conceptual correspondence as well as internal consistency. In particular: does each claimed Producer actually execute and emit? Does the topology actually contain its pieces? Does the cycle operate through them?
- [ ] Integrate findings into one complete versioned final set. A newer Architect correction reopens readiness even if an earlier review passed.

## During execution and closure

- [ ] Check source dependencies, public/private boundaries, prohibited constructs, principal type homes and actual object identity—not merely filename matches.
- [ ] Run typed positive/negative construction tests and real ordered-event/lifecycle proofs. Verify invalid emissions and human input use the intended paths.
- [ ] Require a fresh author/model to build an unseen topology from public API and examples without core changes. Treat failure as authoring evidence to investigate.
- [ ] Audit actual filesystem against the entire target ledger. Detect extra/unmapped files, misplaced helpers, stale exports and empty/cache-only directories.
- [ ] Run appropriate installed-artifact and CI checks. Record all failures and fix them before merge; do not dismiss inherited failures.
- [ ] Record actual review/test scope and limits. Update the canonical final set, blackboard, superseded statuses and release/merge evidence.
- [ ] Convert each repeated structural failure into a focused regression or checklist criterion. Keep judgment-based review for properties the checks cannot establish.

Reference catalogue entry shape: problem; applicability; named principle/pattern; minimum working example; invariants; counterexample; executable checks; authoritative source; current version/status. A catalogue is a set of justified options, not automatic architecture by keyword.
