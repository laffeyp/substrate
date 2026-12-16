# Core Substrate corrective refactor

The core already exists. The refactor moves that code onto the signatures and module layout in `final-state-r3/`. That target is specified. There is no sprint queue.

Grammar r3 is a candidate description of the same core. It is not the source the change is cut from. Grammar r4 has been removed.

`implementation-r3/cards/` is not ready and is not how this refactor is done. `leaf-sprints/` has been removed.

**Before implementation:** Phase A/B — `GUIDE-2026-12-15-implementation-translation.md`, `BREAKDOWN-2026-12-15-core-refactor-execution.md`, `PLACE-QUEUE-2026-12-15.md`. Sprint cards live under `substrate/process/sprints/2026-12-15-core-architecture-refactor/`. The job is translation from ledgers to k2-beta cards, then cards to code.

Topology composes its Bus and its computational pieces. `Runtime.run(topology)` executes that object. Bus owns history. Application input is a Producer emission. Registration, Fragment, and Frame as a domain type come out.

## What specifies the change

These files, read against the current source:

- `final-state-r3/API.py.txt` — 673 lines. Every class and function of the finished core, with arguments and return types. The bodies are stubs. A comment names the file that owns each one.
- `final-state-r3/AUTHORING.py.txt` — 101 lines. One topology written against that API: a human Producer, a queue-backed Producer, and the same topology built directly and through `TopologyBuilder`.
- `final-state-r3/TREE.md` — the resulting file list. 153 target paths.
- `final-state-r3/MODULE-MOVES.tsv` — 62 core modules. Each row is the current module and the module it becomes. A blank new module means the module is removed: `topology.registration`, `runtime.external_event`, `runtime.producer_supervisor`, `runtime.trigger_firing`, `runtime.run_terminator`, and `_support`. 42 modules change path. 13 keep the same name.
- `final-state-r3/SYMBOL-MOVES.tsv` — 342 declarations. The action is move (175), rewrite (125), or remove (42).
- `final-state-r3/OPERATION-MOVES.tsv` — 29 behaviors that change owner or are deleted. `Topology.to_registration`, `Topology.as_fragment`, `Fragment.namespaced`, `Runtime.inject_event`, `append_at_rest`, `Event.from_envelope`, and `Bus.append_envelope` are deleted. `ProducerSupervisor._producer_task` becomes `ProducerInvocation.execute`. `Bus.stage_routes` becomes `Route.stage`.
- `final-state-r3/REFERENCE-UPDATES.tsv` — 116 import paths to retarget.
- `final-state-r3/TARGET-SYMBOLS.tsv` — the 341 names on the far side of the symbol ledger.
- `final-state-r3/substrate-import-contracts.toml` — the allowed core roots, and the names that must be absent: `Registration`, `Fragment`, `to_registration`, `inject_event`, `append_at_rest`.

`final-state-r3/FILE-STATE.tsv` is a freeze of the whole checkout. 19,735 rows, 19,575 of them `retain`, including assay records and bench logs. It does not describe the core change.

`final-state-r3/RESOURCE-COPIES.tsv` is two copies of the lifecycle schema. `final-state-r3/RESOURCE-EDITS.tsv` is four vocabulary-file edits.

## Also in this folder

- `FINAL-2026-12-14-core-substrate-refactor-r3.md` — the prose specification. The correctness review of that specification passed. The signature inventory above is the canonical API.
- `grammar-r3/` — the candidate grammar and the lifecycle schemas. Not the cut list for the code change.
- `implementation-r3/` — an earlier card set and the CR-001 baseline. The cards are not ready.
- `evidence-r3/` — static typing probes.
- `reviews/` — reviews of the specification.
- `research-and-design-rationale/` — the concept audit and the research that produced this target.
- `superseded/` — edition 1 and edition 2. Not an alternative plan.
