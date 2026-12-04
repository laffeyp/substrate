# Sprint 503 — session_registry takes end-of-session callbacks; the daemon owns the tables (stage 12, cycle cause 4)

```yaml
---
id: 503
status: pending
phase: substrate-refactor-record (sequence stage 12 — module organization, cycle break)
pass_kind: architecture
depends_on: [500, 501, 502]
plan: SEQUENCE :247 (remove the session/tool_loop/session_registry/runs cycles); design r4:570 cause 4, r4:577 cure
cross_repo: substrate + substrate-ui
---
```

## scope

Design r4:570 cause 4: `session_registry` imports `runs.hold` and `tool_loop.background` to clean up when a session ends. Cure (r4:577): "the service takes a list of end-of-session callbacks, registered by whoever owns the table." The registry currently SELF-OWNS the two tables — `self.tasks = TaskTable()` (`:1431`, from `tool_loop.background`), `self.runs = RunTable()` (`:1436`, from `runs.hold`) — and cleans up through them in `_stop_background_tasks` (`:1697` `reg.tasks.stop_owner(session_id, because)`, `:1699` `reg.runs.stop_owner(session_id)`). The two module-level imports (`:81` `RunTable`, `:83` `TaskTable`) are the cycle edges to remove. The tables are SHARED: the daemon builds session tools with `owner=session_id` and `reg.tasks` (card 446), so the instance the cleanup reads is the one the tools wrote into — the inversion MUST keep one shared instance.

**substrate — `src/substrate/topologies/session_registry.py`:**
- Remove the `RunTable` (`:81`) and `TaskTable` (`:83`) imports.
- Remove the owned-table fields `self.tasks`/`self.runs` (`:1431`/`:1436`). The registry no longer constructs or holds the tables or their types.
- Add an end-of-session callback list + registration: `self._on_session_end: list[Callable[[str, str], None]] = []` and `register_on_session_end(cb)`. (Signature `(session_id, because)` — `runs.stop_owner` ignores `because`, matching today.)
- `_stop_background_tasks(reg, session_id, because)` becomes `for cb in reg._on_session_end: cb(session_id, because)`.
- Every other `reg.tasks`/`reg.runs` read inside `session_registry.py` is removed or routed through the daemon's instance (read the file IN FULL to find them; `reg.tasks`/`reg.runs` appear only at `:1697`/`:1699` per the grounding, but confirm).

**substrate-ui — `server.py` (`:183` builds `SessionRegistry`) and the ~12 test construction sites:**
- The daemon owns the tables: construct one `TaskTable()` and one `RunTable()` in `server.py`, hand `tasks` to the tool-building (where it reads `reg.tasks` today), and register the cleanups: `registry.register_on_session_end(lambda sid, _b: tasks.stop_owner(sid, _b))` and `registry.register_on_session_end(lambda sid, _b: runs.stop_owner(sid))`.
- Each `SessionRegistry(...)` test site that relied on the registry's own tables registers equivalent callbacks (a shared test helper is fine).

Byte-identical: `stop_owner` is operational (stops threads/runs), emitting no record. No session or daily record changes. The golden master MUST stay byte-identical.

## prerequisites
- 500/501/502 (the standard-modules layer; the kernel merge). Cause 4 is first in the cycle-break order (BLACKBOARD 2026-12-03: it removes the registry→runs/tool_loop down-edges before session_registry folds into session/).

## context_files
Read each IN FULL:
- `../sdd-kit-3/AGENTS.md` (only).
- `process/planning/2026-12-03-refactor-stage12-module-org/BREAKDOWN-2026-12-03-stage12-cycle-break.md`.
- `src/substrate/topologies/session_registry.py` IN FULL (the tables, `_stop_background_tasks`, every `reg.tasks`/`reg.runs` read).
- `src/substrate/topologies/runs/hold.py` (`RunTable.stop_owner`) and `src/substrate/topologies/tool_loop/background.py` (`TaskTable.stop_owner`) — the signatures the callbacks call.
- `../substrate-ui/server.py` IN FULL (`:183` construction; where it reads `reg.tasks` to build tools).
- The substrate-ui `SessionRegistry(` test construction sites (`grep -rln 'SessionRegistry(' ../substrate-ui/tests`).

## signal contract
### Emits
No new tag. Every committed record byte-identical.
### Invariants
- `session_registry.py` imports neither `runs.hold` nor `tool_loop.background`; it holds no `TaskTable`/`RunTable`.
- End-of-session cleanup runs through registered callbacks; the table instance the tools write is the one the callback stops (one shared instance per registry).
- `lint-imports` passes in both repos; every session record byte-identical.

## artifact contract
### Files modified
- `src/substrate/topologies/session_registry.py`; `../substrate-ui/server.py`; the substrate-ui test construction sites; any substrate test that built a registry and relied on its tables.
### Content assertions
- `grep -nE 'runs\.hold|tool_loop\.background|RunTable|TaskTable' src/substrate/topologies/session_registry.py` returns nothing.
- `grep -nE 'register_on_session_end' src/substrate/topologies/session_registry.py` finds the method and the list.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` 0, byte-identical, no record regenerated.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `.venv/bin/substrate conformance --no-perf` 0 failed.
- substrate-ui: `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` 0 (the server + session-end tests).
- `mypy` clean (both repos' checked trees); `lint-imports` 2 kept 0 broken in substrate; the substrate-ui import contract passes; `ruff check`/`ruff format --check` clean.

## observation contract
- The golden master is byte-identical (cleanup is operational, not recorded). A substrate-ui server test that ends a session still stops that session's background tasks and runs — through the callback now, not the registry's import. A session run still finalises and reads back.

## done criteria
`session_registry` imports neither `runs.hold` nor `tool_loop.background` and owns no table; the daemon owns the tables and registers the end-of-session callbacks; the shared-instance cleanup behaviour is unchanged; the golden master, conformance, both suites, mypy, ruff and both import contracts green.

## notes
Cross-repo, large (the registry is ~2000 lines; `server.py` + ~12 test sites). A Move-Function dependency inversion (r4:577), NOT a pure relocation. The one hard invariant: the table the tools WRITE must be the table the cleanup STOPS — one shared instance, owned by the daemon, passed to the tools and closed over by the callback. If that shared-instance wiring cannot be preserved (e.g. a tool reaches `reg.tasks` somewhere the daemon's instance can't reach), STOP and report the exact site — do not fork the table. Do NOT fold `session_registry` into `session/` here (the next card). Do NOT touch `delegate` (a later card).

## self-review checklist
- [ ] `session_registry.py` imports no `runs.hold`/`tool_loop.background`, owns no table; has `register_on_session_end` + the callback list; `_stop_background_tasks` calls the callbacks.
- [ ] `server.py` owns one `TaskTable`/`RunTable`, hands `tasks` to the tools, registers both cleanups; the test sites register equivalents; the shared instance is preserved.
- [ ] Golden master byte-identical (no regen); conformance + both suites + mypy + both import contracts + ruff green.
```
