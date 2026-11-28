# Sprint 423 — ci_session_topology and review pass SessionConfig (stage 7, wave A, card A3)

```yaml
---
id: 423
status: pending
phase: substrate-refactor-session (sequence stage 7, wave A — SessionConfig)
pass_kind: functional
depends_on: [421]
plan: process/planning/2026-11-28-refactor-stage7-session/
---
```

## scope

Parallel Change, migrate phase, two callers. `ci_session_topology` (`session/ci.py:69`, call at `:95`) and the `session_topology(...)` call in `runs/review.py:117` each build a `SessionConfig` and pass it whole as `session_topology(config=...)`, instead of spreading keyword arguments. Behaviour-preserving: the same topologies, the golden master and every session record byte-identical. Two files. Mirrors sprint 422 (which migrated `start_build`); `session_topology` keeps accepting both forms until A4.

## prerequisites

- 421 (SessionConfig defined), 422 (the pattern, for reference)

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md` and the whole kit.
- `process/planning/2026-11-28-refactor-stage7-session/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-11-28-stage7-session.md`.
- `src/substrate/topologies/session/config.py` (the `SessionConfig` fields).
- `src/substrate/topologies/session/ci.py` (`ci_session_topology` and its `session_topology` call).
- `src/substrate/topologies/runs/review.py` (the `session_topology` call at :117).
- `src/substrate/topologies/runs/build.py` (sprint 422's `SessionConfig` build, as the pattern to follow).

## signal contract

### Emits
No new tags. Records byte-identical.

### Invariants
- Each of the two callers builds one `SessionConfig` and calls `session_topology(config=...)`, passing no carried keyword argument.
- `ci_session_topology` keeps its own signature and its composition behaviour (it composes over `session_topology`); only how it forwards into `session_topology` changes.
- No behaviour change: the topologies and every record are byte-identical.
- `session_topology`'s signature is unchanged.

## artifact contract

### Files modified
- `src/substrate/topologies/session/ci.py`
- `src/substrate/topologies/runs/review.py`

### Content assertions
- Both files call `session_topology(config=...)` built from a `SessionConfig`, not the spread keyword arguments.
- `grep -nE 'session_topology\(' src/substrate/topologies/session/ci.py src/substrate/topologies/runs/review.py` shows `config=`.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py` byte-identical.
- `.venv/bin/python -m mypy` clean; `lint-imports` 2 kept.
- The tests driving these two paths (the CI-driver and review topologies) pass.

## observation contract

- The golden master and every session record byte-identical (the CI-mode records included — `ci_session_topology` drives them).
- The CI-driver and review path tests pass.

## done criteria

`ci_session_topology` and `review.py` pass a `SessionConfig` whole; records byte-identical; golden master, mypy, lint and the two paths' tests green. Two files.

## notes

Grade on the fast decisive checks — the golden master byte-identity is the behaviour-preservation proof; one run of each command, no loop sweeps. Re-run the full non-realmodel suite once at the wave-A integration card, not per caller.

## self-review checklist

- [ ] Both callers build one `SessionConfig` and call `session_topology(config=...)`; no carried keyword argument remains.
- [ ] `ci_session_topology`'s own signature and composition unchanged; the CI-mode records byte-identical.
- [ ] Golden master byte-identical; mypy clean; lint kept; the two paths' tests pass.
- [ ] Two files; nothing deleted; no new tag; `session_topology`'s signature untouched.
```
