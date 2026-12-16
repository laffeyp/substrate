# Grammar-first core correction — research edition 1

2026-12-14. Scope: why generate the corrected Substrate model using K2's updated grammar, and what that implies for the core refactor. No production changes.

**Yes: generate the grammar from the clarified ideas before revising the exact software target.** Kernel v17 contains substantial foundational semantics. The goal is to express that known computation directly, not to invent a new orchestrator or transcribe today's implementation into requirements.

## What happened originally

The retained records document vocabulary-before-implementation. [Sprint 000](../../../sprints/sprint-000-vocabulary-session.md) gates implementation on a signed vocabulary; [the initial rationale](../../../signals/0.1-rationale.md) calls its work a faithful transcription of kernel v15 and technical draft5. Its stale candidate header is superseded by its signed ratification and the locked JSON. The [archived blackboard](../../../archive/BLACKBOARD-to-2026-11-20.md) records Sprint 000 on June 12 followed by skeleton, storage and runtime work on June 13.

That supports **specification/design → vocabulary/reconciliation → implementation**. It does not establish that code structure was mechanically generated from the grammar, or that the grammar uniquely determined it. The same archive records an early oversized Runtime correction. These are retained project records; the available Git history does not independently reconstruct every June action.

The old grammar was useful: its rationale found missing lifecycle subject identity and rejected invented fields. But having eleven layers did not by itself keep every object and module faithful to the model. K2 adds useful explicit distinctions, including required versus observed rules and typed relations. We will use those distinctions rather than claim a different kit automatically prevents drift.

## What the foundation already provides

[Kernel v17](../../../../docs/specs/kernel_spec/v17.md) states the ordered append cycle, synchronous Views, Routes before Predicates, sealed inputs, control-event cascades, and replay. It explicitly describes human input streams as Producer-based topology patterns. These are strong inputs to the grammar.

It also contains wording now superseded by the Architect, including treating the persisted record as a separate ninth piece. Later technical/design representations are not authority for keeping a Bus-less Topology, Fragment or a special application-input bypass. The source hierarchy is explicit: current Architect decisions govern those structural corrections; founding semantics supply the computation; inspected code establishes observations, not automatically requirements.

## What we produce now

The [grammar candidate](../superseded/edition-1/grammar-r1) expresses the complete Topology, its actual parts and relationships, and Runtime.run(topology). Builder and direct construction produce that same composition. The Bus includes its saved history. Registration, Fragment and alternate application-event admission are absent from the required model. Lifecycle/control facts remain distinct from application Producer emissions.

The grammar must describe both behavior and structure. An event trace alone cannot prove that Topology owns its Bus or that Trigger refers directly to its Producer. The artifact contract therefore names those relationships alongside the append-cycle contract. No new runtime tags are needed merely to make the document look like a generic example.

## Refactor or rebuild

Do not preserve the current representation as a constraint. Do not discard working implementations merely because their current placement is wrong. Derive the exact target from the grammar, then classify current operations as retain, move, rewrite or delete. This may mean rebuilding core assembly and execution relationships while retaining correct encoding, persistence and computational behavior. The complete removal map determines that scope; neither a minimal-effort estimate nor a full-rewrite claim is established yet.

The order remains: reviewed model/grammar → exact API and final files → operation/removal map → epic and sprint cards → correctness review → implementation. Downstream compatibility does not choose the core shape. The old edition-1 plan remains preserved and reopened; its external-input exception prevents dispatch.
