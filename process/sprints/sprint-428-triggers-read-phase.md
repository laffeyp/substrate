# Sprint 428 — the Triggers read the phase (stage 7, wave B, card B4)

```yaml
---
id: 428
status: pending
phase: substrate-refactor-session (sequence stage 7, wave B — the turn as a View)
pass_kind: architecture
depends_on: [426, 427]
plan: process/planning/2026-11-28-refactor-stage7-session/
---
```

## scope

Replace the phase part of each session Trigger's predicate with a read of the `turn_state` View (`phase_is(Phase.X)`), keeping only the residual event- and config-specific checks. The reducer View (card 427) now tracks the phase; this card makes the 20 Triggers read it. Behaviour-preserving: the records are byte-identical (the View name is already on the manifest), the golden master and every session record unchanged, the full suite and conformance green. One file, `session/__init__.py`.

For each Trigger, the conjunction splits: the part that `advance` tracks (which producer last started/completed, whether the turn is open, the step budget) becomes `phase_is(Phase.X)` reading `turn_state`; the part that reads the triggering event or config (`_skill_of(c.event)`, `_pending_changes(c)`, the `/exit` sentinel, `_continued`, the turn cap) stays. The mapping is sprint 426's: `advance` leaves the phase on a producer's completion, so `phase_is(SESSION_PROMPT)` replaces `_producer_kind_from_ref(c) == PRODUCER_KIND_SESSION_PROMPT`, `phase_is(MODEL_STEP)` the model-completion check, and so on.

## prerequisites

- 426 (Phase, TurnState, advance), 427 (the turn_state View registered)

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md` and the whole kit.
- `process/planning/2026-11-28-refactor-stage7-session/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-11-28-stage7-session.md`.
- The design paper r4 § "Session state machine".
- `src/substrate/topologies/session/turn.py` (Phase, advance — the phase each producer maps to).
- `src/substrate/topologies/session/__init__.py` IN FULL — the 20 Triggers (`:1585`–`:1890`+), their predicates, the helpers, the `_SESSION_VIEWS` with `turn_state`, and how a predicate reads a View value (`c[_VIEW]` / `ctx.views[...]`).
- `src/substrate/topologies/session/views.py` (TurnStateView).

## signal contract

### Emits
No new tags. Records byte-identical.

### Invariants
- Each of the 20 Triggers whose predicate had a phase conjunct now reads `turn_state` via a `phase_is(Phase.X)` helper; the residual event/config checks stay; the net predicate is logically equivalent to today's.
- Behaviour unchanged: the golden master and every session record are byte-identical; the full non-realmodel suite and conformance pass; the parked fixture resumes.
- A `phase_is(phase)` helper reads the `turn_state` View's current phase; it is pure.

## artifact contract

### Files modified
- `src/substrate/topologies/session/__init__.py`

### Content assertions
- The session Triggers' predicates read `turn_state`/`phase_is`; the producer-kind/turn-open phase conjuncts are gone from the predicates, replaced by `phase_is`.
- `_turn_state_advance`/`advance` is the one definition of the phase; no predicate reconstructs the phase by hand where `phase_is` covers it.

### Command exit codes
- `.venv/bin/python -m pytest -m "not realmodel" -q` returns 0.
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py` byte-identical.
- `.venv/bin/python -m pytest tests/test_parked_session_resumes_under_converted_session.py` passes.
- `.venv/bin/python -m mypy` clean; `lint-imports` 2 kept; `substrate conformance --no-perf` passes.

## observation contract

- The golden master and every session record byte-identical (behaviour-preserving).
- The full non-realmodel suite, conformance, and the parked resume green — the session behaves identically with the Triggers reading the phase.

## done criteria

The 20 Triggers read the turn phase from `turn_state` via `phase_is`, with residual event/config checks kept; behaviour and records byte-identical; the suite, conformance, parked resume green. Wave B complete.

## notes

Behaviour-preserving is the hard bar: if the golden master moves or any session test fails, a predicate's `phase_is` replacement is not equivalent to its conjunct — STOP and report the exact Trigger, its old predicate, the `phase_is` form, and the divergence. Do not change a record; do not weaken a predicate to pass. One run of each command; no loop sweeps. Move the Triggers in groups if it helps keep the suite green between edits, but land them in one card.

## self-review checklist

- [ ] Every phase conjunct replaced by `phase_is(Phase.X)` reading `turn_state`; residual event/config checks kept; predicates logically equivalent.
- [ ] Golden master byte-identical; full suite + conformance + parked resume green; mypy + lint green.
- [ ] One file; nothing deleted; no new tag; no record changed.
```
