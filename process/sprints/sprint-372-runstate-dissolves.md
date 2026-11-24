# Sprint 372 — RunState dissolves; the _loop reaches go public

```yaml
---
id: 372
status: closed
status_note: 2026-11-24. RunState deleted from kernel/runstate.py (the file keeps only RunPhase, a neutral import home that avoids a runtime→bus cycle). Its fields moved to their deciders: the admission/sequencing/cycle state (inbox, credits, control, scheduled, next_seq, in_cycle, staged, counts, inflight, started/ended_total, quarantined, pred_violations, trigger_match_count, trigger_last_fired_match, fired, seen, admission_bound, poll_s) to the Bus as public attrs (Bus.__init__ now takes admission_bound+poll_s, not state); phase/final/identity (_phase, _record_closed, _kernel_error, _last_event, _final_event, _final_payload, _run_id, _replay_ceiling) to the Runtime, with _established replacing the st-is-None sentinel. The supervisor drops its state param and reads inbox/scheduled/inflight from the Bus. The _loop reaches became a public Runtime.loop property (chosen over schedule_threadsafe because session_registry needs the loop object), with Runtime.is_running(); the three sites (runs/hold, tool_loop, session_registry) and a fourth _st.phase read plus four test liveness-polls repointed. triggers.py change is a one-line comment. Graded on the touched-file subset (quiet box, load 1.73): grep RunState and grep _loop in topologies both empty; golden master + resume + run-twice + active_runtimes + failure pins 40 passed; mypy --strict clean 11 files. Stage gate scripts/ci_local.sh 3.14 concludes the close.
phase: substrate-refactor-kernel-bus (sequence stage 4)
pass_kind: functional
depends_on: [368, 369, 370, 371]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

`RunState` is the last shared mutable bag. After card 371 moved supervision off it, its fields belong to two owners. Move each to its decider, then the class goes (Inline Class):

- To the **Bus**: the admission, sequencing and cycle state — `inbox`, `credits`, `control`, `scheduled`, `next_seq`, `in_cycle`, `staged`, `counts`, `inflight`, `started_total`, `ended_total`, `quarantined`, `pred_violations`, `trigger_match_count`, `trigger_last_fired_match`, `fired`, `seen`, and the config it reads (`admission_bound`, `poll_s`).
- To the **Runtime**: `phase`, `record_closed`, `kernel_error`, `last_event`, `final_event`, `final_payload`, and the run identity (`run_id`, `replay_ceiling`).

The Bus and the ProducerSupervisor already share the same `RunState` object; after the move each reads its own fields and the shared `st` reference goes. This is Move Field, one field at a time, each to the class that decides it, then Inline Class — a pure refactor, every recorded frame byte-identical.

Second piece: the three external `_loop` reaches become a public Runtime query. `runs/hold.py:120` does `runtime._loop.call_soon_threadsafe(runtime.inject_event, ...)`; `tool_loop/__init__.py:163` and `session_registry.py:1126` take `runtime._loop` for scheduling. Add a public method on `Runtime` (the author names it — e.g. `schedule_threadsafe(fn, *args)` wrapping `call_soon_threadsafe`, or a public loop accessor) and repoint the three sites, so no code outside the kernel reaches `_loop`.

With this card stage 4 closes: one `Topology` runs twice with the same result, the parked fixture resumes, the perf floor holds on a controlled box.

## prerequisites

- 368 (Bus), 369 (firing state on the Bus), 370 (the index), 371 (supervision off RunState)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "RunState", "Runtime", "The Bus"
- `src/substrate/kernel/runstate.py` — the fields and their comments
- `src/substrate/kernel/bus.py` — reads most of these fields today through `st`; becomes their home
- `src/substrate/kernel/runtime.py` — reads `phase`/final/identity; becomes their home; holds the loop
- `src/substrate/kernel/supervisor.py` — reads `inbox`/`scheduled`/`inflight` from the shared state
- `src/substrate/topologies/runs/hold.py` (120), `tool_loop/__init__.py` (163), `session_registry.py` (1126) — the `_loop` reaches
- `tests/test_golden_master_18_360.py`, `tests/test_resume.py`, `tests/test_typed_topology_365.py` (run-twice), `tests/test_active_runtimes.py`, `tests/test_kernel_failure_frames_367.py` — guards
- `process/WORKING_AGREEMENT.md` — the gate stack, canonical-home registry

## signal contract

### Emits
No new tags. The fields change home; the frames are byte-identical.
### Invariants
- `RunState` no longer exists; each field lives on the Bus, the Runtime, or the supervisor, read by its owner.
- No code outside the kernel reaches `_loop`; the three sites use the public query.
- Sequencing (`next_seq` advancing once), the admission bound, firing and cooldown state stay per-run and per-resume as today.

## artifact contract

### Files created or modified
- `src/substrate/kernel/runstate.py` — removed (or emptied) once no field remains; `bus.py`, `runtime.py`, `supervisor.py` take the fields.
- `src/substrate/topologies/runs/hold.py`, `tool_loop/__init__.py`, `session_registry.py` — repointed to the public loop query.
### Content assertions
- `grep -rn 'RunState' src/substrate` returns nothing, or only the removed file's absence (no class, no construction).
- `grep -rn '\._loop\b' src/substrate/topologies` returns nothing (all three use the public query).
### Command exit codes
- `uv run python -m pytest tests/test_golden_master_18_360.py tests/test_resume.py tests/test_typed_topology_365.py tests/test_active_runtimes.py tests/test_kernel_failure_frames_367.py` returns 0.
- `uv run mypy --strict src/substrate/kernel/ src/substrate/topologies/session_registry.py` returns 0.
- The stage gate `scripts/ci_local.sh 3.14` returns 0 (Supervisor concludes — stage 4's single-version full run).

## observation contract

`pass_kind: functional`. The real path: runs, resumes and run-twice all behave identically.
- The 18 Golden Master records match; the parked fixture resumes; the run-twice test fires both times; `test_active_runtimes` passes. Show the counts.
- The three `_loop`-using paths still work: the held-session inject, the tool-loop schedule, the child-runtime schedule. Run the tests that exercise them.
- Rubber Duck Pass: the fields changed owner; narrate that no frame, sequence number or firing count moved, and that nothing outside the kernel reaches `_st` or `_loop`.

## done criteria

`RunState` is gone, its fields on the Bus, Runtime and supervisor; the three `_loop` reaches use a public query; every record is byte-identical; `scripts/ci_local.sh 3.14` passes. Stage 4 closes: one `Topology` runs twice, the parked fixture resumes, the perf floor holds on a controlled box.

## self-review checklist
- [ ] No `RunState` class or construction remains (shown by grep); each field on its owner.
- [ ] No `_loop` reach outside the kernel (shown by grep).
- [ ] 18 Golden Master records unchanged; run-twice and resume fire; `test_active_runtimes` passes.
- [ ] `scripts/ci_local.sh 3.14` passes (the stage gate).
```
