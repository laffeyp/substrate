# Deck: tests-runtime, cards 041–080

The group is the 22 files `CHUNKS.md` lists under "tests-runtime", all in substrate. The cards are written against substrate `28293b02` and substrate-ui `f188eacc`. Cards 053–080 stay unused.

## Pass 6 concerns (from the plan)

- Remove imports of `substrate.runtime.*` and of deprecated `definition.py` paths; use `substrate.topology.runtime`, `substrate.topology.topology`, `substrate.producer.producer`, `substrate.view.view`.
- Replace `append_at_rest` / `ExternalEvent` with `append_input` and `Initial` through an `input_producer` (`substrate.topology.at_rest`, pass 3 form).
- Replace `Runtime.resume(..., resume_event=)` with `resume_with(topology, Initial(...))` and topologies that declare an input Producer (`includes=` pattern from pass 4 card 046).
- Replace `Runtime.inject_event` with `start_producer(Initial(...))` and triggers on declared kinds (`tests/topology/test_runtime.py`).
- Keep every test that does not only name a deleted path; keep `Runtime(tmp_path).run(topology)` and `Runtime(..., persistent=True).run` / `.resume_with` (T0).
- No earlier deck leaves files to this group.

## Inventory (A2)

Command (substrate repo, commit `28293b02`):

```text
git grep -nE 'substrate\.runtime\.|topology\.definition|producer\.definition|view\.definition|external_event|append_at_rest|resume_event=|inject_event|external=\(' -- tests/runtime/
```

Output: 89 lines (2026-12-21).

## Instances (A3), by file

| Path | What is there |
| --- | --- |
| `tests/runtime/test_append_at_rest.py` | `substrate.runtime.*`, `append_at_rest`, `producer.definition`, `topology.definition`, `resume_event=` |
| `tests/runtime/test_budget.py` | no deprecated import (Budget via `substrate.topology`) |
| `tests/runtime/test_budget_wall_seconds.py` | `runtime.execution`, `topology.definition` |
| `tests/runtime/test_cancel_before_start.py` | `runtime.execution`, `producer.definition`, `topology.definition` |
| `tests/runtime/test_cancel_others.py` | same pattern |
| `tests/runtime/test_cancel_producer.py` | `runtime.execution`, `topology.definition` |
| `tests/runtime/test_errors_name_the_value.py` | `runtime.execution`, `topology.definition`, `producer.definition` |
| `tests/runtime/test_external_event.py` | `external_event`, `append_at_rest`, `resume_event=`, `inject_event`, `external=` |
| `tests/runtime/test_failure_frames.py` | `runtime.execution` only (already `topology.topology`) |
| `tests/runtime/test_hold_resumed_run_start.py` | `runtime.execution`, `resume_event=` |
| `tests/runtime/test_inject_event.py` | `inject_event`, `external=`, deprecated imports |
| `tests/runtime/test_input_isolation.py` | `runtime.execution` only |
| `tests/runtime/test_liveness.py` | `runtime.execution`, `topology.definition`, `producer.definition` |
| `tests/runtime/test_producer_timeout_error.py` | `runtime.execution`, `topology.definition` |
| `tests/runtime/test_resume.py` | `resume_event=`, `external=`, pinned fixture assumes `ApprovalGranted` with `producer` null |
| `tests/runtime/test_robustness_failures.py` | `runtime.execution`, `topology.definition`, `view.definition` |
| `tests/runtime/test_robustness_ingestion.py` | `runtime.execution` only |
| `tests/runtime/test_robustness_storage_and_cooldown.py` | `runtime.execution` only |
| `tests/runtime/test_run_finalised_is_terminal.py` | `append_at_rest`, `resume_event=`, `external=` |
| `tests/runtime/test_runtime.py` | deprecated imports |
| `tests/runtime/test_runtime_liveness.py` | `runtime.execution` only |
| `tests/runtime/robustness_topologies.py` | no deprecated import |

## Cross-package (A6)

| Outside file | Why |
| --- | --- |
| `tests/support/pause_resume.py` | Still sets `external=(ApprovalGranted,)`. Pass 6 removes `Topology.external`; this module must lose that keyword before cards 047–049 run. Not on `CHUNKS.md` — needs a tests-other or overflow card. |
| `tests/fixtures/characterization/resume.frames.json` | Pinned by `test_resume.py`; after `ApprovalGranted` is recorded through an input Producer the fixture must be regenerated (card 048, same concept as the pin test). |

## Card table

| Card | Slug | Kind | Files | Prerequisites |
| --- | --- | --- | --- | --- |
| 041 | runtime-import-from-topology | retarget | 17 test modules (not `test_append_at_rest.py`, `test_inject_event.py`, `test_external_event.py`) | src pass 6 removes `substrate.runtime.execution` re-export |
| 042 | central-module-imports-in-runtime-tests | retarget | 11 test modules (same three files left to 044–046) | 041 |
| 043 | view-import-in-robustness-failures | retarget | `test_robustness_failures.py` | 041 |
| 044 | append-at-rest-tests-use-append-input | finish | `test_append_at_rest.py` | 042; `pause_resume.py` without `external=` |
| 045 | inject-event-tests-use-start-producer | finish | `test_inject_event.py` | 041 |
| 046 | external-event-three-doors-use-producers | finish | `test_external_event.py` | 042; 045 |
| 047 | hold-resumed-run-start-uses-resume-with | finish | `test_hold_resumed_run_start.py` | 041; `pause_resume.py` without `external=` |
| 048 | resume-tests-use-input-producer | finish | `test_resume.py`, `resume.frames.json` | 042; `pause_resume.py` without `external=` |
| 049 | run-finalised-terminal-uses-append-input | finish | `test_run_finalised_is_terminal.py` | 042; 044 |
| 050 | budget-and-robustness-topologies-need-no-pass6-edit | docstring | `test_budget.py`, `robustness_topologies.py` | none (grep only) |

## Coverage

Every inventory line maps to 041–049. `test_budget.py` and `robustness_topologies.py` are covered by 050 (no instances). Import lines in `test_append_at_rest.py`, `test_inject_event.py`, and `test_external_event.py` belong to 044–046 only (coverage R3).

## Gaps filled (B5)

| Gap | Ground |
| --- | --- |
| `pause_resume.py` not on CHUNKS | Parallel change: tests-runtime cannot import a topology that still passes `external=` once pass 6 src drops the parameter; recorded under Cross-package. |
| `resume.frames.json` not on CHUNKS | Same characterization pin pattern as pass 5 card 127; fixture update is part of the pin test’s concept (card 048). |
| 041/042 also listed files 044–046 replace whole | Coverage R3: one instance, one card. Those three files stay on 044–046. |

## Probes (K3)

None.