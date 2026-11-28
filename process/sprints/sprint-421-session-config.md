# Sprint 421 — SessionConfig (stage 7, wave A, card A1)

```yaml
---
id: 421
status: pending
phase: substrate-refactor-session (sequence stage 7, wave A — SessionConfig)
pass_kind: architecture
depends_on: []
plan: process/planning/2026-11-28-refactor-stage7-session/
---
```

## scope

Introduce Parameter Object, expand phase. Define a frozen `SessionConfig` Struct carrying `session_topology`'s 32 keyword-only parameters, with their exact current types and defaults, and have `session_topology` accept it and bind today's locals from it, while still accepting the 32 keyword arguments so no caller breaks yet. Behaviour-preserving: `session_topology` returns the same `Topology`, and the 18 golden-master records and every session record are byte-identical. Two files: new `src/substrate/topologies/session/config.py`, and `src/substrate/topologies/session/__init__.py`. The new type's production consumer is `session_topology` itself, in this card.

This is the first of a chain. A2–A4 migrate the five callers to pass a `SessionConfig`; A4 removes the keyword-argument path (contract). Do only the expand here.

## prerequisites

- none (first card of stage 7)

## context_files

Read each in full:

- `../sdd-kit-3/AGENTS.md` and the whole kit.
- `process/planning/2026-11-28-refactor-stage7-session/ROADMAP-2026-11-28-stage7-session.md`, `REQUIREMENTS-...md`, `BREAKDOWN-...md`.
- The design paper `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md` § "Long parameter lists".
- `src/substrate/topologies/session/__init__.py` — `session_topology` (signature at :1155–:1189) and its body in full.
- The five callers, to know what A2–A4 will change and to not break them now: `runs/build.py` (`start_build` :72, call :96), `runs/review.py:117`, `session/ci.py` (`ci_session_topology` :69, call :95), `bundled.py:145`, `_session_started_factory` (`session/__init__.py:433`).
- `process/WORKING_AGREEMENT.md` (canonical home registry).

## signal contract

### Emits
No new tags. Records byte-identical.

### Invariants
- `session_topology` still returns `Topology`.
- `SessionConfig` carries all 32 fields (`driver` … `continued_session`) with the exact types and defaults the parameters have today.
- The keyword-argument path still works: every current caller, passing the 32 keyword arguments, builds the same topology as before. When `config` is given, it supplies the locals; `config` and the keyword arguments are mutually exclusive, settled however the body reads cleanest.
- No field type is changed. `SessionConfig` is NOT made hashable in this card — freezing the `dict`/`list` fields (`tools`, `script`, `parent_context`, `baseline`, `continued_session`) changes behaviour and is a later step; `frozen=True` on the Struct is enough here.

## artifact contract

### Files created
- `src/substrate/topologies/session/config.py`

### Files modified
- `src/substrate/topologies/session/__init__.py`

### Content assertions
- `config.py` defines `class SessionConfig(Struct, frozen=True)` with 32 fields named exactly as `session_topology`'s parameters, same types, same defaults.
- `session_topology`'s signature gains `config: SessionConfig | None = None`; when it is not None the 32 locals are bound from it.
- `grep -nE 'def session_topology' src/substrate/topologies/session/__init__.py` still shows `-> Topology`.
- The canonical home registry in `WORKING_AGREEMENT.md` gains a row: `SessionConfig` → `session/config.py`.

### Command exit codes
- `.venv/bin/python -m pytest -m "not realmodel"` returns 0 — the FULL non-realmodel suite. The session is a daily-use topology; the 2026-11-26 drift records that a session change graded on the golden master alone escaped a regression, so grade on the full suite.
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py` returns 0, byte-identical.
- `.venv/bin/python -m mypy` clean; `lint-imports` 2 kept.

(The single-version realmodel gate `scripts/ci_local.sh 3.14` runs at wave A's integration, not per card — the recorded cadence is a subset per card, one full-suite version per stage.)

## observation contract

- The parked-session fixture resumes: `tests/test_parked_session_resumes_under_converted_session.py` passes.
- Every session record byte-identical (the golden master and the comparator).
- The full non-realmodel suite green, the session-topology doubles included.

## done criteria

`SessionConfig` defined with the 32 fields in `session/config.py`; `session_topology` accepts it and still accepts the keyword arguments; records byte-identical; the full non-realmodel suite, the golden master, mypy and lint-imports green.

## self-review checklist

- [ ] `SessionConfig(Struct, frozen=True)` has the 32 fields, exact types and defaults; no field type changed; not forced hashable.
- [ ] `session_topology` returns `Topology`, takes `config`, binds locals from it, and the keyword-argument callers still build the same topology.
- [ ] Golden master byte-identical; full non-realmodel suite green; mypy clean; lint-imports kept; WORKING_AGREEMENT registry row added.
- [ ] Two files only; nothing deleted; no new tag.
```
