# Sprint 407b — migrate the test bindings off live call_responder_metered (stage 6 finish, 2/3)

```yaml
---
id: 407b
status: closed-partial
status_note: 2026-11-26. Builder read the full SDD kit (named the files). All seven test modules re-pointed off the LIVE call_responder_metered. Two oracle re-points (test_model_request_395.py, test_respond_to_adapters_396.py) move the import to tests.support.frozen_model_calls; assertions/bodies unchanged — "respond_to equals the frozen original" stays live. Four helper re-points (test_metering.py rename + :44/:92/:93, test_assay_control_plane.py:45, test_assay_grader_error_and_qualifiers.py:76, test_assay_realmodel.py:60/84) swap to respond_to(ModelRequest(prompt=...)).text/.usage; no call site passed system= (verified each), so bare prompt=. Deviation resolved on the grounds (correct): test_system_channel_272.py:119's subject is the local Plain double, which has no respond_to — re-pointed its import to the frozen call_responder_metered instead (the test proves no-system prompt-folding, exactly the frozen function's behavior). Graded via the venv: 407b's own targets (395/396/metering/assay_control_plane/assay_grader) 24 passed; no live call_responder_metered import remains in tests; adapters/models.py untouched; CI mypy (src/substrate) clean on 164 files; lint-imports 2 kept/0 broken. CLOSED PARTIAL: the card's "full non-realmodel suite returns 0" gate cannot pass — the tree is 46-red at the clean 407a baseline (5d321193), INDEPENDENT of 407b (count 46 identical before/after, verified by stashing 407b and running the full suite: 46 failed, 1897 passed, 294s). The 46 are a pre-existing escaped regression, not 407b's — see the 2026-11-26 agent-resolved entry below. 407b's delta is clean and necessary for the chain; it closes on its own contracts with the full-suite gate deferred to the regression-fix card.
phase: substrate-refactor-model-interface (sequence stage 6)
pass_kind: functional
depends_on: [407a]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Second of three. Seven test modules import the LIVE `call_responder_metered`; 407c cannot delete it until they stop. Two use it as a byte-identity ORACLE; five use it as a metering HELPER. The two kinds migrate differently.

**Oracle tests — re-point the import to the frozen fixture (card 407a), nothing else.** Their assertion (`respond_to` is byte-identical to the original seam) stays live, now checked against the frozen reference instead of the about-to-be-deleted live function:
- `tests/test_model_request_395.py` — move `call_responder_metered` out of its live import block into `from tests.support.frozen_model_calls import call_responder_metered`. The body (`:40` `old_text, old_usage = await call_responder_metered(responder, _PROMPT, system=system)`; `respond_to` on the next line) is unchanged. The assertion `new.text == old_text` / `new.usage == old_usage` now reads "live `respond_to` equals the frozen original."
- `tests/test_respond_to_adapters_396.py` — same move (`:32`); body at `:132` unchanged.

**Helper tests — re-point the call to live `respond_to`, since they test current metering behavior.** `(text, usage) = await call_responder_metered(r, p)` becomes `_resp = await r.respond_to(ModelRequest(prompt=p)); text, usage = _resp.text, _resp.usage` (byte-identical usage, proven card 395). Drop `call_responder_metered` from each import; add `ModelRequest` where missing:
- `tests/test_metering.py` — `:44`, `:92`, `:93`; rename `test_call_responder_metered_returns_stable_usage` (`:90`) to `test_respond_to_returns_stable_usage` (it asserts `u1 == u2`; the property is `respond_to`'s now).
- `tests/test_assay_control_plane.py` — `:45` `_text, usage = await call_responder_metered(responder, "decide")`.
- `tests/test_assay_grader_error_and_qualifiers.py` — `:76`, same shape.
- `tests/test_assay_realmodel.py` — `:60`, `:84` (realmodel bodies, but the import runs at collection — re-point the import and the two calls).
- `tests/test_system_channel_272.py` — `:119` `asyncio.run(call_responder_metered(driver, "P"))` → `asyncio.run(driver.respond_to(ModelRequest(prompt="P")))`.

After this card, `grep -rn 'call_responder' tests/` hits ONLY `tests/support/frozen_model_calls.py` (the frozen defs), the two oracle tests importing from it, the six `pre*.py` snapshots, and explanatory comments in `test_best_of_n_verified.py`/`test_research_sweep.py`/`test_fanout_review.py`/`test_tool_loop_topology.py` (which describe the stand-in rule the frozen fixture still defines — leave them). No live `substrate.adapters`/`reference._models` import of `call_responder_metered` remains in any test.

Do NOT touch `adapters/models.py`, the live functions, or the re-exports (card 407c). Do NOT change the oracle tests' assertions — only the import source. No new signal tag.

## prerequisites

- 407a (the frozen fixture exists)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `tests/support/frozen_model_calls.py` (the frozen reference, card 407a)
- `src/substrate/adapters/models.py` — `respond_to` on each adapter, `ModelRequest`, `ModelResponse`, `ModelUsage`
- the seven test modules above
- `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags.
### Invariants
- No test imports `call_responder_metered` from `substrate.adapters` or `substrate.reference._models`.
- The two oracle tests import it from `tests.support.frozen_model_calls` and keep their byte-identity assertions.
- The five helper tests call `respond_to`; their usage/text assertions are unchanged in meaning.
- `adapters/models.py` and the live functions are unchanged.

## artifact contract

### Files created or modified
- the seven test modules above.
### Content assertions
- `grep -rnE "from substrate\.(adapters|reference\._models) import.*call_responder_metered" tests/` returns nothing.
- `grep -rn 'call_responder_metered' tests/test_model_request_395.py tests/test_respond_to_adapters_396.py` shows the import now from `tests.support.frozen_model_calls`.
- `git diff src/substrate/adapters/models.py` is empty.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_model_request_395.py tests/test_respond_to_adapters_396.py tests/test_metering.py tests/test_assay_control_plane.py tests/test_assay_grader_error_and_qualifiers.py tests/test_system_channel_272.py -m "not realmodel"` returns 0 (venv, not uv; NO realmodel).
- `.venv/bin/python -m pytest -m "not realmodel"` (full non-realmodel suite) returns 0.
- `.venv/bin/mypy --strict tests/` returns 0 (or the project's configured test-mypy scope; match what CI runs).
- `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- The oracle tests pass: live `respond_to` still equals the frozen original, both system cases.
- The helper tests pass: `respond_to`'s usage is byte-identical to what `call_responder_metered` returned, so the stable-usage and assay assertions hold.
- The full non-realmodel suite collects and passes — no test imports the live `call_responder_metered`.
- Rubber Duck Pass: oracle tests changed import source only; helper tests swapped a tuple return for `ModelResponse` attribute access; no assertion meaning moved.

## done criteria

No test imports the live `call_responder_metered`; the two oracle tests check `respond_to` against the frozen reference; the five helper tests call `respond_to`; the full non-realmodel suite, mypy, and lint-imports are clean; `adapters/models.py` untouched.

## self-review checklist
- [ ] Oracle tests: import re-pointed to the fixture, assertions unchanged.
- [ ] Helper tests: calls on `respond_to`, imports fixed, `test_metering` function renamed.
- [ ] `grep` shows no live `call_responder_metered` import in tests; full non-realmodel suite green; mypy + lint-imports clean; `adapters/models.py` unchanged; no new tag.
```
