# Sprint 424 — test callers use a shared SessionConfig builder (stage 7, wave A, card A5)

```yaml
---
id: 424
status: pending
phase: substrate-refactor-session (sequence stage 7, wave A — SessionConfig)
pass_kind: functional
depends_on: [421, 422, 423]
plan: process/planning/2026-11-28-refactor-stage7-session/
---
```

## scope

Parallel Change, migrate phase, the test side. 71 test files call `session_topology(...)` spreading keyword arguments; each must pass a `SessionConfig` so the contract card A4 can remove the keyword path. Add one shared builder in `tests/support/` that returns a `SessionConfig` (filling the common test defaults, taking per-test overrides), and migrate the 71 call sites to `session_topology(config=<builder>(...))`. Behaviour-preserving: the golden master and every record byte-identical. The large card of wave A; a worker run across 71 files is expected.

This is the design's "one `SessionConfig` builder in `tests/support`; the kwargs-restating tests use it." Where a test restates the same arguments as others, the builder's defaults carry them and the call names only what it varies; where a test needs specific values, it overrides them.

## prerequisites

- 421 (SessionConfig), 422, 423 (the production callers already on config, as the pattern)

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md` and the whole kit.
- `process/planning/2026-11-28-refactor-stage7-session/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-11-28-stage7-session.md`.
- `src/substrate/topologies/session/config.py` (the `SessionConfig` fields and defaults).
- `src/substrate/topologies/runs/build.py` and `session/ci.py` (sprints 422/423's build-a-SessionConfig pattern).
- `tests/support/__init__.py` and the existing helpers there (the house style for a shared test helper).
- The 71 test files found by `grep -rlE 'session_topology\(' tests/` that pass keyword arguments — read each before changing it; some construct a bespoke session for one behaviour, some restate a common shape.

## signal contract

### Emits
No new tags. Records byte-identical.

### Invariants
- A shared builder in `tests/support/` returns a `SessionConfig`; every migrated test calls `session_topology(config=<builder>(...))` or `session_topology(config=SessionConfig(...))`, passing no carried keyword argument to `session_topology`.
- Each test's session is the same session it built before — same driver, tools, ids, overrides — so its assertions and any committed records are unchanged.
- `session_topology`'s signature is unchanged (A4 removes the keyword path later).
- `ci_session_topology(...)` calls in tests are NOT changed — `ci_session_topology` keeps its own keyword signature (only its internal forward to `session_topology` moved, in 423).

## artifact contract

### Files created
- One shared builder module under `tests/support/` (e.g. `tests/support/session_build.py`).

### Files modified
- The 71 test files that call `session_topology(...)` with keyword arguments.

### Content assertions
- `grep -rlE 'session_topology\([^)]*driver=' tests/` returns nothing (no test spreads keyword arguments into `session_topology`; `ci_session_topology(...)` calls are exempt).
- The shared builder returns a `SessionConfig`.

### Command exit codes
- `.venv/bin/python -m pytest -m "not realmodel" -q` returns 0 — the FULL non-realmodel suite. This is the warranted full-suite grade: 71 test files change, so run it.
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py` byte-identical.
- `.venv/bin/python -m mypy` clean; `lint-imports` 2 kept.

## observation contract

- The golden master and every committed record byte-identical.
- The full non-realmodel suite green — every one of the 71 migrated test files passes, its session built the same.

## done criteria

A shared `SessionConfig` builder exists in `tests/support/`; no test spreads keyword arguments into `session_topology`; the full non-realmodel suite, golden master, mypy and lint are green.

## notes

Migrate in groups and keep the suite green as you go; if a file resists a clean migration (an unusual session shape), migrate it in place with `config=SessionConfig(...)` rather than forcing it through the builder, and note it. If the surface cannot reach a green full suite, STOP and report the exact file and failure — do not force it, do not change a record. One run of each grade command; no loop sweeps.

## self-review checklist

- [ ] Shared builder in `tests/support/` returns a `SessionConfig`; the 71 call sites pass `config=`.
- [ ] `grep` finds no `session_topology(... driver= ...)` in tests; `ci_session_topology(...)` calls untouched.
- [ ] Golden master byte-identical; full non-realmodel suite green; mypy clean; lint kept.
- [ ] `session_topology`'s signature untouched; nothing deleted; no new tag.
```
