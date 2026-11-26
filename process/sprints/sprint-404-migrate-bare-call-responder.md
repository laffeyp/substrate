# Sprint 404 — migrate the bare call_responder sites to respond_to (stage 6 redo)

```yaml
---
id: 404
status: closed
status_note: 2026-11-26. Builder read the full SDD kit (named the files). Eight bare call_responder sites across five files migrated to (await r.respond_to(ModelRequest(prompt=p))).text, preserving every .strip()/.splitlines()/surrounding use: r1_ensemble.py (69,85), r1_ensemble_declared.py (51,65), r2_pipeline.py (152), adversarial_pair/__init__.py (99,111), tool_loop/__init__.py (285). Each model-calling param retyped Responder->MeteredResponder (none had isinstance(x, Responder), so Responder dropped from every import); MeteredResponder/ModelRequest import from substrate.adapters (the reference files switched off the ._models re-export, which does not carry those two). tool_loop's responder: Responder | None factory param and public tool_loop_topology(model=...) both became MeteredResponder | None; ToolCallingResponder kept for the native-tools isinstance branch. No test double needed respond_to (declared tests drive DeterministicResponder; tool_loop's _Stub drives the ToolCallingResponder branch, not the fallback). Byte-identity by construction: respond_to == call_responder_metered and .text discards usage exactly as the bare text path did — no ModelUsage frame added, no site passes system. Graded via the venv: 45 passed (golden master byte-identical for r1_ensemble/r2_pipeline/adversarial_pair/tool_loop, r1_ensemble_declared equivalence [], no realmodel), mypy --strict clean on 84 files, lint-imports 2 kept/0 broken; call_responder/call_responder_metered definitions, base Responder, protocols.py untouched. call_responder now has one internal caller left (models.py:1016, call_responder_metered's own fallback).
phase: substrate-refactor-model-interface (sequence stage 6)
pass_kind: functional
depends_on: [395, 396]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Migrate the remaining bare `call_responder` (non-metered, returns text) call sites onto `respond_to`. The earlier migration cards swapped `call_responder_metered` but left the text-only `call_responder` callers:

- `reference/r1_ensemble.py:69,85`, `reference/r1_ensemble_declared.py:51,65`, `reference/r2_pipeline.py:152`
- `topologies/adversarial_pair/__init__.py:99,111`
- `topologies/tool_loop/__init__.py:285`

Each `text = await call_responder(r, prompt)` (sometimes `(await call_responder(r, prompt)).strip()` or inside an expression) becomes `text = (await r.respond_to(ModelRequest(prompt=prompt))).text` (preserve any `.strip()` / surrounding use on the resulting text). Retype each model-calling parameter `Responder` → `MeteredResponder` (from `substrate.adapters`); drop the `call_responder` import from these files; keep `Responder` only where an `isinstance(x, Responder)` discriminator uses it.

Byte-identity holds by construction: card 395 proved `respond_to` equals `call_responder_metered`, and `call_responder` is `call_responder_metered` without the usage — the text is the same. None of these sites passes `system`.

Do NOT remove `call_responder`/`call_responder_metered` from `adapters/models.py` (a later card, once the internal fallback at `models.py:1016` is the only caller), the base `Responder`, or `protocols.py`. Do NOT touch session (migrated), the metered sites (migrated), or the `getattr` probes inside `call_responder`. No new signal tag. A test double driving these topologies through `respond_to` that implements only `respond` gets an async `respond_to` delegating to its `respond` (card-397 pattern).

## prerequisites

- 395, 396 (respond_to on every adapter; MeteredResponder in adapters)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `src/substrate/adapters/models.py` — `MeteredResponder`, `ModelRequest`, `respond_to`, `call_responder` (the behavior being replaced)
- the five files above — the bare `call_responder` sites
- `src/substrate/topologies/code_review/__init__.py` (the migration pattern)
- `tests/test_golden_master_18_360.py` (r1_ensemble, r2_pipeline, adversarial_pair, tool_loop are in the 18), `tests/test_reference_declared_373.py` (r1_ensemble_declared), the adversarial_pair/tool_loop tests; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. `ModelUsage` unchanged (the text path carries no usage; only the call expression changes).
### Invariants
- The five files call `r.respond_to(...).text`; none imports `call_responder`.
- `call_responder`/`call_responder_metered` in `adapters/models.py`, the base `Responder`, `protocols.py`, session, and the metered sites are unchanged.

## artifact contract

### Files created or modified
- the five files above; any test double now needing `respond_to`.
### Content assertions
- `grep -rn 'call_responder' src/substrate/reference/r1_ensemble.py src/substrate/reference/r1_ensemble_declared.py src/substrate/reference/r2_pipeline.py src/substrate/topologies/adversarial_pair/__init__.py src/substrate/topologies/tool_loop/__init__.py` returns nothing.
- `git diff src/substrate/adapters/models.py src/substrate/protocols.py` is empty.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py tests/test_reference_declared_373.py tests/test_adversarial_pair_topology.py tests/test_tool_loop_topology.py -m "not realmodel"` returns 0 (venv, not uv; NO realmodel).
- `.venv/bin/mypy --strict src/substrate/topologies/ src/substrate/reference/` returns 0.
- `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- The golden master passes: r1_ensemble, r2_pipeline, adversarial_pair, tool_loop records byte-unchanged; r1_ensemble_declared equivalence stays `[]`.
- The adversarial_pair and tool_loop tests pass (non-realmodel).
- Rubber Duck Pass: the text produced is identical; only the call expression changed.

## done criteria

The five files call `respond_to().text`; none imports `call_responder`; the golden master is byte-identical and r1_ensemble_declared `[]`; mypy + lint-imports clean; `call_responder` in `adapters/models.py` and the base `Responder` untouched.

## self-review checklist
- [ ] Five files migrated; no `call_responder` import remains in them.
- [ ] Golden master byte-identical; r1_ensemble_declared `[]`; adversarial_pair/tool_loop tests pass.
- [ ] mypy + lint-imports clean; `adapters/models.py` and `protocols.py` unchanged; no new tag.
```
