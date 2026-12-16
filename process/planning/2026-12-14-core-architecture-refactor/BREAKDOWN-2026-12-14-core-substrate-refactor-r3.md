# Core Substrate refactor breakdown — edition 3

2026-12-14. Complete core-only execution specification; production implementation has not started. Governed by FINAL-2026-12-14-core-substrate-refactor-r3.md, final-state-r3 and the integrated grammar-r3. This edition replaces edition 2 as a whole after the concept audit. It retains the same planning/ledger/card structure used for the completed paired refactor.

## Scope and execution rules

Stage in an isolated checkout after recording the actual baseline and dirty/untracked state. Supervisor carries this approved planning/resource bundle into staging explicitly; it is not assumed to be in HEAD. Downstream consumers remain untouched and do not constrain the target. Their old imports may fail until the separate downstream adaptation phase. No automatic merge, publication, package release or global CI weakening.

The target removes Registration, Fragment, external application injection and at-rest application appends. Ordinary typed Producers handle input in live, paused, idle and restarted execution. The Bus owns its history; Runtime executes actual components. New lifecycle records are @2 with vocabulary0.9; historical @1/0.8 evidence remains intact. WallClock execution rejects early; its missing scheduler and replay3b remain explicitly deferred. This does not claim support because a configuration flag exists.

## Builder handoff and sizing

Builders receive primary sdd-kit-k2-beta/AGENTS.md and one self-contained card. Scoped source/immediate interfaces are working material. The schema card additionally copies immutable supplied resource bytes through an exact materializer; it does not read the planning corpus as context. The supervisor retains architecture, global ledgers, history, blackboards and acceptance context. Source signatures and finite conditional rules are embedded in the owning cards.

Use a small builder for mechanical placement; CR-010 now uses a standard builder because exact event encoding is a boundary correction; standard builders for type/behavior contracts. Choose an available model in that tier at dispatch, increase reasoning/model size when a diagnosed failure shows insufficient capability, and decrease when repeated clean execution supports it. Never change the task contract or weaken checks to accommodate a model. HANDOFF-SIZES.tsv records actual card size; bounded task reasoning, not file count alone, decides sizing.

## Epics

| Epic | Outcome | Cards | Gate |
|---|---|---|---|
| E0 | Baseline and isolated staging | CR-001 | Source/resource snapshots |
| E1 | History, typed events and exact lifecycle schemas | CR-010, CR-020, CR-021 | Owned contracts and schema/version fixtures |
| E2 | Actual component behavior | CR-030, CR-031, CR-032 | Direct identity/input/projection/firing checks |
| E3 | Bus, policies, complete composition and execution | CR-040, CR-042, CR-050, CR-060 | Ordered lifecycle and Producer-only input |
| E4 | Coherent core source seal | CR-070 | Every target source imports; no retired representations |
| E5 | Core behavioral and type evidence | CR-080, CR-081, CR-082 | Test branches and structural/type assertions |
| E6 | Installed core and complete final audit | CR-090, CR-091 | Core acceptance and exact target audit |

## Sprint order

| Sprint | Task | Prerequisites | Builder |
|---|---|---|---|
| [CR-001](implementation-r3/cards/CR-001.md) | Freeze core baseline and isolated execution workspace | approved specification and execution authorization | supervisor |
| [CR-010](implementation-r3/cards/CR-010.md) | Implement exact event encoding and place Bus history storage | CR-001 | standard |
| [CR-020](implementation-r3/cards/CR-020.md) | Implement typed events and direct subscriptions | CR-010 | standard |
| [CR-021](implementation-r3/cards/CR-021.md) | Define exact lifecycle v2 schemas and historical decoding | CR-020 | standard |
| [CR-030](implementation-r3/cards/CR-030.md) | Make Producers own invocation and emission | CR-021 | standard |
| [CR-031](implementation-r3/cards/CR-031.md) | Make Views and Predicates actual typed components | CR-021 | standard |
| [CR-032](implementation-r3/cards/CR-032.md) | Implement direct Trigger, Route and Slot relationships | CR-030,CR-031 | standard |
| [CR-040](implementation-r3/cards/CR-040.md) | Make Bus own cycle, history and authoritative outcome | CR-010,CR-032 | standard |
| [CR-042](implementation-r3/cards/CR-042.md) | Place termination behavior on policy and Bus | CR-040 | standard |
| [CR-050](implementation-r3/cards/CR-050.md) | Compose the complete Topology and builder | CR-042 | standard |
| [CR-060](implementation-r3/cards/CR-060.md) | Reduce Runtime to execution facilities | CR-050 | standard |
| [CR-070](implementation-r3/cards/CR-070.md) | Seal core exports and remove retired sources | CR-060 | supervisor |
| [CR-080](implementation-r3/cards/CR-080.md) | Port core execution tests and add architectural regressions | CR-070 | standard |
| [CR-081](implementation-r3/cards/CR-081.md) | Verify history and core observation through new Bus home | CR-070 | standard |
| [CR-082](implementation-r3/cards/CR-082.md) | Enforce public type and structural contracts | CR-070 | standard |
| [CR-090](implementation-r3/cards/CR-090.md) | Prove coherent core and installed package boundary | CR-080,CR-081,CR-082 | supervisor |
| [CR-091](implementation-r3/cards/CR-091.md) | Independent full target audit and core close | CR-090 | supervisor |

## Preserve, move, rewrite and remove

Every current core source, top-level declaration and source operation is assigned in final-state-r3; FILE-OPERATIONS.tsv adds unique sprint ownership and method. Historical evidence is in HISTORY-EVIDENCE/RESTORATION-CHECKS. No whole-commit revert is selected: it would restore forbidden representation chains and unrelated changes. Correct encoding, integrity, recovery and stored fixture bytes are retained; their homes move under Bus history. Actual components, their relationships and execution boundaries are rewritten where the current code misrepresents them. Redundant registration/fragment/forwarding and special application-input authority are deleted. Exact target test names describe Producer input, not retired injection behavior.

Historical lifecycle records are read as their recorded version. Changes to producer provenance, conditional fields, consumed-contribution evidence and effective configuration are explicit @2 contracts; fixture histories are not retroactively edited. Updated expected behavior must cite the named model/schema correction.

## Proof and checkpoint rules

Before CR-070, an owned source implementation may be prepared while cross-component imports remain unresolved. That is pending integration proof, never a runtime pass. CR-070 requires the entire core source surface; CHECKPOINTS.tsv lists only future tests/tools/docs as allowed absences. CR-080/081/082 may run independently after that source seal; the full check_core command waits for all three at CR-090. CR-090 builds and installs a local wheel outside the checkout, verifies the packaged lifecycle schema and a synthetic recorded run. CR-091 independently audits every target file/symbol/relationship and recorded result, not a sample.

The planning evidence proves source/schema inspection and typed feasibility only. It does not substitute for execution. All builder closures report exact commands, outcome and observation domain. Resource hashes are verified before copying. Full core completion is separate from downstream/project-wide CI acceptance.

## Concept-audit corrections

The integrated edition removes Frame/envelope as independent concepts, names pending lifecycle emissions honestly, separates invocation from identity data, replaces sealed-input language with canonical-copy isolation, and distinguishes recorded-byte immutability from callback payload access. Producer code metadata does not claim verified identity. Saved history has one Bus-owned facade. Exact storage guarantees and failure cases are embedded in the owning cards, not deferred for builders to design. Historical wire keys remain explicitly qualified compatibility spellings. See research-and-design-rationale/CONCEPT-AUDIT-2026-12-14-r1.md.
