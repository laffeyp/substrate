# Sprint 406 — migrate the remaining bare call_responder sites (stage 6 redo)

```yaml
---
id: 406
status: closed
status_note: 2026-11-26. Builder read the full SDD kit (named the files). The six bare call_responder sites card 404's head-truncated grep missed, migrated to respond_to: pair_coding/__init__.py:127 (_ = discard), :142 (rationale = ...text), recursive_decomposition/__init__.py:104 (solution = ...text), instruments/repair.py:43, common_ground.py:39, grader.py:45 (all _ = discard, no .text needed). Each file dropped `from ...adapters import Responder, call_responder`, now imports MeteredResponder, ModelRequest; every model-calling param (pair_coding _driver/_navigator/driver_model/navigator_model, recursive_decomposition _solver_factory/solver_model, the three instrument factory params) retyped Responder->MeteredResponder; no isinstance(x, Responder) in any of the six, so Responder dropped entirely. natural_conversation _emergence_instruments(responder) retyped Responder|None->MeteredResponder|None (feeds the instruments; no respond_to call of its own, DeterministicResponder default kept). No test double needed respond_to — every double driving these is DeterministicResponder (already has respond_to). Byte-identity by construction (respond_to == call_responder_metered minus usage; no site passes system). Graded via the venv: 34 passed (golden master 18 byte-identical for pair_coding/natural_conversation/recursive_decomposition + the six topologies' tests, no realmodel), mypy clean on 77 files, lint-imports 2 kept/0 broken, ruff clean (no unused imports); adapters/models.py and protocols.py untouched. Content assertion B corrected at grade: the plain grep over reference/ over-reaches onto reference/__init__.py + _models.py, which still RE-EXPORT call_responder/call_responder_metered (import lines, __all__, a docstring) — those are not call sites (the invocation grep `call_responder(_metered)?\(` over topologies/+reference/ is empty), and the re-exports retire with adapters' definitions in card 407. Builder correctly declined to remove them (card 407 scope; a port never removes). Every call_responder INVOCATION in the codebase is now gone; the definitions, the reference re-exports, and the internal fallback (models.py:1022) are all that remain, removed in 407.
phase: substrate-refactor-model-interface (sequence stage 6)
pass_kind: functional
depends_on: [395, 396]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Migrate the six bare `call_responder` call sites card 404 missed (its survey grep was truncated), the last `call_responder` call sites in the codebase:

- `topologies/pair_coding/__init__.py:127,142` — `await call_responder(responder, <prompt>)` → `(await responder.respond_to(ModelRequest(prompt=<prompt>))).text`; one is assigned to `rationale`, one is `_ =` (discard — keep the discard).
- `topologies/recursive_decomposition/__init__.py:104` — `solution=await call_responder(responder, f"solve: {task}")` → `solution=(await responder.respond_to(ModelRequest(prompt=f"solve: {task}"))).text`.
- `topologies/instruments/repair.py:43`, `common_ground.py:39`, `grader.py:45` — each `_ = await call_responder(responder, <prompt>)` discards the text → `_ = await responder.respond_to(ModelRequest(prompt=<prompt>))` (still discard; no `.text` needed since the result is thrown away).

Retype each model-calling parameter `Responder` → `MeteredResponder` (from `substrate.adapters`); drop the `call_responder` import from these files. Also retype `natural_conversation/__init__.py:55` `responder: Responder | None` → `MeteredResponder | None` — it feeds the instruments, so its type must follow. Keep `Responder` imported only where an `isinstance(x, Responder)` discriminator uses it.

Byte-identity by construction: `respond_to` equals `call_responder_metered`, and `call_responder` is that without usage — same text; no site passes `system`.

Do NOT remove `call_responder`/`call_responder_metered` from `adapters/models.py` (card 407), the base `Responder`, or `protocols.py`. Do NOT touch `transcript.py`'s `responder: Responder` params (introspection, no model call). No new signal tag. A test double driven through `respond_to` that implements only `respond` gets an async `respond_to` delegating to its `respond` (card-397 pattern).

## prerequisites

- 395, 396

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `src/substrate/adapters/models.py` — `MeteredResponder`, `ModelRequest`, `respond_to`, `call_responder`
- the six files above + `natural_conversation/__init__.py`
- `src/substrate/topologies/code_review/__init__.py` (the migration pattern)
- `tests/test_golden_master_18_360.py` (pair_coding, natural_conversation, recursive_decomposition are in the 18), the pair_coding/recursive_decomposition/natural_conversation tests; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. `ModelUsage` unchanged.
### Invariants
- The six sites call `respond_to`; none of pair_coding/recursive_decomposition/the instruments imports `call_responder`.
- `call_responder`/`call_responder_metered` in `adapters/models.py`, the base `Responder`, `protocols.py` unchanged.

## artifact contract

### Files created or modified
- `pair_coding/__init__.py`, `recursive_decomposition/__init__.py`, `instruments/repair.py`, `instruments/common_ground.py`, `instruments/grader.py`, `natural_conversation/__init__.py`; any test double now needing `respond_to`.
### Content assertions
- `grep -rn 'call_responder' src/substrate/topologies/pair_coding/ src/substrate/topologies/recursive_decomposition/ src/substrate/topologies/instruments/` returns nothing.
- `grep -rn 'call_responder' src/substrate/topologies/ src/substrate/reference/` returns nothing (every topology/reference call site migrated).
- `git diff src/substrate/adapters/models.py src/substrate/protocols.py` is empty.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -m "not realmodel"` returns 0, plus the pair_coding/recursive_decomposition/natural_conversation tests (venv, not uv; NO realmodel).
- `.venv/bin/mypy --strict src/substrate/topologies/` returns 0.
- `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- The golden master passes: pair_coding, natural_conversation(_bare), recursive_decomposition records byte-unchanged.
- The affected topologies' tests pass (non-realmodel).
- Rubber Duck Pass: the text produced is identical; the discarding instruments still discard; only the call expression changed.

## done criteria

The six sites call `respond_to`; no `call_responder` call site remains in `topologies/` or `reference/`; the golden master is byte-identical; mypy + lint-imports clean; `call_responder` in `adapters/models.py` and the base `Responder` untouched.

## self-review checklist
- [ ] Six sites migrated; `grep call_responder` over topologies/ and reference/ returns nothing.
- [ ] Golden master byte-identical; the topologies' tests pass.
- [ ] mypy + lint-imports clean; `adapters/models.py` and `protocols.py` unchanged; no new tag.
```
