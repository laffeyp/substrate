# Sprint 429 — split SessionRegistry into three services (stage 7, wave C)

```yaml
---
id: 429
status: pending
phase: substrate-refactor-session (sequence stage 7, wave C — the registry split)
pass_kind: architecture
depends_on: [425]
plan: process/planning/2026-11-28-refactor-stage7-session/
---
```

## scope

Split `SessionRegistry` (`session_registry.py`, 33 methods, 1,885 lines) into three services — a name index, a manifest store, and a turn dispatcher — in place, with `SessionRegistry` becoming a facade that composes them and keeps the 23 public methods `server.py` calls. Move Field and Extract Class; behaviour-preserving (the golden master and every record byte-identical, no record change). The file keeps its path and the exported name until stage 12, so substrate-ui is unaffected but for the two tests that read private state. One batched card: the three extractions and the facade land together.

## prerequisites

- 425 (session_topology config-only; the session surface settled)

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md` and the whole kit.
- `process/planning/2026-11-28-refactor-stage7-session/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-11-28-stage7-session.md` (wave C; the three-service method grouping).
- The design paper r4 § "Contents of topologies/" (the `session/service.py` split) and SEQUENCE stage 7.
- `src/substrate/topologies/session_registry.py` IN FULL — the 33 `SessionRegistry` methods, `_FlockedIndex`, `TurnHandle`, `SessionManifest`, `scan_record_status`, `manifest_from_dict`, the worker threads.
- `../substrate-ui/server.py` (the ~23 `SessionRegistry` methods it calls), `../substrate-ui/substrate_boundary.py` (the `SessionRegistry` export), and the two private-read tests `../substrate-ui/tests/test_server_session_queue_cap.py` and `../substrate-ui/tests/test_session_registry_first_turn_uses_run.py`.

## signal contract

### Emits
No new tags. No record change.

### Invariants
- Three extracted classes, by job (from the requirements inventory): a **name index** (boot_scan, create, set_name, by_name, get, list_all, list_children, descendants, has_session_dir, delete, `_FlockedIndex`); a **manifest store** (set_tools, set_per_turn, set_driver_params, set_bundle, set_controls, set_driver, update_status, append_event, SessionManifest, manifest_from_dict, scan_record_status); a **turn dispatcher** (turn_sync, try_enqueue_turn, dequeue_turn, turn_queue_cap, next_turn_index, advance_turn_index, interrupt, TurnHandle, the worker threads).
- `SessionRegistry` stays a class with the same public method surface `server.py` calls (the facade composes the three); its file path and exported name are unchanged.
- Behaviour-preserving: the golden master and every record byte-identical; the parked fixture resumes; the full suite, conformance, and substrate-ui's build-table pass.
- substrate-ui is unchanged except the two tests that read `SessionRegistry` private state.

## artifact contract

### Files modified
- `src/substrate/topologies/session_registry.py`
- `../substrate-ui/tests/test_server_session_queue_cap.py`, `../substrate-ui/tests/test_session_registry_first_turn_uses_run.py` (only if they read private state that moved).

### Content assertions
- `session_registry.py` defines the three service classes and a `SessionRegistry` facade exposing the methods `server.py` calls.
- `grep` of `server.py`'s `SessionRegistry.<method>` calls each still resolves on the facade.

### Command exit codes
- substrate: `.venv/bin/python -m pytest -m "not realmodel" -q` 0; `tests/test_golden_master_18_360.py` byte-identical; `mypy` clean; `lint-imports` 2 kept; `substrate conformance --no-perf` passes.
- substrate-ui (from `../substrate-ui`): build-table 1–7 return 0.

## observation contract

- The golden master, the parked resume, conformance, and substrate-ui's build-table green — the session service behaves identically through the facade.

## done criteria

`SessionRegistry` is a facade over a name index, a manifest store, and a turn dispatcher; its public surface and file path are unchanged; behaviour and records byte-identical; both repos' gates green.

## notes

Behaviour-preserving refactor: if the golden master moves or any test fails, a method moved to the wrong service or the facade dropped a method — STOP and report. Keep the file path (`session_registry.py`) — the module move to `session/service.py` is stage 12. One run of each command; no loop sweeps.

## self-review checklist

- [ ] Three service classes by job; `SessionRegistry` facade keeps the 23 server.py methods; file path and export name unchanged.
- [ ] Golden master byte-identical; full suite + conformance + parked + substrate-ui build-table green; mypy + lint green.
- [ ] Only the two substrate-ui private-read tests change there; nothing deleted; no new tag; no record changed.
```
