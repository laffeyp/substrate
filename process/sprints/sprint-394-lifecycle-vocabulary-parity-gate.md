# Sprint 394 — gate the lifecycle vocabulary against the code

```yaml
---
id: 394
status: closed
status_note: 2026-11-26. tests/test_vocabulary_parity_394.py gates process/signals/current.json (→0.5.json) against the code: it imports substrate.lifecycle, collects the frozen msgspec.Structs whose __module__ is substrate.lifecycle (the filter that excludes ProducerRef and the Struct base), and asserts set equality both ways between {tag name − "substrate." prefix} and {Struct class names}, with a second test asserting each side is exactly 12. Verified to BITE on drift by injection (a dummy Struct → code-only failure; removing RunFinalised → vocab-only failure), both naming the drifting side. Version decision, resolve-and-record, case 1: VOCAB_VERSION stays "0.4". Grounds: 0.5-rationale.md states v0.5 moved only Layer 0/2 declaration entities (Topology, Trigger, Body, Fragment, Initial, Join, the typed Record read surface) and changed no substrate.* kind, payload, or ordering — the 12 lifecycle kinds and schemas are exactly what 0.4 locked; the rationale itself defers the RunStarted.config.vocab_version→0.5 restamp to a later refactor stage that regenerates the records. So the emitted-signal vocabulary is at 0.4, the declaration vocabulary at 0.5; bumping the stamp now would mismatch the 18 golden-master records (the comparator compares vocab_version). Fixed only stale comments — constants.py docstring and the VOCAB_VERSION block now name current.json and state the 0.4-emitted / 0.5-declaration distinction; __init__.py points at current.json. lifecycle.py and all emitted behavior untouched. Builder read the full SDD kit (named the files). Graded via the venv: 21 passed (parity + golden master), conformance 15 passed no-check-failed, mypy --strict clean on 164 files.
phase: substrate-sdd-instrumentation
pass_kind: functional
depends_on: []
plan: process/signals/current.json (the locked vocabulary) ; process/BLACKBOARD.md
---
```

## scope

Close the one SDD-instrumentation gap: the locked signal vocabulary (`process/signals/current.json` → `0.5.json`) documents the 12 `substrate.*` lifecycle kinds but nothing checks that the document matches the code, so the document can drift and already has at the version stamp. Add a parity gate and reconcile the version pointer.

1. **Parity gate** — a test (`tests/test_vocabulary_parity_394.py`) that loads `process/signals/current.json` and asserts its lifecycle tag set equals the code's. The code's source of truth is the frozen Structs in `src/substrate/lifecycle.py` (RunStarted, TriggerFired, InputBuildFailed, ProducerStarted, ProducerEmittedInvalidEvent, ProducerCompleted, ProducerFailed, ProducerCancelled, InjectionApplied, PredicateQuarantined, TerminationMatched, RunFinalised). Assert, as set equality (fail loudly on either side's extra): `{t.name without the "substrate." prefix for t in vocab.tags}` == `{the lifecycle Struct class names in lifecycle.py}`. So a new kernel lifecycle kind added without a vocabulary bump fails the gate, and a vocabulary tag with no code kind fails it too. Derive the code set from `lifecycle.py` programmatically (import the module, collect the frozen-Struct classes), not a hand-copied list — a hand list is a second place to drift.

2. **Version-pointer reconciliation** — `constants.py:38` sets `VOCAB_VERSION = "0.4"` and its comment (and `src/substrate/__init__.py`) cite `process/signals/0.3.json` / `0.4.json`, while `current.json` points at `0.5.json`. Read `process/signals/0.5-rationale.md` and decide, on the grounds, whether the EMITTED-SIGNAL vocabulary (the 12 lifecycle kinds and their payloads, which is what `RunStarted.config.vocab_version` stamps) actually changed at 0.5, or whether 0.5 changed only the declaration-layer vocabulary (Topology/Fragment/Initial/Body/Join as design entities). Two cases:
   - If 0.5 did NOT change any emitted lifecycle kind or payload: `VOCAB_VERSION = "0.4"` is correct for the record stamp; fix only the stale comments so they name `current.json` and state the distinction (the emitted-signal vocabulary is 0.4; the declaration vocabulary is at 0.5). Record the decision.
   - If 0.5 DID change an emitted kind or payload: `VOCAB_VERSION` should be "0.5" — but bumping it restamps every new run's `RunStarted.config.vocab_version`, and the golden-master comparator compares that field, so all 18 committed records would mismatch a fresh run. That is a record-regeneration event with a stage-gate ripple. Do NOT bump it silently. STOP and report, so the Supervisor scopes the regeneration.

Do NOT change `lifecycle.py` or any emitted behavior. No new signal tag.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/signals/current.json` (→ `0.5.json`, the locked vocabulary — the 12 tags, 14 categories, 4 strata) and `process/signals/0.5-rationale.md` (what 0.5 changed)
- `src/substrate/lifecycle.py` (the 12 lifecycle Structs — the code's source of truth)
- `src/substrate/constants.py` (RESERVED_PREFIX at :56; VOCAB_VERSION at :38 and its comment) and `src/substrate/__init__.py` (the stale version-pointer comment)
- `tests/test_conformance.py`, `tests/test_golden_master_18_360.py` (the record guards — the version stamp is compared); `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. The 12 lifecycle kinds are unchanged.
### Invariants
- The vocabulary's lifecycle tag set equals `lifecycle.py`'s frozen-Struct set, derived programmatically.
- `lifecycle.py` and all emitted behavior are unchanged; the golden master and conformance stay green.
- If `VOCAB_VERSION` is touched at all, it is only after the rationale grounds it AND the record ripple is handled — otherwise the card stops and reports.

## artifact contract

### Files created or modified
- `tests/test_vocabulary_parity_394.py` (new); `src/substrate/constants.py` and/or `src/substrate/__init__.py` (comment/pointer reconciliation only, unless a grounded bump is scoped).
### Content assertions
- `grep -n 'current.json' tests/test_vocabulary_parity_394.py` finds the load.
- The parity test derives the code set from `lifecycle.py` by import, not a literal list (grep shows no hand-copied 12-name list in the test).
### Command exit codes
- `.venv/bin/python -m pytest tests/test_vocabulary_parity_394.py tests/test_golden_master_18_360.py` returns 0 (venv, not uv).
- `.venv/bin/python -m substrate conformance --no-perf` returns 0 (the lifecycle kinds still conform).
- `.venv/bin/mypy --strict src/substrate/` returns 0.

## observation contract

`pass_kind: functional`.
- The parity gate passes now (the 12 match) and would FAIL if a lifecycle Struct were added/removed without a vocabulary change — show that by a local mutation in the test session (add a dummy and watch it fail), then revert it.
- The golden master and conformance are byte-unchanged (no emitted behavior touched; `VOCAB_VERSION` only changed if grounded and ripple-handled).
- Rubber Duck Pass: the gate reads the vocabulary against the code; no signal fired; the version decision is recorded with its grounds.

## done criteria

A test gates `process/signals/current.json`'s lifecycle tags against `lifecycle.py` by set equality, derived from the code; the stale version pointers are reconciled with a recorded, rationale-grounded decision; the golden master and conformance stay green; mypy --strict clean. If a `VOCAB_VERSION` bump is warranted, the card stops and reports rather than regenerating records.

## self-review checklist
- [ ] Parity gate derives the code set from `lifecycle.py`, not a hand list; set equality both ways.
- [ ] Version decision grounded in `0.5-rationale.md` and recorded; no silent `VOCAB_VERSION` bump.
- [ ] Golden master + conformance green; mypy --strict clean; `lifecycle.py` untouched.
```
