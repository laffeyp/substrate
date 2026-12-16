# Exact core refactor specification

Status: complete. Planning and bounded feasibility probes only; no production implementation.

Authority: latest Architect directives and research edition 10. Exact document structure comes from sibling substrate-ui/process/planning/2026-12-13-substrate-and-substrate-ui-refactor/ final executed definition r6, breakdown r5, final-state-r5 and implementation-r5. Their historical architecture is not the target.

Deliverables: complete FINAL and BREAKDOWN editions; exact TREE/file/symbol/module/resource/reference contracts and inventory verifier; execution cards and scope/operations/dependency/checkpoint/history/restoration/handoff/correctness tables with verifier; integrated independent correctness review; current index and append-only blackboard updates.

Scope: core Substrate components, Bus history, Runtime, core export surface and dedicated core verification. Concrete examples, packaged topologies, model/tool adapters, CLI consumers and Substrate UI are downstream and do not constrain this target. No source compatibility shim. Do not implement downstream changes now.

Acceptance: every tracked core source file and top-level symbol accounted for against fixed HEAD, exact target paths, actual signatures and behavior/state contracts; cards self-contained with AGENTS only; finite source scope per card; validators prove coverage and dependency consistency; actual type probes retained; independent correctness findings incorporated. Statements of future runtime checks must not claim execution. No speculative full-test/CI pass.
