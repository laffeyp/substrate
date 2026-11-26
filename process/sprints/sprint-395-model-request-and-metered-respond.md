# Sprint 395 — ModelRequest and the one metered respond (stage 6 redo, grounded)

```yaml
---
id: 395
status: closed
status_note: 2026-11-26. Stage-6 redo, first card, grounded (builder read the full SDD kit, named the files). Additive only (models.py +52/-0; protocols.py no diff). ModelRequest(prompt, system="") and ModelResponse(text, usage) are frozen Structs homed in adapters/models.py (:104,116) beside ModelUsage — the layer-contract-correct home, lint-imports 2 kept/0 broken, no protocols-imports-adapters break (the slip the rolled-back card 392 hit). respond_to(ModelRequest)->ModelResponse on DeterministicResponder (:151, inline/awaits-nothing for CI determinism; usage by call_responder_metered's word-count rule, model="DeterministicResponder") and OllamaResponder (:427, awaits arespond_metered, real ModelUsage, system native). Byte-identity proven: test_model_request_395 asserts respond_to == call_responder_metered on a seeded DeterministicResponder for empty and non-empty system (field-by-field ModelUsage), plus a guard that non-empty system folds into the prompt (so respond_to can't silently drop request.system). call_responder, call_responder_metered, _has_system_channel, joined_prompt, the getattr probes, the Responder Protocol, protocols.py, and every call site are untouched. Graded via the venv: 22 passed (byte-identity + golden master), mypy --strict clean on 5 files, lint-imports 2 contracts kept.
phase: substrate-refactor-model-interface (sequence stage 6)
pass_kind: functional
depends_on: []
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Stage 6 is Branch by Abstraction over the model seam: today `Responder` declares `respond(prompt)->str` but the code reaches a dozen methods by `getattr`, and `call_responder` / `call_responder_metered` (`adapters/models.py:764,797`) branch on `system_channel`, `arespond`, `isinstance(DeterministicResponder)`, and `arespond_metered`. This first card adds the abstraction BESIDE the old code (new forms before conversions); it removes no branch and no call site.

Architecture decision for the whole stage (agent-resolved, recorded): the model-call value types and the capability Protocols home in `substrate.adapters`, NOT `substrate.protocols`. Grounds — the layer contract (`.importlinter`: `protocols` is below `adapters` and may not import it; `ModelUsage` lives in `adapters/models.py` with 37 importers). The design doc illustrates the Protocols in `protocols.py`, but that placement would force `ModelUsage` and its importers down into the `types` layer, cross-cutting churn for an illustrative placement; the design's substance — narrow capability Protocols, capabilities declared at construction, one merged metered call, no `getattr` probes — is fully reachable with the types and Protocols in `adapters`. A rolled-back earlier attempt (git 1f255780, card 392) hit this exact wall by putting a Protocol in `protocols.py`; this decision prevents the recurrence.

Add two frozen types and one method, in `adapters/models.py`:

- `ModelRequest` — frozen Struct: `prompt: str`, `system: str = ""` (system text becomes a field, not a `system=` kwarg probed by `_has_system_channel`). Home it beside `ModelUsage`.
- `ModelResponse` — frozen Struct: `text: str`, `usage: ModelUsage` (the merge: every call returns usage).
- `async def respond_to(self, request: ModelRequest) -> ModelResponse` on `DeterministicResponder` and `OllamaResponder`, each with its own invocation discipline inside the method so the caller never branches:
  - `DeterministicResponder` runs synchronously inline (awaits nothing), preserving the fixed-order CI determinism (N-DET-1 / conformance check 9), and derives its `ModelUsage` by the SAME rule `call_responder_metered` uses (prompt/completion token = `len(.split())`, `wall_ms=0`, `estimated=True`, model = its identity) — byte-identical.
  - `OllamaResponder` awaits `arespond_metered` (real `ModelUsage`), taking `system` natively via `request.system`.

The behavior guard is byte-identity: a `DeterministicResponder.respond_to` result must equal `call_responder_metered`'s for the same prompt/system. Do NOT change `call_responder`, the call sites, the `getattr` probes, the `Responder` Protocol, or `protocols.py`. No new signal tag — `ModelUsage` is unchanged.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "The `Responder` interface" (Branch by Abstraction; system text as a `ModelRequest` field; the merged metered method; narrow capability Protocols)
- `src/substrate/adapters/models.py` — `ModelUsage` (:78), `DeterministicResponder` (:102), `OllamaResponder` (:163), `call_responder` (:764), `call_responder_metered` (:797), `_has_system_channel`/`joined_prompt`
- `src/substrate/protocols.py` — the current `Responder` (read, do not change this card)
- `src/substrate/adapters/__init__.py` — the adapter exports
- `.importlinter` (the layer contract — why the types home in adapters)
- `tests/test_golden_master_18_360.py` and `call_responder_metered`'s callers under `tests/` — the byte-identity guard; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. `ModelUsage` produced unchanged.
### Invariants
- `DeterministicResponder.respond_to` returns `(text, ModelUsage)` byte-identical to `call_responder_metered`'s for the same prompt/system (empty and non-empty).
- `OllamaResponder.respond_to` awaits its client and returns the provider's real `ModelUsage`; `system` rides in `ModelRequest`.
- `call_responder`, `call_responder_metered`, every call site, every `getattr` probe, `protocols.py`, and the `Responder` Protocol are unchanged.

## artifact contract

### Files created or modified
- `adapters/models.py` (the two Structs, `respond_to` on both adapters); `adapters/__init__.py` (export `ModelRequest`, `ModelResponse`); `tests/test_model_request_395.py`.
### Content assertions
- `grep -nE 'class ModelRequest|class ModelResponse|def respond_to' src/substrate/adapters/models.py` finds all three.
- `git diff` shows `call_responder`/`call_responder_metered` unchanged and `protocols.py` with no diff.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_model_request_395.py tests/test_golden_master_18_360.py` returns 0 (venv, not uv; no `-m realmodel` in scope).
- `.venv/bin/mypy --strict src/substrate/adapters/` returns 0.
- `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- `test_model_request_395.py` asserts `respond_to` equals `call_responder_metered` on a seeded `DeterministicResponder`, for empty and non-empty `system`.
- The golden master stays green (no record changed; no topology calls `respond_to` yet).
- Rubber Duck Pass: the new method emits the same `ModelUsage` the old path does; nothing else moves.

## done criteria

`ModelRequest`, `ModelResponse` and `respond_to` exist in `adapters`; `DeterministicResponder.respond_to` is byte-identical to `call_responder_metered`; the old path, call sites, and `protocols.py` are untouched; golden master green; mypy and lint-imports clean.

## self-review checklist
- [ ] Types + method in `adapters` (layer-contract-correct); `protocols.py` untouched.
- [ ] `DeterministicResponder.respond_to` == `call_responder_metered` (shown, both system cases).
- [ ] Golden master byte-unchanged; mypy + lint-imports clean; no new signal tag.
```
