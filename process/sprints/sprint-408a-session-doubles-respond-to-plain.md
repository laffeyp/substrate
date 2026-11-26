# Sprint 408a — give the plain session-topology doubles a respond_to seam (regression fix, 1/2)

```yaml
---
id: 408a
status: closed
status_note: 2026-11-26. Builder read the full SDD kit (named the files). tests/support/scripted_respond_to.py created (async scripted_respond_to delegating to the frozen call_responder_metered, returning ModelResponse(text, usage)). Twelve plain-respond session doubles given `respond_to = scripted_respond_to` (import + one class line each, no reply/assertion changed): test_changes_reach_next_prompt_300 (Capture), test_compaction_clearing_292 (_ReadsOnce), test_dellm_277 (Capture), test_history_by_reference_268 (_Echo), test_language_lines_308/producer_310/view_313 (Scripted), test_prompt_built_once_261 (Capture), test_prompt_window_261 (_Echo; the _Compaction record stand-in correctly got no line — not session-driven), test_reminder_line_and_session_changed_274 (Capture), test_reply_and_return_262 (TWO doubles, _TextToolUser and _Fails, each got the line), test_tool_outputs_sent_once_290 (_TwoProbes). Graded by re-running the FULL non-realmodel suite myself (308s): 15 failed, 1928 passed, 14 skipped — down from 45 at HEAD (8257c662); NONE of the twelve files among the failures; all 15 remaining are 408b harness/arespond files (mcp_channel_284 x6, session_topology_failure_modes x3, system_channel_272 x2, turn_failure_state_101, environment_baseline_273, background_notice_104, append_at_rest_k340). The twelve files + golden master pass (79), golden master byte-identical, src/substrate untouched, lint-imports 2 kept. Count landed at 15 not the card's 16 because handoff_control_334 was already green at HEAD in the full suite (the card's 46 was the 5d321193 baseline; HEAD is 45). ORDER-DEPENDENCY noted for 408b: handoff_control_334 passes in the full suite but fails 1/5 in isolation (its harness double lacks respond_to too) — a real order-dependency, not a flake; 408b fixes its double so it passes both alone and in-suite.
phase: substrate-refactor-model-interface (sequence stage 6, regression fix)
pass_kind: functional
depends_on: [407a]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Fix the escaped regression recorded on BLACKBOARD (2026-11-26): the stage-6 session migration moved `session/__init__.py` to `driver.respond_to(ModelRequest(...))` at `:598`/`:793`, but the session-topology tests build inline model doubles that implement only the old `respond`/`arespond` seam, so they fault with `AttributeError: '<Double>' object has no attribute 'respond_to'`. 46 tests across 20 files are red at HEAD. This card fixes the 12 files whose double is PLAIN respond-only (30 of the 46 failures); the arespond/astream/harness doubles are card 408b.

Create a shared helper `tests/support/scripted_respond_to.py`:

```python
"""respond_to for session-topology test doubles that implement only the pre-stage-6 respond/
arespond seam. Stage 6 moved the session to driver.respond_to(ModelRequest(...)); these inline
doubles never grew the method. Delegating to the frozen call_responder_metered makes the
(text, usage) byte-identical to what the session produced before stage 6 — the double is
unchanged, it just gains the new seam."""
from __future__ import annotations
from substrate.adapters import ModelRequest, ModelResponse
from tests.support.frozen_model_calls import call_responder_metered

async def scripted_respond_to(self, request: ModelRequest) -> ModelResponse:
    text, usage = await call_responder_metered(self, request.prompt, system=request.system)
    return ModelResponse(text=text, usage=usage)
```

`call_responder_metered(self, ...)` dispatches on whichever seam the double has: it calls `self.arespond` if present, else `self.respond` (via the frozen `call_responder`), and derives the same word-count `ModelUsage` the pre-stage-6 session recorded. So the result is byte-identical to before the regression.

Apply it to the twelve plain-respond doubles — add `from tests.support.scripted_respond_to import scripted_respond_to` and, inside the double class, the one line `respond_to = scripted_respond_to`:
- `test_changes_reach_next_prompt_300.py` (Capture), `test_compaction_clearing_292.py`, `test_dellm_277.py`, `test_history_by_reference_268.py`, `test_language_lines_308.py` (Scripted), `test_language_producer_310.py` (Scripted), `test_language_view_313.py` (Scripted), `test_prompt_built_once_261.py`, `test_prompt_window_261.py`, `test_reminder_line_and_session_changed_274.py`, `test_reply_and_return_262.py`, `test_tool_outputs_sent_once_290.py`.

Touch ONLY the double classes' definitions (import + the one assignment); change no scripted replies, no assertions, no other test logic. If a file defines more than one double that the session drives, each gets the line. If any of the twelve turns out NOT to be a plain respond-only double driven into the session (e.g. it already fails for another reason), STOP and report rather than forcing the line.

Do NOT touch `adapters/models.py`, `session/__init__.py`, the harness doubles (card 408b), or any non-failing test. No new signal tag.

## prerequisites

- 407a (the frozen fixture exists)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `tests/support/frozen_model_calls.py` (the frozen `call_responder_metered`)
- `src/substrate/adapters/models.py` — `ModelRequest`, `ModelResponse`, `ModelUsage`
- `src/substrate/topologies/session/__init__.py` — the `driver.respond_to(...)` sites (`:598`, `:793`)
- the twelve test files above — read each double before editing
- `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags.
### Invariants
- `tests/support/scripted_respond_to.py` defines `scripted_respond_to`.
- Each of the twelve files' session-driven double has `respond_to = scripted_respond_to`.
- No scripted reply, assertion, or non-double code changed.
- `adapters/models.py` and `session/__init__.py` unchanged.

## artifact contract

### Files created or modified
- `tests/support/scripted_respond_to.py` (new); the twelve test files.
### Content assertions
- `grep -rln 'scripted_respond_to' tests/` shows the helper plus the twelve files.
- `git diff src/substrate/` is empty.
### Command exit codes
- Each of the twelve files passes alone, e.g. `.venv/bin/python -m pytest tests/test_language_lines_308.py tests/test_language_producer_310.py tests/test_language_view_313.py tests/test_changes_reach_next_prompt_300.py -m "not realmodel"` returns 0 (venv, not uv; NO realmodel).
- `.venv/bin/python -m pytest -m "not realmodel"` returns exit code 1 with EXACTLY 16 failed (46 − the 30 failures in these twelve files), 1897+30 passed — the remaining 16 are the harness/mixed files for 408b. Report the exact failed count and that every remaining failure is in a 408b file (test_append_at_rest_k340, test_background_notice_104, test_environment_baseline_273, test_mcp_channel_284, test_turn_failure_state_101, test_session_topology_failure_modes, test_system_channel_272, test_handoff_control_334).
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -m "not realmodel"` returns 0.
- `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- The twelve files go green: the session now gets a working `respond_to` that reproduces the pre-stage-6 (text, usage).
- The golden master is byte-identical (this card touches no src code).
- The full non-realmodel suite drops from 46 failed to 16 failed, and the 16 are all 408b files.
- Rubber Duck Pass: the doubles' `respond`/replies are unchanged; `respond_to` delegates to the frozen reference, so the session records the same bytes it did before the migration broke it.

## done criteria

The helper exists; the twelve plain-respond doubles carry `respond_to = scripted_respond_to`; those files pass; the full non-realmodel suite is at 16 failed (all 408b files); the golden master is byte-identical; lint-imports clean; `src/substrate/` untouched.

## self-review checklist
- [ ] Helper created; twelve doubles carry the one line; no reply/assertion changed.
- [ ] Twelve files green; full suite at exactly 16 failed, all in 408b files; golden master byte-identical.
- [ ] `src/substrate/` unchanged; lint-imports clean; no new tag.
```
