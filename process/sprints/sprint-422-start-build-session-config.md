# Sprint 422 — start_build passes SessionConfig (stage 7, wave A, card A2)

```yaml
---
id: 422
status: pending
phase: substrate-refactor-session (sequence stage 7, wave A — SessionConfig)
pass_kind: functional
depends_on: [421]
plan: process/planning/2026-11-28-refactor-stage7-session/
---
```

## scope

Parallel Change, migrate phase. `start_build` (`runs/build.py:72`) builds a `SessionConfig` from its inputs and passes it whole to `session_topology(config=...)`, instead of spreading keyword arguments. Behaviour-preserving: the same topology is built, the golden master and every session record are byte-identical. One file. `session_topology` keeps accepting both `config` and the keyword arguments (card 421's expand); this card moves one caller onto `config`.

## prerequisites

- 421 (SessionConfig defined; `session_topology` accepts it)

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md` and the whole kit.
- `process/planning/2026-11-28-refactor-stage7-session/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-11-28-stage7-session.md`.
- `src/substrate/topologies/session/config.py` (the `SessionConfig` fields, from card 421).
- `src/substrate/topologies/runs/build.py` (`start_build` at :72 and its call to `session_topology` at :96).
- `src/substrate/topologies/session/__init__.py` (`session_topology`'s signature, to match field names).

## signal contract

### Emits
No new tags. Records byte-identical.

### Invariants
- `start_build` constructs one `SessionConfig` and calls `session_topology(config=cfg)`; it passes no `session_topology` keyword argument that `SessionConfig` carries.
- No behaviour change: the built topology and every record are byte-identical.
- `session_topology`'s signature is unchanged (it still accepts the keyword arguments for the callers A3/A4 have not migrated yet).

## artifact contract

### Files modified
- `src/substrate/topologies/runs/build.py`

### Content assertions
- `start_build` builds a `SessionConfig(...)` and calls `session_topology(config=...)`.
- `grep -nE 'session_topology\(' src/substrate/topologies/runs/build.py` shows the call passing `config=`, not the 32 keyword arguments.

### Command exit codes
- `.venv/bin/python -m pytest -m "not realmodel" -q` returns 0 (full non-realmodel suite — the session is daily-use).
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py` byte-identical.
- `.venv/bin/python -m mypy` clean; `lint-imports` 2 kept.

## observation contract

- The golden master and every session record byte-identical.
- The build path's own tests pass (the tests that drive `start_build`).
- The full non-realmodel suite green.

## done criteria

`start_build` passes a `SessionConfig` whole; records byte-identical; full non-realmodel suite, golden master, mypy and lint green. One file.

## self-review checklist

- [ ] `start_build` builds one `SessionConfig` and calls `session_topology(config=...)`; no carried keyword argument remains on that call.
- [ ] Golden master byte-identical; full non-realmodel suite green; mypy clean; lint-imports kept.
- [ ] One file; nothing deleted; no new tag; `session_topology`'s signature untouched.
```
