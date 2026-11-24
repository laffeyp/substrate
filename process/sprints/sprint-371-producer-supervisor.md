# Sprint 371 — ProducerSupervisor extracted from Runtime

```yaml
---
id: 371
status: closed
status_note: 2026-11-24. New src/substrate/kernel/supervisor.py holds ProducerSupervisor, owning tasks, task_by_instance, kind_by_instance, parent_by_instance, cancel_reasons, began, and the jobs flush_scheduled/_producer_task (with the wall-clock + event-count budget enforcement and its constants), cancel_others, cancel_producer, and live_instances(). Constructed per run by Runtime after the Bus; Runtime._flush_scheduled/_consult_termination/cancel_producer delegate, and Runtime.live_instances() returns the map (or {} before a run). RunState lost the six fields. External readers repointed to live_instances(): session_registry's _cancel_step and _cancel_live (the _st None-guards gone, {} gives the same fall-through), plus 7 tests. Graded by re-run on a quiet-ish box (load 2.05): grep for _st.kind_by_instance/_st.task_by_instance → none; golden master + resume + active_runtimes + failure pins + the budget-wall + cancel-producer + cancel-before-start + interrupt + session-failure-modes tests 68 passed; mypy --strict clean 11 files. Pure refactor — budget blocks and cancellation order byte-identical. Per-card gate (the touched-file subset): the byte-identical golden master, the 68-test guard + budget + cancel set, and mypy --strict, all green on a quiet box. The full single-version gate (scripts/ci_local.sh 3.14) runs once at stage 4's close, not per card.
phase: substrate-refactor-kernel-bus (sequence stage 4)
pass_kind: functional
depends_on: [368]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Producer supervision is spread across `Runtime` (1166 lines) and `RunState`: the Producer tasks (`tasks`, `task_by_instance`), the maps `kind_by_instance` and `parent_by_instance`, `cancel_reasons`, the wall-clock and event-count budgets, cancellation, and `_flush_scheduled`/`_producer_task`. Extract a `ProducerSupervisor` class that owns all of it. It exposes `live_instances()` — the query five tests and `session_registry` get today by reaching into `runtime._st.kind_by_instance` (`session_registry.py:1417,1503`). Those readers repoint to `live_instances()` (or the supervisor's typed query); the tests that read `_st` move with them.

`Runtime` keeps starting the run and wiring the pieces; it delegates Producer tasks, budgets and cancellation to the supervisor. This is Extract Class and Hide Delegate — a pure refactor, every recorded frame byte-identical, the budget blocks and cancellation frames unchanged. The remaining `RunState` fields (sequencing, phase, control) dissolve at card 372; this card moves only the supervision state and its readers.

## prerequisites

- 368 (the Bus owns the cycle; supervision is the other half of what `Runtime` delegated)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "Runtime" (the job table), "RunState" (the Move Field plan, `live_instances()`)
- `src/substrate/kernel/runtime.py` — `_flush_scheduled` (~653), `_producer_task`, the budget (`_budget_us`), cancellation (`t.cancel()`), and `cancel_producer`/`kind_by_instance` uses (~910,916)
- `src/substrate/kernel/runstate.py` — `tasks`, `task_by_instance`, `kind_by_instance`, `parent_by_instance`, `cancel_reasons` (the fields to move)
- `src/substrate/topologies/session_registry.py` — the `st.kind_by_instance` reads (1417, 1503) to repoint
- the five tests that read `runtime._st` for live instances (grep `_st.kind_by_instance`, `_st.task_by_instance`, `_st.live` )
- `tests/test_golden_master_18_360.py`, `tests/test_resume.py`, `tests/test_active_runtimes.py`, `tests/test_kernel_failure_frames_367.py` — guards
- `process/WORKING_AGREEMENT.md` — the gate stack, canonical-home registry

## signal contract

### Emits
No new tags. Supervision moves class; the frames (ProducerStarted, ProducerCompleted, ProducerFailed with its budget block, ProducerCancelled with its cause) are byte-identical.
### Invariants
- `ProducerSupervisor` owns the tasks, the `*_by_instance` maps, `cancel_reasons`, the budgets and cancellation; `Runtime` delegates to it.
- `live_instances()` returns what the external readers got from `_st.kind_by_instance`; no code outside the kernel reaches `_st` for supervision state.
- Budget enforcement (wall-clock and event-count) and cancellation ordering are unchanged.

## artifact contract

### Files created or modified
- `src/substrate/kernel/` — a `ProducerSupervisor` (its own module or beside the Bus; home per the registry), holding the supervision state and jobs; `runtime.py` delegates; `runstate.py` loses the moved fields.
- `src/substrate/topologies/session_registry.py` and the five tests — repointed to `live_instances()`.
### Content assertions
- `grep -rn '_st.kind_by_instance\|_st.task_by_instance' src tests` returns nothing (all readers use the public query).
- `ProducerSupervisor` exposes `live_instances()`; `session_registry` calls it.
### Command exit codes
- `uv run python -m pytest tests/test_golden_master_18_360.py tests/test_resume.py tests/test_active_runtimes.py tests/test_kernel_failure_frames_367.py` plus the repointed tests returns 0.
- `uv run mypy --strict src/substrate/kernel/ src/substrate/topologies/session_registry.py` returns 0.
- `scripts/ci_local.sh` returns 0 (Supervisor concludes).

## observation contract

`pass_kind: functional`. The real path: runs supervise, budget and cancel identically.
- The 18 Golden Master records match; the parked fixture resumes; `test_active_runtimes` passes; the failure pins hold. Show the counts.
- A budget-exceeded run writes the same `ProducerFailed` budget block as before (a pin or the existing budget test). A cancellation writes the same `ProducerCancelled` cause.
- `live_instances()` returns the instances `session_registry` acted on; the session cancellation path still cancels the same instances in the same order.
- Rubber Duck Pass: supervision changed owner, not behaviour; narrate that no frame, budget block or cancel order moved.

## done criteria

`ProducerSupervisor` owns the Producer tasks, budgets, cancellation and the `*_by_instance` maps; `live_instances()` replaces every external `_st` read; every record is byte-identical; budgets and cancellation are unchanged; the gate stack passes.

## self-review checklist
- [ ] Supervisor owns tasks/budgets/cancellation/the maps; `Runtime` delegates.
- [ ] No external `_st.kind_by_instance`/`task_by_instance` read remains (shown by grep).
- [ ] 18 Golden Master records unchanged; budget and cancel frames identical; `test_active_runtimes` passes.
- [ ] `scripts/ci_local.sh` passes.
```
