# Place-wave queue — MODULE-MOVES translation order

2026-12-15. Each line is **one place sprint** (≤2 files, one concept) unless `batch` notes a logged atomic exception. Sprint ids match `process/sprints/2026-12-15-core-architecture-refactor/`. **Card** column: `—` = not written, `draft` = on disk, `closed` = built entry.

Ledger: `final-state-r3/MODULE-MOVES.tsv`.

## E0

| Sprint | Card | MODULE-MOVES row | Move |
|---|---|---|---|
| 530 | draft | — | Baseline worktree (not a MODULE row) |

## E1a — file ↔ package collisions (must be first)

| Sprint | Card | old_module | new_module |
|---|---|---|---|
| 531 | draft | `event` | `event.event` |
| 532 | — | `bus` | `bus.bus` |
| 533 | — | `route` | `route.route` |

## E1b — new concept packages from `_support`

| Sprint | Card | old_module | new_module |
|---|---|---|---|
| 534 | — | `_support.errors` | `errors.errors` |
| 535 | — | `_support.kinds` | `event.kinds` |
| 536 | — | `_support.limits` | `bus.limits` |
| 537 | — | `_support.names` | `topology.identifiers` |
| 538 | — | `_support.encoding` | `bus.history.encoding` |

Requires `bus/` package and `bus/history/` package init chain before 538 (sprints 539–540 may insert `bus/history/__init__.py` only).

## E1c — `definition.py` → principal module filenames

| Sprint | Card | old_module | new_module |
|---|---|---|---|
| 541 | — | `producer.definition` | `producer.producer` |
| 542 | — | `producer.embedded` | `producer.nested` |
| 543 | — | `view.definition` | `view.view` |
| 544 | — | `view.standard` | `view.recipes` |
| 545 | — | `predicate.definition` | `predicate.predicate` |
| 546 | — | `trigger.definition` | `trigger.trigger` |
| 547 | — | `topology.definition` | `topology.topology` |
| 548 | — | `topology.join` | `predicate.grouping` |
| 549 | — | `runtime.execution` | `runtime.runtime` |
| 550 | — | `runtime.run_result` | `runtime.result` |
| 551 | — | `runtime.lifecycle_events` | `event.lifecycle` |
| 552 | — | `runtime.subscription_index` | `bus.subscription_index` |
| 553 | — | `runtime.payload_resolution` | `bus.admission` |
| 554 | — | `runtime.producer_input` | `producer.input` |
| 555 | — | `runtime.run_manifest` | `bus.history.manifest` |
| 556 | — | `runtime.run_start` | `bus.history.restoration` |
| 557 | — | `runtime.run_finalisation` | `termination.outcome` |

## E1d — `record/` → `bus/history/` (one module per sprint)

| Sprint | Card | old_module | new_module |
|---|---|---|---|
| 558 | — | `record.__init__` | `bus.history.__init__` |
| 559 | — | `record.framing` | `bus.history.event_encoding` |
| 560 | — | `record.record_writer` | `bus.history.writer` |
| 561 | — | `record.record_reader` | `bus.history.reader` |
| 562 | — | `record.read_model` | `bus.history.history` |
| 563 | — | `record.blobstore` | `bus.history.blobstore` |
| 564 | — | `record.sidecar` | `bus.history.sidecar` |
| 565 | — | `record.locking` | `bus.history.locking` |
| 566 | — | `record.live` | `bus.history.live` |
| 567 | — | `record.inputs` | `bus.history.inputs` |
| 568 | — | `record.replay` | `bus.history.replay` |
| 569 | — | `record.projections.__init__` | `bus.history.projections.__init__` |
| 570 | — | `record.projections.graph` | `bus.history.projections.graph` |
| 571 | — | `record.projections.summary` | `bus.history.projections.summary` |
| 572 | — | `record.projections.divergence` | `bus.history.projections.divergence` |
| 573 | — | `record.projections.provenance` | `bus.history.projections.provenance` |
| 574 | — | `record.projections.narration` | `bus.history.projections.narration` |

## Rows deferred to behave/delete (not place)

| old_module | note |
|---|---|
| `_support.__init__`, `_support.contracts` | Delete when shims gone |
| `topology.registration` | Delete module |
| `runtime.external_event` | Delete bypass |
| `runtime.producer_supervisor`, `runtime.trigger_firing`, `runtime.run_terminator` | Delete after operation moves land |

## No-op MODULE rows (export-only later)

`__init__` rows marked unchanged in MODULE-MOVES; `producer.failure`, `*.__init__` same-path rows — handled in E4 export/shim-removal cards, not duplicated here.

## After place wave

Drain `REFERENCE-UPDATES.tsv` (retarget). Then `OPERATION-MOVES.tsv` + `API.py.txt` (behave). See `GUIDE-2026-12-15-implementation-translation.md`.