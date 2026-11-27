# Sprint 413 — rewrite test_adapters_ensemble onto respond_to (stage 6 completion, contract chain)

```yaml
---
id: 413
status: closed
status_note: 2026-11-27. Builder read the full SDD kit (named the files). First contract-chain method-subject migrate card. tests/test_adapters_ensemble.py moved off the four removed methods (respond/respond_metered/arespond/arespond_metered) onto the one async respond_to; one file, no production code touched. The two file-local backend doubles now implement only respond_to (metered double returns provider-truth usage estimated=False; plain double returns word-count stand-in estimated=True, same shape the real adapters' respond_to produces). 11 tests -> 7, faithful port: empty-list rejection, len, round-robin cycling (the sync+async cycling tests collapse into one async respond_to cycling test keeping the a,b,c order + per-backend .calls), degenerate single backend, metered-real (estimated False, model "a"/"b"), metered cycling (text AND model advance), and the behavior-change test. THE DELIBERATE BEHAVIOR CHANGE handled correctly: respond_metered synthesized model="ensemble-standin" for a plain backend; respond_to forwards the plain backend's OWN stand-in ("routing, not accounting"), so the assertion is now usage.model == "plain" (the backend double's id), estimated True, prompt/completion_tokens == 2 — the "ensemble-standin" string is asserted nowhere. Two old tests dropped (resolved-here) with no respond_to analogue: test_arespond_falls_back_to_sync (tested arespond's getattr fallback, code the fold removes) and test_counter_persists_across_call_kinds (meaningless with one method); their surviving intent (counter advances in order, a backend serves) is in the cycling test. Graded by re-running: git diff only the one test file, grep clean (no old-method refs), the file 7 passed, full non-realmodel suite 1939 passed/0 failed (was 1943; -4 from 11->7 tests), mypy clean 164 files, lint-imports 2 kept/0 broken, no production code moved. Remaining method-subject tests: test_rate_limit, test_cli_responder_cwd_114, test_cli_prompt_on_stdin, test_cli_responder_cancel_102, test_harness_stream_283, test_metering, test_respond_to_adapters_396.
phase: substrate-refactor-model-interface-completion (sequence stage 6)
pass_kind: functional
depends_on: [410, 411]
plan: process/planning/2026-11-27-refactor-stage6-completion/ROADMAP-2026-11-27-stage6-completion.md
---
```

## scope

Contract chain, first method-subject migrate card (2026-11-27 full-surface inventory: the old seam methods are live test subjects). `tests/test_adapters_ensemble.py` (166 lines, 11 tests) tests `EnsembleResponder` through `respond`, `respond_metered`, `arespond`, `arespond_metered` — every method the fold removes. Move its coverage onto the surviving `respond_to`, so the fold does not break it and the old methods become untested (ready for removal).

The three behaviors it checks all live in `respond_to`: round-robin cycling (`respond_to` calls `self._next().respond_to(request)`, which cycles), real metered usage (a metered backend's `respond_to` carries provider usage, `estimated=False`), and the word-count stand-in (a plain backend's `respond_to` derives `estimated=True` usage). The sync/async split collapses — `respond_to` is the one async method.

ONE DELIBERATE BEHAVIOR CHANGE to port, not preserve: `respond_metered` synthesizes its OWN stand-in (`model="ensemble-standin"`) when a backend lacks metering; `respond_to` forwards the backend's own `ModelResponse` unchanged (`ensemble.py:90-97` docstring: "an ensemble adds routing, not accounting"). So the metered-fallback test's assertion `usage.model == "ensemble-standin"` does NOT survive — under `respond_to` the usage is the PLAIN BACKEND's own `respond_to` stand-in (word-count, `estimated=True`, `model` = that backend's id). Assert what `respond_to` actually produces for a plain backend, not the retired `"ensemble-standin"`. This is safe: production already uses `respond_to` (the records reflect it); `respond_metered` is now test-only, so the "ensemble-standin" behavior is dead, not lost.

Do this:
1. The file-local backend doubles (`_Backend`-style, defined ~lines 30-49) get the one async `respond_to(self, request: ModelRequest) -> ModelResponse` and drop `respond`/`respond_metered`/`arespond`/`arespond_metered`. A plain-reply backend returns `ModelResponse(text=..., usage=<word-count stand-in>)`; a real-metered backend returns its real usage.
2. Rewrite the 11 tests to exercise `EnsembleResponder.respond_to`: round-robin (`await ens.respond_to(ModelRequest(prompt=f"p{i}"))` cycles across backends; the `.calls` assertions hold), metered-real (`usage.estimated is False`, `usage.model == "a"`), metered-stand-in (`usage.estimated is True`, `usage.model == "ensemble-standin"` or the ensemble's stand-in model id, `prompt_tokens`/`completion_tokens` word counts). The sync `test_respond_cycles`/`test_arespond_cycles` pair becomes one async `respond_to` cycling test; keep each distinct assertion (the round-robin order, the per-backend `.calls`, the degenerate single-backend case, the empty-list rejection).

Preserve every assertion's intent; this is a faithful port of the test onto the one method, not a reduction of coverage. Do NOT touch `EnsembleResponder` production code (`adapters/ensemble.py`), the other adapters, `protocols.py`, or substrate-ui — this card only moves the test off the to-be-removed methods. Do NOT remove any production method yet (the fold card does that). No new signal tag.

## prerequisites

- 410, 411

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `tests/test_adapters_ensemble.py` (the test to rewrite), `src/substrate/adapters/ensemble.py` (`EnsembleResponder.respond_to` and the metered/stand-in logic it carries), `src/substrate/adapters/models.py` (`ModelRequest`, `ModelResponse`, `ModelUsage`, the stand-in rule)
- the 2026-11-27 full-surface-inventory BLACKBOARD entry; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags.
### Invariants
- `test_adapters_ensemble.py` references `respond_to` only; no `respond`/`respond_metered`/`arespond`/`arespond_metered` remain in it.
- Every behavior the old tests asserted (round-robin order, per-backend call record, real vs stand-in usage, degenerate single backend, empty-list rejection) still has an assertion.
- `adapters/ensemble.py` and all other production code are unchanged.

## artifact contract

### Files created or modified
- `tests/test_adapters_ensemble.py` only.
### Content assertions
- `grep -nE '\.respond\(|respond_metered|\.arespond\(|arespond_metered' tests/test_adapters_ensemble.py` returns nothing (only `respond_to`).
- `git diff --stat` shows only that one file.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_adapters_ensemble.py -m "not realmodel"` returns 0 (all its tests pass on `respond_to`).
- `.venv/bin/python -m pytest -m "not realmodel"` returns 0 (nothing else moved).
- `.venv/bin/mypy --strict src/substrate/` returns 0; `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- The rewritten tests pass: `EnsembleResponder.respond_to` cycles round-robin and carries real-vs-stand-in usage, as the old method tests asserted.
- Rubber Duck Pass: the coverage moved from four old methods to the one `respond_to`; every distinct assertion survives; no production code changed.

## done criteria

`test_adapters_ensemble.py` exercises `EnsembleResponder` through `respond_to` with every prior assertion preserved; no old-method reference remains in it; the file and the full non-realmodel suite pass; mypy and lint-imports clean; no production code changed.

## self-review checklist
- [ ] Backend doubles on the one `respond_to`; 11 tests on `respond_to`; every distinct assertion kept.
- [ ] No `respond`/`respond_metered`/`arespond`/`arespond_metered` in the file; only `tests/test_adapters_ensemble.py` changed.
- [ ] File + full non-realmodel suite green; mypy + lint-imports clean; `adapters/ensemble.py` and all production untouched; no new tag.
```
