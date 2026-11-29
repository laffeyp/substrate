# Sprint 426 — Phase, TurnState, advance (stage 7, wave B, card B1+B2)

```yaml
---
id: 426
status: pending
phase: substrate-refactor-session (sequence stage 7, wave B — the turn as a View)
pass_kind: architecture
depends_on: [421, 425]
plan: process/planning/2026-11-28-refactor-stage7-session/
---
```

## scope

Wave B's design core, built and proved in isolation before any Trigger or record changes. Define, in a new `src/substrate/topologies/session/turn.py`: a closed `Phase` enum for the turn's states, a frozen `TurnState` (`phase`, `turn_index`, `step`), and a pure `advance(state: TurnState, event) -> TurnState` that folds a session's event stream into the current phase. Prove it with a characterization test: folding `advance` over a committed session record's events yields, at each point, the phase that the current Trigger predicates in `session/__init__.py` gate on. Behaviour-preserving and additive: `session/__init__.py`'s Triggers are NOT changed, no View is registered, no record changes, the golden master is byte-identical. The later cards (B3+) register the reducer View and move the 20 Triggers onto `phase_is(Phase.X)`.

## prerequisites

- 421 (SessionConfig), 425 (session_topology config-only)

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md` and the whole kit.
- `process/planning/2026-11-28-refactor-stage7-session/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-11-28-stage7-session.md`.
- The design paper `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md` § "Session state machine".
- `src/substrate/topologies/session/__init__.py` IN FULL — the 20 Triggers (`:1585`–`:1880`+), the predicate helpers (`_step_of` `:1275`, `_turn_index` `:1285`, `_pending_changes` `:1303`, `_turn_message` `:1314`, `_producer_kind_from_ref` `:1320`, `_answers_reply` `:1408`, `_turn_open` `:1413`, `_final_reply` `:1418`, `_continued`), and the Views (`:1107`+). The phases the design names: turn open, session prompt, skill fragment, model step, tool, language measurement, return, end.
- `src/substrate/types.py` (Event, Struct) and a committed session record under `src/substrate/topologies/session/records/` or `tests/golden/parked_session.record` (the event stream to fold over).

## signal contract

### Emits
No new tags. No record changes.

### Invariants
- `turn.py` defines `Phase` (closed enum), `TurnState(Struct, frozen=True)` (`phase`, `turn_index`, `step`), and `advance(state, event) -> TurnState`, a PURE function (no I/O, no globals).
- `advance` reproduces the turn machine: for a committed session record, folding `advance` from the initial state gives a phase at each event that agrees with what the current Trigger predicates gate on (`_turn_open`, `_step_of` vs `turn_max_steps`, `_producer_kind_from_ref`, etc.). The characterization test asserts this agreement.
- `session/__init__.py` is NOT changed; no Trigger moves; no View is registered; the golden master and every record are byte-identical.

## artifact contract

### Files created
- `src/substrate/topologies/session/turn.py`
- `tests/test_turn_state_advance.py` (the characterization test)

### Content assertions
- `turn.py` defines `class Phase`, `class TurnState(Struct, frozen=True)`, `def advance(...)`.
- The test folds `advance` over a committed session record and asserts the phase sequence agrees with the predicates; it also tests `advance` as a table (an event → the next phase) for each transition.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_turn_state_advance.py -q` returns 0.
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py` byte-identical (unchanged — this card adds no live behaviour).
- `.venv/bin/python -m pytest -m "not realmodel" -q` returns 0.
- `.venv/bin/python -m mypy` clean; `lint-imports` 2 kept.

## observation contract

- The characterization test shows `advance` agrees with the current predicates over a real committed session record.
- The golden master and every record byte-identical (no live change).

## done criteria

`Phase`, `TurnState`, and a pure `advance` exist in `session/turn.py`, with a characterization test proving `advance` reproduces the turn machine over a committed session record; no Trigger or record changed; the suite green.

## notes

This card does NOT register a View or move a Trigger — it builds and proves the reducer so the record-changing wiring (B3) rests on a verified `advance`. If `advance` cannot be made to agree with the predicates over a committed record, STOP and report the exact divergence (the event, the phase `advance` gives, the phase the predicate gates on) — do not force the test, do not change `session/__init__.py`. One run of each command; no loop sweeps.

## self-review checklist

- [ ] `Phase`/`TurnState`/`advance` in `turn.py`; `advance` pure; no import cycle (TYPE_CHECKING for session types if needed).
- [ ] The characterization test folds `advance` over a committed session record and agrees with the predicates; table tests per transition.
- [ ] `session/__init__.py` untouched; golden master byte-identical; full non-realmodel suite green; mypy + lint green.
- [ ] Two files created; nothing deleted; no new tag; no record changed.
```
