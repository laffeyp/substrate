# Sprint 414 — rewrite test_rate_limit onto respond_to (stage 6 completion, contract chain)

```yaml
---
id: 414
status: closed
status_note: 2026-11-27. Builder read the full SDD kit (named the files) and confirmed the identical gating itself (rate_limit.py respond_to:204 == arespond:155: same _semaphore_for, same async-with-sem around the in-flight call only, same Retry-After/min(60,2**attempt) backoff with sleep outside the scope, same ProviderRateLimited after max_retries; sole difference is arespond's getattr sync-fallback, which respond_to lacks). tests/test_rate_limit.py moved off arespond/respond onto the one async respond_to; one file, no production code. _CountingResponder and _Failing429Responder dropped respond/arespond and gained respond_to (counting double increments/decrements in_flight and returns a word-count stand-in ModelResponse on release; 429 double raises httpx.HTTPStatusError(429) in respond_to); _reset_semaphores_for_tests autouse fixture kept. All 5 wrapper-driving tests on respond_to: shared-semaphore cap (peak_in_flight==2 at cap=2), Retry-After ([2.0,2.0,2.0], attempts==3), ProviderRateLimited after exhaustion (attempts==2), the F1 slot-release-during-retry-sleep regression pin, key isolation; test_ollama_quota_tiers unchanged. No test dropped (no sync-fallback test existed, unlike 413). Graded by re-running: git diff only the one test file, grep clean (no old-method call sites), the file 6 passed, full non-realmodel 1939 passed/0 failed, mypy clean 164 files, lint-imports 2 kept/0 broken, no production moved. Method-subject tests remaining: test_cli_responder_cwd_114, test_cli_prompt_on_stdin, test_cli_responder_cancel_102, test_harness_stream_283, test_metering, test_respond_to_adapters_396.
phase: substrate-refactor-model-interface-completion (sequence stage 6)
pass_kind: functional
depends_on: [413]
plan: process/planning/2026-11-27-refactor-stage6-completion/ROADMAP-2026-11-27-stage6-completion.md
---
```

## scope

Contract chain, next method-subject migrate card (after 413). `tests/test_rate_limit.py` tests `RateLimitedResponder` through `arespond` (and `respond`), the methods the fold removes. Move its coverage onto the surviving `respond_to`. One test file; no production code touched.

Verified in `rate_limit.py`: `respond_to` (`:204`) is gated IDENTICALLY to `arespond` — the SAME per-(provider, model) `_semaphore_for(key, cap)`, the SAME Retry-After/backoff retry loop, the slot held only around the in-flight call and released during the retry sleep (sprint 168 F1). So the concurrency cap, the 429/503 retry, and the `ProviderRateLimited`-after-max-retries behavior the test asserts all hold for `respond_to`, with the in-flight call being `inner.respond_to`.

Do this:
1. The file-local doubles get `respond_to(self, request: ModelRequest) -> ModelResponse` (returning a `ModelResponse`), in place of `respond(prompt)->str`/`arespond(prompt)->str`. A double that must raise 429/503 raises in `respond_to`; a counting double records concurrency in `respond_to`.
2. Move the tests to drive `rl.respond_to(ModelRequest(prompt=...))`: the semaphore cap (N concurrent `respond_to` calls across shared-key wrappers), the Retry-After honoring, exponential backoff, and `ProviderRateLimited` after `max_retries`. Keep `_reset_semaphores_for_tests()` usage. Preserve every distinct assertion (the cap number, the retry count, the raise).
3. ONE behavior with no `respond_to` analogue: `arespond` has a getattr-fallback (`inner` lacks `arespond` → `asyncio.to_thread(inner.respond)`); `respond_to` has NO fallback (it forwards to `inner.respond_to` directly, a metered backend always has it). If a test exercises that sync-fallback path, it has no `respond_to` equivalent — drop it and say so (resolved-here in the report), as 413 did for `test_arespond_falls_back_to_sync`. Do NOT invent a fallback on `respond_to`.

If any OTHER tested behavior does not transfer to `respond_to`, STOP and report it rather than loosen or invent. No new signal tag. Edit with the Edit tool; run `.venv/bin/ruff format` on the file before finishing (the formatter formats, not you).

## prerequisites

- 413

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `tests/test_rate_limit.py` (the test to rewrite), `src/substrate/adapters/rate_limit.py` (read `arespond` AND `respond_to` — they gate identically), `src/substrate/adapters/models.py` (`ModelRequest`, `ModelResponse`, `_MeteredSeam`)
- the 2026-11-27 full-surface-inventory + the card-413 built BLACKBOARD entries; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags.
### Invariants
- `test_rate_limit.py` references `respond_to` only; no `respond`/`arespond`/`arespond_metered` remain in it.
- Every asserted behavior (concurrency cap, Retry-After, backoff, `ProviderRateLimited` after max retries) still has an assertion, now via `respond_to`.
- `rate_limit.py` and all production code are unchanged.

## artifact contract

### Files created or modified
- `tests/test_rate_limit.py` only.
### Content assertions
- `grep -nE '\.respond\(|\.arespond\(|arespond_metered' tests/test_rate_limit.py` returns nothing (only `respond_to`).
- `git diff --stat` shows only that one file.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_rate_limit.py -m "not realmodel"` returns 0.
- `.venv/bin/python -m pytest -m "not realmodel"` returns 0 (nothing else moved).
- `.venv/bin/mypy --strict src/substrate/` returns 0; `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- The rewritten tests pass: `respond_to` is capped by the same semaphore and honors the same retry loop, so the concurrency cap and `ProviderRateLimited` assertions hold.
- Rubber Duck Pass: coverage moved from `arespond` to `respond_to`; every distinct assertion survives except the sync-fallback case, which has no `respond_to` analogue and is dropped with its reason.

## done criteria

`test_rate_limit.py` exercises `RateLimitedResponder` through `respond_to` with the cap/retry/raise assertions preserved; no old-method reference remains; the file and the full non-realmodel suite pass; mypy and lint-imports clean; no production code changed.

## self-review checklist
- [ ] Doubles on `respond_to`; the cap/Retry-After/backoff/`ProviderRateLimited` tests on `respond_to`; the sync-fallback test dropped with its reason.
- [ ] No old-method reference in the file; only `tests/test_rate_limit.py` changed; ruff-formatted.
- [ ] File + full non-realmodel suite green; mypy + lint-imports clean; `rate_limit.py` and all production untouched; no new tag.
```
