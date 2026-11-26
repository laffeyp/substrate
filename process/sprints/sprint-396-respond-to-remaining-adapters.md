# Sprint 396 — respond_to on the remaining adapters + the metered Protocol (stage 6 redo)

```yaml
---
id: 396
status: closed
status_note: 2026-11-26. Builder read the full SDD kit (named the files). MeteredResponder(Protocol) added to adapters/models.py:126 (respond_to only, not runtime_checkable), exported. respond_to on EnsembleResponder (ensemble.py:90 — return await self._next().respond_to(request), same round-robin order as respond_metered, one wrapped call per invocation, no getattr), RateLimitedResponder (rate_limit.py:204 — the arespond gate verbatim with the in-flight call swapped to self._inner.respond_to), CliResponder (models.py:829 — inlined arespond + call_responder_metered's usage rule, byte-identical). RATIFIED deviation (resolve-and-record): the card said type the wrapped field as MeteredResponder, but the wrappers' own respond()/arespond() also call the field, so a respond_to-only type fails mypy --strict (field has no attribute respond). The builder introduced a module-internal _MeteredSeam(Responder, MeteredResponder, Protocol) (models.py:140, not exported) typing _responders/_next()/inner so both respond and respond_to resolve statically — no cast, no getattr, protocols.py untouched. This is the standard Python expression for an intersection of two capabilities; it collapses to the widened base Responder at card 398. Ratified: grounds — the layer decision (types/Protocols in adapters); SDD — resolve-and-record, additive; practice — Protocol subclassing both is the idiom; the only src caller (assay/swebench_matrix._wrap_ollama) still typechecks. Graded via the venv: 24 passed (order + byte-identity + golden master byte-unchanged), mypy --strict clean (5 adapter files; full 164-file mypy also clean), lint-imports 2 kept/0 broken; nothing removed; call_responder, the probes, the base Responder, and protocols.py untouched.
phase: substrate-refactor-model-interface (sequence stage 6)
pass_kind: functional
depends_on: [395]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Card 395 added `respond_to(ModelRequest) -> ModelResponse` to `DeterministicResponder` and `OllamaResponder` and homed `ModelRequest`/`ModelResponse` in `adapters/models.py`. Complete the seam and give it a type:

1. **Add the narrow metered-capability Protocol** `MeteredResponder(Protocol)` to `adapters/models.py` (beside the types; NOT `protocols.py` — the layer decision on BLACKBOARD), declaring exactly `async def respond_to(self, request: ModelRequest) -> ModelResponse: ...`. Not `runtime_checkable` (an adapter declares capabilities at construction; the Protocol only narrows types). Export it from `adapters/__init__.py`.
2. **Add `respond_to` to the three remaining adapters**, additive, each byte-identical to its current metered path:
   - `EnsembleResponder` (`adapters/ensemble.py`) — advance the same `_next()` round-robin counter (one wrapped call per invocation, same order as `respond_metered`) and forward to the wrapped responder's `respond_to(request)` DIRECTLY, with the wrapped responder typed as `MeteredResponder` — no `getattr`, no cast scaffold.
   - `RateLimitedResponder` (`adapters/rate_limit.py`) — await `self._inner.respond_to(request)` inside the same semaphore/retry gate the async path uses; `self._inner` typed as `MeteredResponder`.
   - `CliResponder` (`adapters/models.py`) — inline the CLI call (as 395 did for Deterministic), deriving `ModelUsage` by `call_responder_metered`'s stand-in rule.

Do NOT remove any existing method, the `getattr` probes, `call_responder`, the base `Responder` Protocol, or touch `protocols.py` / the call sites. No new signal tag.

## prerequisites

- 395 (ModelRequest/ModelResponse/respond_to on the core adapters)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — "The `Responder` interface" (EnsembleResponder's four-method branch; narrow Protocols)
- `src/substrate/adapters/models.py` — `ModelRequest`/`ModelResponse`/`respond_to` (card 395), `CliResponder`, `call_responder_metered` (the rule), `joined_prompt`
- `src/substrate/adapters/ensemble.py` — `EnsembleResponder` (`_next`, `respond_metered`, `arespond_metered`)
- `src/substrate/adapters/rate_limit.py` — `RateLimitedResponder` (`arespond`, the semaphore/retry gate)
- `.importlinter` (why `MeteredResponder` homes in adapters); `tests/test_model_request_395.py` (the byte-identity pattern); the ensemble/rate-limit tests; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. `ModelUsage` unchanged.
### Invariants
- `MeteredResponder` declares exactly `respond_to`; it homes in `adapters`; `protocols.py` is untouched (lint-imports stays green).
- `EnsembleResponder.respond_to` round-robins in `respond_metered`'s order, forwards via `MeteredResponder`, uses no `getattr`.
- `RateLimitedResponder.respond_to` awaits `self._inner.respond_to` under the existing gate.
- `CliResponder.respond_to` returns `ModelUsage` byte-identical to its current metered path.
- Every existing method, `call_responder`, the base `Responder`, and all call sites are unchanged.

## artifact contract

### Files created or modified
- `adapters/models.py` (MeteredResponder, CliResponder.respond_to), `adapters/__init__.py` (export), `adapters/ensemble.py`, `adapters/rate_limit.py`; `tests/test_respond_to_adapters_396.py`.
### Content assertions
- `grep -n 'class MeteredResponder' src/substrate/adapters/models.py` finds it; `grep -n 'def respond_to' src/substrate/adapters/ensemble.py src/substrate/adapters/rate_limit.py` finds one each.
- `EnsembleResponder.respond_to`'s body contains no `getattr`.
- `git diff src/substrate/protocols.py` is empty.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_respond_to_adapters_396.py tests/test_golden_master_18_360.py` returns 0 (venv, not uv; no `-m realmodel`).
- `.venv/bin/mypy --strict src/substrate/adapters/` returns 0.
- `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- `test_respond_to_adapters_396.py` asserts: `EnsembleResponder.respond_to` visits wrapped responders in `respond_metered`'s order with equal results; `RateLimitedResponder.respond_to` returns the inner's result; `CliResponder.respond_to` usage equals its metered path (mock the CLI subprocess).
- The golden master stays green.
- Rubber Duck Pass: each new method mirrors its existing metered path; nothing else moves.

## done criteria

`MeteredResponder` exists in `adapters`; the three adapters have `respond_to`, each byte-identical to its current metered behavior; `EnsembleResponder.respond_to` uses no `getattr` and no cast scaffold; nothing removed; golden master green; mypy + lint-imports clean.

## self-review checklist
- [ ] `MeteredResponder` in adapters; `protocols.py` untouched; lint-imports green.
- [ ] respond_to on Ensemble/RateLimited/Cli; Ensemble order preserved, no getattr; Cli byte-identical.
- [ ] Golden master byte-unchanged; mypy clean; no method removed; no new tag.
```
