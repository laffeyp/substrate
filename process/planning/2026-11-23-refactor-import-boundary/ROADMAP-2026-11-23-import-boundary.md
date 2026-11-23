# ROADMAP: the import boundary in substrate-ui

*2026-11-23. Stage 0 of `../substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md`, serving the design in `../substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md`. One module in substrate-ui holds every substrate import, so a later rename changes one file, not many. App cards in `substrate-ui/process/sprints/` from 540; the contract-test card in `substrate/process/sprints/` as 358. The counts are re-taken at the requirements step: the sequence's 2026-11-09 figures — about 120 names over 29 substrate paths, eight non-test files, 47 test files — are two weeks old, and substrate-ui has moved from sprint 402 to 539 since.*

| Card | What | Closes when |
|---|---|---|
| 540 | `substrate_boundary.py` | the module at substrate-ui's root exports every substrate name substrate-ui uses; no other file changes yet |
| 541 | Non-test files import from the boundary | every substrate-ui non-test Python file imports substrate names only from `substrate_boundary`; build-table commands 1 to 7 pass |
| 542 | Test files import from the boundary | every substrate-ui test file imports substrate names only from `substrate_boundary`; the test suite passes |
| 543 | The import contract | an import-linter contract forbids importing substrate in any substrate-ui Python file but `substrate_boundary`; the Python held in strings in `handoff_live.ts`, `topologies_live.ts` and `fetch-python-runtime.sh` is listed as outside it |
| 358 | The contract test and its name list | substrate commits the list of names `substrate_boundary` imports and a test that imports every one; it fails if substrate drops a name substrate-ui needs |

The epic closes when substrate-ui's build-table commands 1 to 7 pass and both the import contract and the contract test pass. Each card closes with the Rubber Duck Pass over its run's events; a choice the paper leaves open is recorded on the BLACKBOARD, not settled in chat.
