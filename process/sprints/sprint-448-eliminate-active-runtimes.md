# Sprint 448 — eliminate _ACTIVE_RUNTIMES, the descent interrupt reads the registry's handle (stage 8, wave C, card C6)

```yaml
---
id: 448
status: pending
phase: substrate-refactor-tools (sequence stage 8, wave C — process-wide tables)
pass_kind: architecture
depends_on: [447]
plan: process/planning/2026-12-02-refactor-stage8-tools/ (round 2)
---
```

## scope

The last wave-C card, and the one the design says to ELIMINATE, not relocate. `kernel/runtime.py` holds `_ACTIVE_RUNTIMES_BY_RECORD_ROOT: dict[str, Runtime]` (`:102`): every `Runtime` self-registers by record-root key on start (`:335`) and unregisters on stop (`:396-397`), and `find_active_runtime(record_root)` (`:125`) reads it. The design (§ Process-wide tables): "`_ACTIVE_RUNTIMES_BY_RECORD_ROOT` exists so a daemon can reach a child's runtime for an interrupt; the session service that started the child already holds its handle."

The ONE consumer is the descent-scope interrupt in `SessionRegistry.interrupt` (`session_registry.py:1311-1321`): when the caller names a `record_root` (interrupting a delegate child), it calls `find_active_runtime(record_root)` to reach the child's runtime. Its comment claims the registry does not keep child handles — but a delegate child runs through `registry.turn_sync` (`delegate.py:185`, `:345`), which creates `reg._running_handles[child_session_id]` (`:1154`) and sets `handle.runtime`/`handle.loop` (`:1834`, `:1898`). The registry already holds the child's handle; it is keyed by session id, not record root. Index it by record root and read it there.

- Give `SessionRegistry` a record-root → handle reach: store the run's `record_root` on the running handle when `turn_sync` registers it (or a `record_root → session_id` side index updated at `:1154` and cleared when the handle is removed). Use the same `_root_key` normalization `find_active_runtime` used, so a child started at a path is found by that path.
- The descent interrupt (`:1311-1321`) looks up the child handle by `record_root` in the registry and uses `handle.runtime` + `handle.loop` in place of `find_active_runtime`; it returns `None` exactly where `find_active_runtime` returned `None` (no active run at that path, or the handle's runtime not yet made).
- Delete `_ACTIVE_RUNTIMES_BY_RECORD_ROOT` (`:102`), `find_active_runtime` (`:125-131`), the self-register (`:335`) and the unregister (`:396-397`) from `runtime.py`; remove the `find_active_runtime` re-export from `api.py` (`:77`, `:199`) and its boundary entry if it crosses (`substrate_boundary.py` + `tests/substrate_ui_boundary_names.py` + the pinned count).

Behaviour-preserving: the descent interrupt reaches the SAME child runtime — the child runs through `turn_sync`, so the handle's runtime is the identical `Runtime` object that used to self-register in the global, found by the same record-root key. The record is untouched (the runtime map is process state, never emitted).

## prerequisites

- 447 (C4/C5: the `SessionRegistry` owns its session tables; the handle lifecycle in `turn_sync`).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-02-refactor-stage8-tools/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-12-02-stage8-tools-r2.md`.
- `src/substrate/kernel/runtime.py` — `_ACTIVE_RUNTIMES_BY_RECORD_ROOT` (`:102`), `find_active_runtime` (`:125`), `_root_key`, the self-register (`:335`) and unregister (`:396`), `Runtime.loop`.
- `src/substrate/topologies/session_registry.py` — `SessionRegistry.interrupt` (`:1280-1330`), the running-handle struct (`__slots__` `:295`, `.runtime`/`.loop`/`.pending`), where `turn_sync` sets `_running_handles[session_id]` (`:1154`) and `handle_out.runtime` (`:1834`, `:1898`), and where a handle is removed.
- `src/substrate/topologies/tool_loop/delegate.py` — `_session_child`/`turn_sync` (`:185`, `:345`), so you confirm the child runs through the registry.
- `src/substrate/api.py` (the `find_active_runtime` re-export), `../substrate-ui/substrate_boundary.py` + `tests/substrate_ui_boundary_names.py` (whether it crosses), and the interrupt/delegate tests in both repos (grep `find_active_runtime`, `record_root`, `interrupt`, descent/fanout cancel).

## signal contract

### Emits
No new tag. Records byte-identical.

### Invariants
- `_ACTIVE_RUNTIMES_BY_RECORD_ROOT` and `find_active_runtime` are gone; no `Runtime` self-registers in a process-global map; the descent interrupt reaches the child runtime through the registry's running handle, keyed by record root.
- Interrupting a delegate child by record root still cancels that child's run; interrupting the parent (no record root) is unchanged; the not-yet-active and no-such-run cases still return `None`/pending exactly as before.

## artifact contract

### Files modified
- `src/substrate/kernel/runtime.py`, `src/substrate/topologies/session_registry.py`, `src/substrate/api.py`
- `../substrate-ui/substrate_boundary.py` + `tests/substrate_ui_boundary_names.py` + the pinned count, if `find_active_runtime` crossed
- the interrupt/delegate tests in both repos; `WORKING_AGREEMENT.md` if the canonical-home registry named `_ACTIVE_RUNTIMES`

### Content assertions
- `grep -rn '_ACTIVE_RUNTIMES_BY_RECORD_ROOT\|find_active_runtime' src/substrate ../substrate-ui` returns nothing (both the map and the function, and the re-export, are gone).
- `SessionRegistry` reaches a running handle by record root; the descent interrupt uses `handle.runtime`/`handle.loop`.

### Command exit codes
- substrate: `.venv/bin/python -m pytest -m "not realmodel" -q` 0.
- substrate-ui: `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` 0.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean (both repos).

## observation contract

- A test spawns a delegate child, interrupts it by its `record_root`, and asserts the child's run is cancelled — the same descent-interrupt outcome `find_active_runtime` gave, now through the registry's handle (`test_interrupt_e2e.py` descent path, or the delegate fanout/child cancel test). Interrupting a child whose record root has no running handle returns `None` as before.
- The golden master and `test_interrupt_e2e.py` stay green.

## done criteria

`_ACTIVE_RUNTIMES_BY_RECORD_ROOT` and `find_active_runtime` are deleted; no `Runtime` touches a process-global map; the descent-scope interrupt reaches a delegate child's runtime through the `SessionRegistry` handle it already holds, keyed by record root; interrupting a child by record root still cancels it; both repos' suites green. Wave C is complete — every process-wide table is owned, and the orphan runtime map is gone.

## notes

Behaviour-preserving: the child runtime reached by the descent interrupt must be the SAME object as before — the child runs through `turn_sync`, so `handle.runtime` IS the runtime that used to self-register. Match `find_active_runtime`'s `None` cases exactly (no active run at that path; a handle whose runtime/loop is not yet made — keep the K355 pending path). Use the same `_root_key` normalization for the record-root key. Do NOT change `_schedule_cancel` or the parent-interrupt (no-record-root) path. Grep both repos for any other `find_active_runtime` caller before deleting it.

## self-review checklist

- [ ] `_ACTIVE_RUNTIMES_BY_RECORD_ROOT`, `find_active_runtime`, the self-register and unregister, and the `api.py` re-export are deleted; grep empty in both repos.
- [ ] The descent interrupt reaches the child handle by record root and uses `handle.runtime`/`handle.loop`; the `None`/pending cases match; parent interrupt unchanged.
- [ ] Interrupting a delegate child by record root still cancels it (tested); golden master + `test_interrupt_e2e` byte-identical.
- [ ] Boundary count updated if `find_active_runtime` crossed; both repos' suites + mypy + lint green.
```
