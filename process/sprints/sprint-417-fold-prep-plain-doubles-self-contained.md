# Sprint 417 — fold-prep: self-contained respond_to for the plain shared-helper doubles (stage 6, fold chain)

```yaml
---
id: 417
status: closed
status_note: 2026-11-27. New tests/support/plain_respond_to.py (self-contained: text = self._reply(joined_prompt(system,prompt)); word-count ModelUsage; joined_prompt reused from frozen_model_calls), reproducing the frozen fallback branch byte-for-byte. 14 plain doubles across 13 files migrated off scripted_respond_to onto plain_respond_to, each privatising respond->_reply: _TextToolUser + _Fails (test_reply_and_return_262), _Echo (test_prompt_window_261, test_history_by_reference_268), Capture (test_prompt_built_once_261, test_reminder_line_and_session_changed_274, test_changes_reach_next_prompt_300, test_dellm_277), Scripted (test_language_lines_308/310/313), _TwoProbes (test_tool_outputs_sent_once_290), _ReadsOnce (test_compaction_clearing_292), _UppercaseTransform (test_realmodel_demos). The builder CORRECTLY left four the card mis-listed as plain (STOP-and-report per the card's guard): _RaisingResponder/_SlowResponder/_FastResponder (test_session_topology_failure_modes) each define arespond — they take the frozen await arespond(prompt) branch, not the to_thread(self.respond) fallback plain_respond_to reproduces, and _SlowResponder's blocking arespond IS the cancellation test; and Plain (test_system_channel_272) has test_no_system_text_leaves_the_prompt_alone calling call_responder_metered(Plain(), "P") directly asserting .calls — a test OF the frozen seam, so Plain keeps respond. Those stay on scripted_respond_to (my card's scoping error — I listed arespond-bearing and direct-caller doubles as plain). Graded by re-running: only plain_respond_to.py + 13 test files changed, collision grep empty in the migrated files, the 6 special/left files still bind scripted_respond_to, full non-realmodel 1938 passed/0 failed (byte-identical), realmodel demos 11 passed, mypy clean 164 files, lint 2 kept, frozen_model_calls.py / scripted_respond_to.py / production / substrate-ui untouched. Shared-helper doubles remaining on scripted_respond_to: the 2 system_channel (_Channel, Channel) + the 3 DeterministicResponder-subclass (_SlowOnCue/_HoldsOnCue/_Recording) + the 3 arespond doubles + Plain — handled with the fold's per-kind treatment.
phase: substrate-refactor-model-interface-completion (sequence stage 6)
pass_kind: functional
depends_on: [416]
plan: process/planning/2026-11-27-refactor-stage6-completion/ROADMAP-2026-11-27-stage6-completion.md
---
```

## scope

Fold chain, after 416. The shared `tests/support/scripted_respond_to.py` binds `respond_to = scripted_respond_to` on doubles and delegates to the FROZEN `call_responder_metered` (`tests/support/frozen_model_calls.py`), which calls `self.respond(prompt)` on the double. At the fold's `respond_to`→`respond(request)` rename, that binding becomes `respond = scripted_respond_to` and collides with the double's own `respond(prompt)`; and the frozen oracle's `self.respond` call blocks privatising it. Retire that coupling for the PLAIN doubles here (the system_channel and DeterministicResponder-subclass binders are later cards).

The plain doubles bind `respond_to = scripted_respond_to`, define a sync `respond(self, prompt) -> str`, are NOT `DeterministicResponder` subclasses, and set no `system_channel` — so the frozen oracle serves them through its `to_thread(self.respond, joined_prompt(system, prompt))` fallback with a word-count `ModelUsage`. They are (confirm each by grep): `_TextToolUser` and `_Fails` (test_reply_and_return_262), `_Echo` (test_prompt_window_261, test_history_by_reference_268), `Capture` (test_prompt_built_once_261, test_reminder_line_and_session_changed_274, test_changes_reach_next_prompt_300, test_dellm_277), `Scripted` (test_language_lines_308, test_language_producer_310, test_language_view_313), `_TwoProbes` (test_tool_outputs_sent_once_290), `_UppercaseTransform` (test_realmodel_demos), `_ReadsOnce` (test_compaction_clearing_292), `Plain` (test_system_channel_272), `_RaisingResponder` / `_SlowResponder` / `_FastResponder` (test_session_topology_failure_modes).

Do this:
1. Add one self-contained helper to `tests/support/` (e.g. `plain_respond_to.py`): `async def plain_respond_to(self, request: ModelRequest) -> ModelResponse` that computes `joined = joined_prompt(request.system, request.prompt)`, `text = self._reply(joined)`, and returns `ModelResponse(text=text, usage=ModelUsage(model=str(getattr(self, "_model", type(self).__name__)), prompt_tokens=len(joined.split()), completion_tokens=len(text.split()), wall_ms=0, estimated=True))`. Import `joined_prompt` from `tests.support.frozen_model_calls` (reuse the exact function; do not re-implement it). This reproduces the frozen fallback branch BYTE-FOR-BYTE.
2. For each plain double: rename its `def respond(self, prompt: str) -> str` to `def _reply(self, prompt: str) -> str` (body unchanged), and change `respond_to = scripted_respond_to` to `respond_to = plain_respond_to`. Update the file's import.
3. A plain double whose `respond` RAISES (e.g. `_Fails`, `_RaisingResponder`) keeps raising in `_reply`; `plain_respond_to` calls `self._reply(joined)` so the raise propagates exactly as the frozen fallback's `to_thread(self.respond)` did.

Do NOT touch the system_channel doubles (`_Channel` test_environment_baseline_273, `Channel` test_system_channel_272) or the DeterministicResponder-subclass doubles (`_SlowOnCue`, `_HoldsOnCue`, `_Recording`) — they stay on `scripted_respond_to` (later cards). Do NOT edit `frozen_model_calls.py` (the frozen "before") or `scripted_respond_to.py` (still used by the specials). Do NOT touch production code or substrate-ui. No new signal tag. If a "plain" double turns out to have `arespond`, `system_channel`, a `DeterministicResponder` base, or a test that calls its `.respond(` directly, LEAVE it on `scripted_respond_to` and report it. Run `.venv/bin/ruff format` on each edited file.

## prerequisites

- 416

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `tests/support/scripted_respond_to.py`, `tests/support/frozen_model_calls.py` (the frozen fallback branch + `joined_prompt` to reuse); `src/substrate/adapters/models.py` (`ModelRequest`/`ModelResponse`/`ModelUsage`)
- the plain-double files listed above; the 2026-11-27 fold-inventory BLACKBOARD entry (08b902a3) and card 416; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags.
### Invariants
- Every plain double binds `respond_to = plain_respond_to` and scripts through a private `_reply`; none defines a public `respond(self, prompt` or binds `scripted_respond_to`.
- `plain_respond_to` reproduces the frozen fallback `(text, usage)` byte-for-byte (same `joined_prompt`, same word-count `ModelUsage`).
- `frozen_model_calls.py`, `scripted_respond_to.py`, production code, and substrate-ui are unchanged; the system_channel and DeterministicResponder-subclass doubles still bind `scripted_respond_to`.

## artifact contract

### Files created or modified
- `tests/support/plain_respond_to.py` (new) and the plain-double test files listed.
### Content assertions
- `grep -rnE 'def respond\(self, prompt' <the plain-double files>` returns nothing.
- `grep -rln 'scripted_respond_to' tests/` still lists the system_channel + DeterministicResponder-subclass files (test_environment_baseline_273, test_system_channel_272, test_turn_failure_state_101, test_append_at_rest_k340, test_background_notice_104) — they were NOT migrated.
### Command exit codes
- `.venv/bin/python -m pytest -m "not realmodel"` returns 0; `.venv/bin/python -m pytest -m "realmodel" tests/test_realmodel_demos.py` returns 0 (Ollama up — `_UppercaseTransform` is realmodel-gated).
- `.venv/bin/mypy --strict src/substrate/` returns 0 (unchanged); `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- The migrated files' tests pass unchanged: `plain_respond_to` yields the same `(text, usage)` the frozen fallback did, so the session records they assert on are byte-identical.
- Rubber Duck Pass: the frozen-oracle coupling is gone for the plain doubles; each scripts through `_reply`, so the fold's `respond_to`→`respond` cannot collide on them; no record byte changed.

## done criteria

Every plain shared-helper double binds a self-contained `plain_respond_to` and scripts through `_reply`; `plain_respond_to` is byte-identical to the frozen fallback; the system_channel and DeterministicResponder-subclass doubles remain on `scripted_respond_to`; the full non-realmodel suite and the realmodel demos pass; mypy and lint-imports clean; the frozen oracle, production, and substrate-ui untouched.

## self-review checklist
- [ ] `plain_respond_to` reuses `joined_prompt` and reproduces the word-count `ModelUsage` exactly; plain doubles on it, scripting through `_reply`.
- [ ] No `def respond(self, prompt` and no `scripted_respond_to` binding left in the migrated files; the specials still bind `scripted_respond_to`.
- [ ] Full non-realmodel + realmodel-demos green; mypy + lint clean; `frozen_model_calls.py`, `scripted_respond_to.py`, production, substrate-ui untouched; no new tag.
```
