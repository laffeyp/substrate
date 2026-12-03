# Sprint 446 — the bash-task table moves to a TaskTable on the session service (stage 8, wave C, card C4)

```yaml
---
id: 446
status: pending
phase: substrate-refactor-tools (sequence stage 8, wave C — process-wide tables)
pass_kind: architecture
depends_on: [445]
plan: process/planning/2026-12-02-refactor-stage8-tools/ (round 2)
---
```

## scope

The fourth process-wide table to its owner, the same migration C3 did for the MCP channels. `tool_loop/background.py` holds a module-global `TABLE = TaskTable()` (`:283`), keyed by owner (session id), reached by the four bash tool bodies — `_bash` (`new_files`, `add`), `_bash_output` (`get`), `_bash_stop` (`get`, `stop`), `_bash_tasks` (`tasks_of`) — and by `_stop_background_tasks` (`session_registry.py:1669`, which stops a session's tasks on end/delete). `TABLE` is a table about sessions, so the session service owns it.

- `SessionRegistry` gains a `tasks: TaskTable` field (one per registry), beside the `channels` field C3 added.
- `full_suite(root, *, owner=None, tasks: TaskTable | None = None)` (`tools.py:868`) binds `tasks` into the bash tools alongside `owner` (`partial(_bash, r, who, tasks)` etc.); the bodies use the bound table, not the module global. When `tasks` is None (the module-level `FULL_SUITE` and any non-session caller), build a fresh `TaskTable()` so a bash tool always has one — no module default survives.
- Thread the registry's table to the session builds, as C3 threaded `channels`:
  - Add `tasks: TaskTable` to `SessionConfig`; `session_topology` passes `config.tasks` into `full_suite` when it builds the suite (or the caller builds the suite with it). The daemon (`server.py:758`, `full_suite(workspace, owner=session_id)`) passes `tasks=app.registry.tasks`; `build.py:105`'s `SessionConfig` is built with the table of the registry running it, or a fresh one if it runs standalone — follow where that session's tasks are stopped today and keep it identical.
  - `_stop_background_tasks` reads the registry's `tasks` (it is called from `SessionRegistry` methods at `:653`/`:1196`, which hold `self`): `self.tasks.stop_owner(session_id, because)`. `hold.TABLE.stop_owner` stays the module global this card (C5 moves it).
- Delete the module-global `TABLE` from `background.py`.

Behaviour-preserving: the bash tools and `_stop_background_tasks` for a given session use the SAME `TaskTable` (the registry's), so a session's background tasks are created, read, stopped-by-model and stopped-on-session-end exactly as the module global gave. The record is untouched (the task table is runtime process state, never emitted).

## prerequisites

- 445 (C3: the `SessionConfig` thread + `SessionRegistry` field + `app.registry` daemon pattern; the `full_suite`/session-build seam).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-02-refactor-stage8-tools/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-12-02-stage8-tools-r2.md`.
- `src/substrate/topologies/tool_loop/background.py` IN FULL — `TaskTable` (`:144`), `TABLE` (`:283`), `stop_owner`, `new_files`, `add`, `get`, `tasks_of`, `stop`.
- `src/substrate/topologies/tool_loop/tools.py` — `full_suite` (`:868`), the four bash bodies (`_bash` `:658`, `_bash_output` `:819`, `_bash_stop` `:843`, `_bash_tasks` `:853`) and their `partial(...)` registrations (`:947-980`).
- `src/substrate/topologies/session_registry.py` — `_stop_background_tasks` (`:1663`) and its callers (`:653`, `:1196`), the `SessionRegistry` fields (the `channels` field C3 added), where it builds `SessionConfig`.
- `src/substrate/topologies/session/config.py` (`SessionConfig`, where C3 added `channels`), `session/__init__.py` (`session_topology` building the suite), `runs/build.py` (`:105`), `runs/review.py`, and `tools.py:983` `FULL_SUITE`.
- `../substrate-ui/server.py` — `full_suite(... owner=session_id)` (`:758`) and the `SessionConfig` build; the mcp/bash tests in both repos (grep `TaskTable`, `stop_owner`, `bash_tasks`, `full_suite`).

## signal contract

### Emits
No new tag. Records byte-identical.

### Invariants
- `TABLE` module global is gone from `background.py`; `SessionRegistry` has a `tasks: TaskTable` field; the bash tools use the bound table; `_stop_background_tasks` uses `self.tasks`.
- A session's bash tools and its `_stop_background_tasks` use the SAME `TaskTable`, so a background task started in a session is stopped when that session ends, exactly as before.
- `SessionConfig.tasks` threads the registry's table into the session build; a non-session `full_suite` gets a fresh table; `hold.TABLE` is untouched (C5).

## artifact contract

### Files modified
- `src/substrate/topologies/tool_loop/background.py`, `tool_loop/tools.py`, `session_registry.py`, `session/config.py`, `session/__init__.py`, `runs/build.py` (and `review.py` if it threads)
- `../substrate-ui/server.py`
- the bash/background tests in both repos; `WORKING_AGREEMENT.md` (the `TaskTable` ownership line: a `SessionRegistry` field)

### Content assertions
- `grep -rn '^TABLE =\|background import TABLE\|background\.TABLE' src/substrate` returns nothing (the module global and its imports are gone; `hold.TABLE` is a different module, keep it).
- `SessionRegistry` has a `tasks` field; `full_suite` has a `tasks` parameter; `_stop_background_tasks` reads `self.tasks`.

### Command exit codes
- substrate: `.venv/bin/python -m pytest -m "not realmodel" -q` 0.
- substrate-ui: `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` 0.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean (both repos).

## observation contract

- A test starts a background bash task in a session (its bash tool bound to the registry's `tasks`), then calls the session-end path and asserts the task is stopped — the same create-then-stop-on-end behaviour the module global gave, now through `registry.tasks`. A second registry's tasks are independent. `bash_output`/`bash_stop`/`bash_tasks` reach the same task they created.
- The golden master and the bash/background tests stay green.

## done criteria

The bash-task table lives in a `TaskTable` the `SessionRegistry` owns; the bash tools and `_stop_background_tasks` share it per session; the module global is gone; a session's background tasks still stop on session end; `hold.TABLE` is untouched; both repos' suites green. C5 then moves `hold.TABLE` the same way.

## notes

Behaviour-preserving: the one invariant to protect is that a session's background tasks are stopped when the session ends — the bash tools that created them and `_stop_background_tasks` must hold the SAME `TaskTable`. Follow where `build.py`'s standalone session has its tasks stopped today and keep it identical; do not reintroduce a module default. Leave `hold.TABLE` for C5. Grep both repos for every `background.TABLE`/`full_suite`/`stop_owner` caller.

## self-review checklist

- [ ] `SessionRegistry.tasks` field; `full_suite(tasks=)` binds it into the bash tools; module-global `TABLE` deleted; non-session suite gets a fresh table.
- [ ] `_stop_background_tasks` uses `self.tasks`; a session's create-and-stop-on-end uses one table (tested); two registries independent.
- [ ] `SessionConfig.tasks` threads the registry's table; daemon passes `app.registry.tasks`; `hold.TABLE` untouched.
- [ ] `grep 'background.TABLE'` empty; golden master byte-identical; both repos' suites + mypy + lint green.
```
