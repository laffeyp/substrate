# Sprint 391 — respond_to on the remaining adapters (stage 6, model interface)

```yaml
---
id: 391
status: closed
status_note: 2026-11-26. respond_to added additively to the three remaining adapters, each byte-identical to its current metered path; nothing removed (the only git-diff deletions are two expanded import lines). EnsembleResponder.respond_to (ensemble.py:100) advances the same _next() counter and forwards directly to the wrapped responder's respond_to, no getattr. RateLimitedResponder.respond_to (rate_limit.py:214) awaits self._inner.respond_to inside the same semaphore/retry gate as arespond. CliResponder.respond_to (models.py:814) inlines the CLI call via arespond and derives ModelUsage by call_responder_metered's stand-in rule. Recorded decision (resolve-and-record): the shared Responder Protocol declares only respond() until cards 392-393 widen it, so a direct respond_to call fails mypy --strict; the builder reconciled with a module-private _RespondsTo Protocol + typing.cast in ensemble.py and rate_limit.py — a static type assertion, not runtime duck-typing, interim scaffold the Protocol-widening card removes. Grounds: project — card 391 (no getattr, Protocol stays for later); SDD — resolve-and-record; practice — typing.cast/Protocol. Graded via the venv: 23 passed (4 new order/byte-identity tests + golden master byte-unchanged), mypy --strict clean on 5 files; protocols.py and call_responder untouched.
phase: substrate-refactor-model-interface (sequence stage 6)
pass_kind: functional
depends_on: [390]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Card 390 added `respond_to(ModelRequest) -> ModelResponse` to `DeterministicResponder` and `OllamaResponder`. Complete the seam: add `respond_to` to the three remaining adapters, additive (keep their current methods), each byte-identical to its current metered path:

- **`EnsembleResponder`** (`adapters/ensemble.py:42`) — round-robins over wrapped responders. Its `respond_to` advances the same `_next()` counter and calls the wrapped responder's `respond_to(request)` directly — no `getattr` duck-typing, because every adapter now has `respond_to`. The counter must advance identically to `respond_metered` (one wrapped call per invocation), so a sequence of `respond_to` calls visits the wrapped responders in the same order.
- **`RateLimitedResponder`** (`adapters/rate_limit.py:123`) — wraps an inner responder with the async semaphore. Its `respond_to` awaits `self._inner.respond_to(request)` inside the same semaphore/retry gate the async path uses (`arespond`), so the rate limit still applies and the result is the inner adapter's unchanged.
- **`CliResponder`** (`adapters/models.py`) — shells out to a CLI model. Its `respond_to` wraps the existing CLI call and derives its `ModelUsage` by the same rule its current metered path uses (or the word-count rule if it has none), `estimated` set as today.

Do NOT remove any existing method, the `getattr` probes, `call_responder`, or the `Responder` Protocol (those are cards 392–393). Do NOT touch the call sites. No new signal tag.

## prerequisites

- 390 (ModelRequest/ModelResponse/respond_to exist on the two core adapters)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — the "Model interface" section (`EnsembleResponder` branches on four method combinations; the design folds them into one)
- `src/substrate/adapters/models.py` — `ModelRequest`/`ModelResponse`/`respond_to` (card 390, :104,118,155), `CliResponder`, `call_responder_metered` (:797, the usage-derivation rule), `joined_prompt`
- `src/substrate/adapters/ensemble.py` — `EnsembleResponder` (`_next`, `respond_metered`, `arespond_metered`)
- `src/substrate/adapters/rate_limit.py` — `RateLimitedResponder` (`arespond`, the semaphore/retry gate)
- `tests/test_model_request_390.py` (the byte-identity pattern) and the ensemble/rate-limit tests (grep under `tests/`); `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. `ModelUsage` unchanged.
### Invariants
- `EnsembleResponder.respond_to` round-robins in the same order as `respond_metered` and returns the wrapped responder's `respond_to` result, with no `getattr`.
- `RateLimitedResponder.respond_to` awaits `self._inner.respond_to` under the existing semaphore/retry gate.
- `CliResponder.respond_to` returns `ModelUsage` byte-identical to its current metered path.
- Every existing method, the `getattr` probes, `call_responder`, and the `Responder` Protocol are unchanged.

## artifact contract

### Files created or modified
- `adapters/ensemble.py`, `adapters/rate_limit.py`, `adapters/models.py` (CliResponder only); `tests/test_respond_to_adapters_391.py`.
### Content assertions
- `grep -n 'def respond_to' src/substrate/adapters/ensemble.py src/substrate/adapters/rate_limit.py` finds one each; `CliResponder` gains one.
- `EnsembleResponder.respond_to` contains no `getattr`.
- No existing method is deleted (`git diff` shows additions, not removals of the old methods).
### Command exit codes
- `.venv/bin/python -m pytest tests/test_respond_to_adapters_391.py tests/test_golden_master_18_360.py` returns 0 (venv, not uv).
- `.venv/bin/mypy --strict src/substrate/adapters/` returns 0.

## observation contract

`pass_kind: functional`.
- `test_respond_to_adapters_391.py` asserts: `EnsembleResponder.respond_to` visits wrapped responders in the same order `respond_metered` does and returns equal results; `RateLimitedResponder.respond_to` returns the inner's result; `CliResponder.respond_to` usage equals its metered path (mock the CLI call).
- The golden master stays green (no record changed).
- Rubber Duck Pass: each new method mirrors the existing metered path; nothing else moves.

## done criteria

The three adapters have `respond_to`, each byte-identical to its current metered behavior; `EnsembleResponder.respond_to` uses no `getattr`; nothing is removed; the golden master passes; mypy --strict clean.

## self-review checklist
- [ ] `respond_to` on Ensemble/RateLimited/Cli; additive; no method removed.
- [ ] Ensemble round-robin order preserved, no `getattr`; RateLimited under the gate; Cli usage byte-identical.
- [ ] Golden master byte-unchanged; mypy --strict clean; no new tag.
```
