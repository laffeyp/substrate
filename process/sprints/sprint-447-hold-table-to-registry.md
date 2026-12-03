# Sprint 447 — the held-runs table moves to a RunTable on the session service (stage 8, wave C, card C5)

```yaml
---
id: 447
status: pending
phase: substrate-refactor-tools (sequence stage 8, wave C — process-wide tables)
pass_kind: architecture
depends_on: [446]
plan: process/planning/2026-12-02-refactor-stage8-tools/ (round 2)
---
```

## scope

The fifth process-wide table to its owner, the same migration C4 did for the bash-task table, one table over. `runs/hold.py` holds a module-global `TABLE = RunTable()` (`:308`), keyed by owner (session id), reached by: the run tool (`make_run_tool`, which starts/stops/replays held runs through `TABLE`, `:345`), the model step's `drain_ended` (`session/__init__.py:696`), `_stop_background_tasks` (`session_registry.py:1677`), and the daemon's run endpoints (`server.py:5631` `listing`, `:5641` `stop`, and `:1085`/`:1110`). It is a table about sessions, so the session service owns it.

- `SessionRegistry` gains a `runs: RunTable` field (one per registry), beside `tasks` and `channels`.
- `make_run_tool(session_id, runs: RunTable)` binds the table into the run tool (as `full_suite` now binds `tasks`); the tool body uses the bound table, not the module global. A non-session caller with no table gets a fresh `RunTable()` — no module default survives.
- Thread the registry's table, exactly as C4 threaded `tasks`:
  - `SessionConfig.runs: RunTable` carries it into the session build; the model step's `drain_ended` uses `config.runs`.
  - The daemon (`server.py`) builds `make_run_tool(session_id, app.registry.runs)` (`:980`), passes `app.registry.runs` where it used `run_hold.TABLE` (`:1085`, `:1110`), and the run endpoints (`:5631`/`:5641`/`:5645`) use `app.registry.runs`.
  - `_stop_background_tasks` uses `reg.runs.stop_owner(session_id)` (it already takes `reg` from C4).
- Delete the module-global `TABLE` from `runs/hold.py`.

Behaviour-preserving: a session's run tool, its `drain_ended`, its `stop_owner`, and the daemon's run endpoints for that session all use the SAME `RunTable` (the registry's), so a run is started, listed, drained-when-ended and stopped-on-session-end exactly as the module global gave. The record is untouched (the run table is runtime process state, never emitted).

## prerequisites

- 446 (C4: the identical migration for `background.TABLE` — the `SessionConfig` thread, the `SessionRegistry` field beside `channels`/`tasks`, `_stop_background_tasks(reg, ...)`, the `app.registry.<table>` daemon pattern, the "find every consumer" grep).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-02-refactor-stage8-tools/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-12-02-stage8-tools-r2.md`.
- `src/substrate/topologies/runs/hold.py` IN FULL — `RunTable` (`:79`), `TABLE` (`:308`), `make_run_tool`, `RunTable.start`/`stop`/`listing`/`drain_ended`/`stop_owner`, the `__all__`.
- `src/substrate/topologies/session_registry.py` — `_stop_background_tasks` (now `(reg, session_id, because)` from C4, `:1663`+), the `SessionRegistry` fields (`tasks`, `channels`), where it builds `SessionConfig`.
- `src/substrate/topologies/session/config.py` (`SessionConfig`, where C4 added `tasks`), `session/__init__.py` (`drain_ended` at `:696`, the model-step build).
- `../substrate-ui/server.py` — `make_run_tool` (`:980`), `run_hold.TABLE` uses (`:1085`, `:1110`, `:5631`, `:5641`, `:5645`), the `SessionConfig` build.
- `../substrate-ui/substrate_boundary.py`, `tests/substrate_ui_boundary_names.py` (whether `run_hold.TABLE`/`make_run_tool` cross the boundary — the count moves if a name drops), and the run/hold tests in both repos (grep `RunTable`, `make_run_tool`, `drain_ended`, `hold.TABLE`).

## signal contract

### Emits
No new tag. Records byte-identical.

### Invariants
- `TABLE` module global is gone from `runs/hold.py`; `SessionRegistry` has a `runs: RunTable` field; `make_run_tool` binds it; `drain_ended`, `_stop_background_tasks` and the daemon's run endpoints use the registry's table.
- A session's run tool, drain, stop-on-end and the daemon's listing/stop for that session all use the SAME `RunTable`, so a held run behaves exactly as before.
- `SessionConfig.runs` threads it; a non-session caller gets a fresh table; `background.TABLE`/`tasks` (C4) is untouched.

## artifact contract

### Files modified
- `src/substrate/topologies/runs/hold.py`, `session_registry.py`, `session/config.py`, `session/__init__.py`
- `../substrate-ui/server.py` (and `substrate_boundary.py` + `tests/substrate_ui_boundary_names.py` + the pinned count, if a name stops crossing)
- the run/hold tests in both repos; `WORKING_AGREEMENT.md` (`RunTable` ownership: a `SessionRegistry` field)

### Content assertions
- `grep -rnE 'hold\.TABLE|run_hold\.TABLE|^TABLE = RunTable|import TABLE' src/substrate ../substrate-ui/server.py` returns nothing.
- `SessionRegistry` has a `runs` field; `make_run_tool` has a `runs` parameter; `drain_ended`'s caller uses `config.runs`.

### Command exit codes
- substrate: `.venv/bin/python -m pytest -m "not realmodel" -q` 0.
- substrate-ui: `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` 0.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean (both repos).

## observation contract

- A test starts a held run in a session (its run tool bound to the registry's `runs`), asserts the daemon's `listing(session_id)` shows it, then calls the session-end path and asserts the run is stopped — the start/list/drain/stop-on-end path the module global gave, now through `registry.runs`. A second registry's runs are independent.
- The golden master, `test_callers_hold_330` and the run/hold tests stay green.

## done criteria

The held-runs table lives in a `RunTable` the `SessionRegistry` owns; the run tool, the drain, the session-end stop and the daemon's run endpoints share it per session; the module global is gone; a held run behaves exactly as before; both repos' suites green. Wave C's two `TABLE`s are home; only the `_ACTIVE_RUNTIMES` elimination remains.

## notes

Behaviour-preserving: the invariant is that a session's run tool and its drain/stop and the daemon's endpoints hold the SAME `RunTable`. Grep EVERY `hold.TABLE`/`run_hold.TABLE` consumer across both repos and move all of them — C4 found four beyond its card's list; do the same here (the run endpoints at `server.py:5631`/`:5641` are consumers). Do not reintroduce a module default. Leave `background.TABLE`/`tasks` (C4) untouched. The record is untouched.

## self-review checklist

- [ ] `SessionRegistry.runs` field; `make_run_tool(runs=)` binds it; module-global `TABLE` deleted; non-session caller gets a fresh table.
- [ ] `drain_ended` uses `config.runs`; `_stop_background_tasks` uses `reg.runs`; the daemon's listing/stop endpoints use `app.registry.runs`; a session's start/drain/stop uses one table (tested).
- [ ] `SessionConfig.runs` threads it; two registries independent; boundary count updated if a name dropped (read the diff).
- [ ] `grep 'hold.TABLE'` empty both repos; golden master byte-identical; both repos' suites + mypy + lint green.
```
