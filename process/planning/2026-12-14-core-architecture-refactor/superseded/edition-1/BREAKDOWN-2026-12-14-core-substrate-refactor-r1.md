# Core Substrate refactor breakdown — edition 1

2026-12-14. Specification for core only; no production execution begun. Governed by FINAL-2026-12-14-core-substrate-refactor-r1.md, final-state-r1 and implementation-r1. Same document/ledger/card structure as the completed refactor; its paired UI epics are not copied into this scope.

## Execution rules

Stage in an isolated core checkout after freezing baseline. All downstream files remain untouched; their old imports may fail. They do not constrain this core target. A prepared source card is not a passing behavioral checkpoint. CR-070 seals coherent core imports; CR-090 proves complete core; CR-091 audits exact shape. No automatic main integration, release or global CI weakening.

Builders receive AGENTS plus their self-contained card. Size according to reasoning burden, not file count; escalate on diagnosed failures. Supervisor owns scopes, dependency transaction, complete documents, reference/historical evidence and integrated acceptance. No builder reads all planning documents.

## Epics

| Epic | Outcome | Cards | Gate |
|---|---|---|---|
| E0 | Baseline and isolation | CR-001 | Card-specific proof; later integration pending where stated |
| E1 | History and event contracts | CR-010, CR-020 | Card-specific proof; later integration pending where stated |
| E2 | Actual component behavior | CR-030, CR-031, CR-032 | Card-specific proof; later integration pending where stated |
| E3 | Bus, composition and execution | CR-040, CR-042, CR-050, CR-060 | Card-specific proof; later integration pending where stated |
| E4 | Coherent core source seal | CR-070 | Card-specific proof; later integration pending where stated |
| E5 | Core behavioral/type proof | CR-080, CR-081, CR-082 | Card-specific proof; later integration pending where stated |
| E6 | Installed core and final audit | CR-090, CR-091 | Core complete and exact target audited |

## Sprint execution order

| Sprint | Task | Prerequisites | Builder |
|---|---|---|---|
| [CR-001](implementation-r1/cards/CR-001.md) | Freeze core baseline and isolated execution workspace | specification/review | supervisor |
| [CR-010](implementation-r1/cards/CR-010.md) | Place history, domain errors and fixed event metadata | CR-001 | small |
| [CR-020](implementation-r1/cards/CR-020.md) | Implement typed events and direct subscriptions | CR-010 | standard |
| [CR-030](implementation-r1/cards/CR-030.md) | Make Producers own invocation and emission | CR-020 | standard |
| [CR-031](implementation-r1/cards/CR-031.md) | Make Views and Predicates actual typed components | CR-020 | standard |
| [CR-032](implementation-r1/cards/CR-032.md) | Implement direct Trigger, Route and Slot relationships | CR-030, CR-031 | standard |
| [CR-040](implementation-r1/cards/CR-040.md) | Make Bus own cycle, history and authoritative outcome | CR-010, CR-032 | standard |
| [CR-042](implementation-r1/cards/CR-042.md) | Place termination behavior on policy and Bus | CR-040 | standard |
| [CR-050](implementation-r1/cards/CR-050.md) | Compose the complete Topology and builder | CR-042 | standard |
| [CR-060](implementation-r1/cards/CR-060.md) | Reduce Runtime to execution facilities | CR-050 | standard |
| [CR-070](implementation-r1/cards/CR-070.md) | Seal core exports and remove retired sources | CR-060 | supervisor |
| [CR-080](implementation-r1/cards/CR-080.md) | Port core execution tests and add architectural regressions | CR-070 | standard |
| [CR-081](implementation-r1/cards/CR-081.md) | Verify history and core observation through new Bus home | CR-070 | standard |
| [CR-082](implementation-r1/cards/CR-082.md) | Enforce public type and structural contracts | CR-070 | standard |
| [CR-090](implementation-r1/cards/CR-090.md) | Prove coherent core and installed package boundary | CR-080, CR-081, CR-082 | supervisor |
| [CR-091](implementation-r1/cards/CR-091.md) | Independent full target audit and core close | CR-090 | supervisor |

Core acceptance does not claim downstream application compatibility. Once core closes, downstream impact is planned separately against the actual completed core. All current file operations and ownership are in FILE-OPERATIONS/SPRINT-SCOPE; dependency table is SPRINTS.
