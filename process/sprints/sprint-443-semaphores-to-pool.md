# Sprint 443 — the rate-limit semaphores move to a passed SemaphorePool (stage 8, wave C, card C1)

```yaml
---
id: 443
status: pending
phase: substrate-refactor-tools (sequence stage 8, wave C — process-wide tables)
pass_kind: architecture
depends_on: [442]
plan: process/planning/2026-12-02-refactor-stage8-tools/ (round 2)
---
```

## scope

The first process-wide table to its owner. `rate_limit.py` holds a module-global `_semaphores: dict[str, asyncio.Semaphore]` (`:104`), one gate per `(provider, model)` key shared across every `RateLimitedResponder` for that key, reached through `_semaphore_for` (`:107`) and cleared by `_reset_semaphores_for_tests` (`:117`) — the exact "a test resets a production module" tell the design names (§ Process-wide tables: "a rate limiter's semaphores belong to the limiter object"). Move the pool into an object the constructor holds and passes.

- Add `class SemaphorePool` to `rate_limit.py`: it owns `self._semaphores: dict[str, asyncio.Semaphore]` and exposes `semaphore_for(key: str, capacity: int) -> asyncio.Semaphore` with the current semantics unchanged (create at `capacity` on first request; a later differing capacity loses to the first; log the same warning on disagreement). A fresh `SemaphorePool()` per test replaces `_reset_semaphores_for_tests`.
- `RateLimitedResponder.__init__(inner, *, key, quota, gates: SemaphorePool)`: store `self._gates` and call `self._gates.semaphore_for(self._key, self._quota.max_concurrent_per_model)` in `respond` (`:160`) in place of `_semaphore_for`. Nothing else in `respond` changes — the slot is still held only around the in-flight call.
- The sole constructor, `swebench_matrix.py:_wrap_ollama` (`:66-73`), takes a `gates: SemaphorePool` and passes it; its caller (the matrix arm construction) creates ONE `SemaphorePool` and threads it through every `_wrap_ollama` call, so wrappers for the same model still share one gate (the invariant `_wrap_ollama`'s docstring states).
- Delete the module globals `_semaphores`, `_semaphore_for`, `_reset_semaphores_for_tests`.

Behaviour-preserving: one pool, keyed by model, shared across the matrix's wrappers — the concurrency cap, the capacity-wins-first rule, and the Retry-After/backoff loop are unchanged; only the pool's home moves from a module global to a passed object. The record is untouched (semaphores are runtime concurrency control, never emitted).

## prerequisites

- 442 (wave B complete).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-02-refactor-stage8-tools/{ROADMAP,REQUIREMENTS,BREAKDOWN}-2026-12-02-stage8-tools-r2.md`.
- `src/substrate/adapters/rate_limit.py` IN FULL — `_semaphores`/`_semaphore_for`/`_reset_semaphores_for_tests` (`:104-120`), `RateLimitedResponder` (`:123-183`), the capacity-disagreement warning.
- `src/substrate/assay/swebench_matrix.py` — `_wrap_ollama` (`:66-73`) and its caller (grep `_wrap_ollama`); where the matrix builds its arms, so the one `SemaphorePool` is created there.
- `tests/test_rate_limit.py`, `tests/test_respond_to_adapters_396.py` — every `_reset_semaphores_for_tests`/`_semaphore_for`/`RateLimitedResponder(` caller; each builds its own `SemaphorePool`.
- Check `WORKING_AGREEMENT.md`'s canonical-home registry: record `SemaphorePool`'s home (`adapters/rate_limit.py`).

## signal contract

### Emits
No new tag. The record is untouched.

### Invariants
- `_semaphores`/`_semaphore_for`/`_reset_semaphores_for_tests` are gone; `SemaphorePool` owns the dict; `RateLimitedResponder` takes `gates` and uses `self._gates.semaphore_for`.
- Wrappers for one model built through `_wrap_ollama` share ONE gate (one `SemaphorePool`, threaded from the matrix); the cap, capacity-wins-first and Retry-After loop are unchanged.
- No module-global mutable semaphore state remains; tests reset by building a fresh pool, not a module function.

## artifact contract

### Files modified
- `src/substrate/adapters/rate_limit.py`, `src/substrate/assay/swebench_matrix.py`
- `tests/test_rate_limit.py`, `tests/test_respond_to_adapters_396.py`
- `WORKING_AGREEMENT.md` (the canonical-home line for `SemaphorePool`)

### Content assertions
- `grep -rn '_semaphores\b\|_semaphore_for\|_reset_semaphores_for_tests' src/substrate` returns nothing.
- `rate_limit.py` defines `class SemaphorePool`; `RateLimitedResponder.__init__` has a `gates` parameter.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_rate_limit.py tests/test_respond_to_adapters_396.py -q` 0.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- A test builds one `SemaphorePool`, wraps two `RateLimitedResponder`s for the SAME key through it, and asserts they share one gate — concurrent `respond` calls past the cap wait, exactly as the module global gave (assert the in-flight count never exceeds `max_concurrent_per_model`). A second test asserts two pools are independent (no cross-test bleed), which is what `_reset_semaphores_for_tests` used to guarantee.
- The capacity-wins-first rule and the Retry-After/backoff behaviour are pinned by the existing rate-limit tests, now driving a pool instance.

## done criteria

The rate-limit semaphores live in a `SemaphorePool` the swebench matrix creates and passes to each `RateLimitedResponder`; the module globals are gone; wrappers for one model share one gate; the cap, capacity-wins-first and Retry-After behaviour are unchanged; tests isolate by building their own pool; the rate-limit tests and the full suite green. C2 then moves the next table (`_CHANNELS` or the context cache) to the session service.

## notes

Behaviour-preserving: the shared-gate invariant is the thing to protect — if two wrappers for one model get different semaphores, the pool is being built per-wrapper instead of threaded. Keep the capacity-wins-first rule and its warning. Do not change `respond`'s slot-holding or the Retry-After loop. `asyncio.Semaphore` still constructs lazily on first async use (needs a loop); `SemaphorePool.semaphore_for` keeps that timing.

## self-review checklist

- [ ] `SemaphorePool` owns the dict; `_semaphores`/`_semaphore_for`/`_reset_semaphores_for_tests` deleted; grep clean.
- [ ] `RateLimitedResponder` takes `gates`; `_wrap_ollama` threads one pool from the matrix; wrappers for one model share one gate (tested).
- [ ] Capacity-wins-first + warning + Retry-After loop unchanged; two pools independent (tested); record untouched.
- [ ] `WORKING_AGREEMENT.md` records `SemaphorePool`'s home; rate-limit tests + full suite + mypy + lint green.
```
