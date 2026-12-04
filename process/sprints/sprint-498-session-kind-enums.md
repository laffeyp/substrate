# Sprint 498 — session Producer-kind and Trigger-id constants become enums (stage 11, wave C-1)

```yaml
---
id: 498
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal, wave C)
pass_kind: architecture
depends_on: [465, 495]
plan: SEQUENCE :237 ("the session's Producer-kind and Trigger-id constants have become enums")
---
```

## scope

`session/vocabulary.py` holds the session's Producer-kind and Trigger-id (and predicate-id) names as `Final[str]` constants: `PRODUCER_KIND_SESSION_STARTED = "session_started"`, `PRODUCER_KIND_MODEL = "model"`, … (`:474-497`), and the `TRIGGER_ID_*`/`PREDICATE_ID_*` constants. SEQUENCE `:237`: they become enums. Convert them to closed `StrEnum`s.

- Define `StrEnum`(s) in `vocabulary.py` — e.g. `SessionProducerKind(StrEnum)` with `SESSION_STARTED = "session_started"`, `MODEL = "model"`, … and `SessionTriggerId(StrEnum)` / `SessionPredicateId(StrEnum)` — each member's VALUE exactly the current string. Keep the existing module-level names as aliases to the enum members if dropping them would ripple too far, OR update the consumers; prefer updating consumers to the enum.
- Update the session topology (`session/__init__.py`), `ci.py`, and the other consumers to use the enum members. The card-465/490-era local `_Vocab`/`_CiVocab` StrEnum workarounds (added because `Producer.name`/`Trigger.name` need a `StrEnum` while these were plain `str`) FOLD into the canonical enum — a `Producer(..., name=SessionProducerKind.DRIVER_STEPPER)` now uses the real enum, not a local copy.

Byte-identical: every enum member's value equals the current constant string, so every producer kind and trigger id on the wire is UNCHANGED. The golden master (18 records, incl. `session`/`daily`) MUST stay byte-identical, no record regenerated.

## prerequisites
- 465 (the declaration pins producer/trigger names via `StrEnum`), 495 (the builder gone; the declaration is the only authoring surface).

## context_files
Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md` — stage 11 (`:237`).
- `src/substrate/topologies/session/vocabulary.py` IN FULL (the `PRODUCER_KIND_*`/`TRIGGER_ID_*`/`PREDICATE_ID_*` constants + the existing `StrEnum`s like `SessionEndReason`).
- `src/substrate/topologies/session/__init__.py` (the session `Topology`; how it uses the producer-kind/trigger-id constants + its local `_Vocab`), `src/substrate/topologies/session/ci.py` (`_CiVocab`).
- Every consumer of `PRODUCER_KIND_*`/`TRIGGER_ID_*` (`grep -rln 'PRODUCER_KIND_\|TRIGGER_ID_' src/substrate`), and `tests/test_session_vocabulary_constants.py`.

## signal contract
### Emits
No new tag. Every producer kind / trigger id on the wire is unchanged; records byte-identical.
### Invariants
- The session Producer-kind/Trigger-id/predicate-id names are `StrEnum` members whose values equal the old strings; consumers use the enum; the local `_Vocab`/`_CiVocab` workarounds fold into it.
- Every committed record is byte-identical.

## artifact contract
### Files modified
- `src/substrate/topologies/session/vocabulary.py`, `session/__init__.py`, `session/ci.py`, the other `PRODUCER_KIND_*`/`TRIGGER_ID_*` consumers; `tests/test_session_vocabulary_constants.py` if it asserts the constant shapes

### Content assertions
- `grep -nE 'PRODUCER_KIND_[A-Z]+: *Final\[str\]|TRIGGER_ID_[A-Z]+: *Final\[str\]' src/substrate/topologies/session/vocabulary.py` returns nothing (they are enum members now, not `Final[str]`).
- The session producer kinds / trigger ids are `StrEnum` members.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` 0, byte-identical, no record regenerated.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `.venv/bin/substrate conformance --no-perf` 0 failed.
- substrate-ui: `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` 0 (it reads session kinds via the boundary/records).
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- The golden master's `session`/`daily` records are byte-identical (the producer kinds `session_started`/`model`/… and the trigger ids are unchanged on the wire) — the proof the enum values match. A session run still finalises.

## done criteria
The session Producer-kind/Trigger-id/predicate-id constants are `StrEnum`s whose values equal the old strings; consumers and the declaration use the enum; the local `_Vocab`/`_CiVocab` fold in; every record byte-identical; the golden master, conformance and both suites green.

## notes
Byte-identity is the whole guard — a StrEnum member serialises as its string value, so `name=SessionProducerKind.MODEL` emits `"model"` exactly as `PRODUCER_KIND_MODEL` did. If ANY record byte moves, STOP — a value or a name diverged. This is the typed-vocabulary payoff (a closed enum instead of open `Final[str]`s) + it removes the local-enum workarounds cards 465/490 had to add. The EVENT-KIND string constants (`SESSION_STARTED = "SessionStarted"` etc.) are a SEPARATE card (C-2) — do NOT touch them here. Leave `params_by_arm`.

## self-review checklist
- [ ] Producer-kind/Trigger-id/predicate-id constants are `StrEnum` members (values = old strings); the `Final[str]` grep is clean.
- [ ] Consumers + the declaration use the enum; `_Vocab`/`_CiVocab` folded in.
- [ ] Golden master byte-identical (no regen); conformance + both suites + mypy + lint green.
```
