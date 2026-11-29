# Sprint 427 — register the turn-state reducer View (stage 7, wave B, card B3a)

```yaml
---
id: 427
status: pending
phase: substrate-refactor-session (sequence stage 7, wave B — the turn as a View)
pass_kind: architecture
depends_on: [426]
plan: process/planning/2026-11-28-refactor-stage7-session/
---
```

## scope

Register a reducer View over the session that folds `advance` (sprint 426) across the turn's events and exposes the current `Phase`, as the eighth session View beside the seven at `session/__init__.py:1107`. Registering it adds its name to the manifest's `views` list (`runtime.py:626` writes `"views": sorted(reg.views)`), so every committed session record's `RunStarted` manifest gains that one name — a stated record change that lands by itself. This card makes ONLY that change: ratify the new View name as a typed vocabulary proposal with a version bump, amend the spec, register the View, and regenerate the committed session records, with the comparator confirming the sole difference is the added View name. No Trigger is moved yet; the predicates keep their current form, so behaviour is otherwise identical. Card B4 moves the 20 Triggers onto `phase_is` reading this View.

## prerequisites

- 426 (Phase, TurnState, advance, proven)

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md` and the whole kit (hard rule 2: no silent vocabulary change — the new View name is a typed proposal, ratified, version bumped).
- `process/planning/2026-11-28-refactor-stage7-session/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-11-28-stage7-session.md` (B-spec, B-vocab, B3).
- The design paper r4 § "Session state machine" and § "Reading the record" (the manifest).
- `src/substrate/topologies/session/__init__.py` — the seven Views at `:1107`–`:1131` (the `View(ViewName(...), factory, decode)` form, the `_SESSION_VIEWS` tuple), and `_Vocab`'s View-name block.
- `src/substrate/topologies/session/turn.py` (advance, the reducer to fold).
- `src/substrate/kernel/runtime.py:626` (the manifest `views` list), and the View base/`make` form the seven Views use.
- `process/signals/current.json` and `process/signals/proposals.json` (the vocabulary and the proposal file), and the version-bump convention.
- A committed session record and the record-regeneration path (how `ci_mode.record` and `tests/golden/parked_session.record` are regenerated), plus `api.all_divergences` / the comparator.

## signal contract

### Emits
No new event tag. The one record change is the manifest `views` list gaining the reducer View's name.

### Invariants
- The reducer View is registered as the eighth session View, folding `advance` from `INITIAL_TURN_STATE` over the session's events, its value the current `Phase` (or `TurnState`). Its name is pinned on `_Vocab` like the other seven.
- The new View name is a `NEW_TAG_PROPOSED`-class vocabulary proposal in `process/signals/proposals.json`, ratified on the grounds, with a version bump in `process/signals/current.json` and the rationale.
- No Trigger is changed; no predicate reads the View yet; behaviour is otherwise identical.
- Every regenerated session record differs from its committed form by exactly the one added View name — confirmed by the comparator (`all_divergences`) over each record. Non-session records are byte-identical (they have no session Views).

## artifact contract

### Files modified
- `src/substrate/topologies/session/__init__.py` (register the View; pin its name on `_Vocab`).
- `process/signals/proposals.json`, `process/signals/current.json` (the proposal + version bump).
- The committed session records that gain the name (`ci_mode.record`, `tests/golden/parked_session.record`, any session characterization fixture).

### Content assertions
- `session/__init__.py` registers the reducer View in `_SESSION_VIEWS` with a pinned `_Vocab` name.
- `proposals.json` carries the `NEW_TAG_PROPOSED` entry; `current.json`'s version is bumped.
- Each regenerated session record's manifest `views` list contains the new name; `all_divergences` of each (committed vs regenerated) reports only that added name.

### Command exit codes
- `.venv/bin/python -m pytest -m "not realmodel" -q` returns 0.
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py` returns 0 (the test regenerates/compares; session records differ only by the added View name, non-session byte-identical).
- `.venv/bin/python -m pytest tests/test_parked_session_resumes_under_converted_session.py` passes.
- `.venv/bin/python -m mypy` clean; `lint-imports` 2 kept; `substrate conformance --no-perf` passes.

## observation contract

- The comparator shows each session record changed by exactly the added View name; the parked fixture still resumes.
- The full non-realmodel suite and conformance green.

## done criteria

The reducer View is registered and named; its name is a ratified vocabulary proposal with a version bump; the session records are regenerated differing only by the added View name; the suite, conformance and parked resume green. No Trigger moved.

## notes

This is the one record-changing card of stage 7. If any session record changes by more than the added View name, or a non-session record moves, STOP and report the exact divergence — do not force it, do not accept a wider change. One run of each command; no loop sweeps.

## self-review checklist

- [ ] Reducer View registered as the eighth session View, name pinned on `_Vocab`; folds `advance`.
- [ ] New name ratified as a typed proposal + version bump; spec amended as a new round.
- [ ] Each session record differs only by the added View name (comparator); non-session records byte-identical; parked resumes.
- [ ] No Trigger changed; full suite + conformance + mypy + lint green; nothing deleted.
```
