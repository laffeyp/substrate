# Sprint 418 — fold-prep: self-contained respond_to for the async/channel shared-helper doubles (stage 6, fold chain)

```yaml
---
id: 418
status: closed
status_note: 2026-11-27. New tests/support/async_respond_to.py with two self-contained helpers (reusing joined_prompt from frozen_model_calls): arespond_respond_to (text = await self.arespond(joined), word-count usage on joined) and channel_respond_to (text = await self.arespond(prompt, system=system) when system present, else await arespond(joined); prompt_tokens on joined regardless of route). Eight doubles across six files moved off scripted_respond_to: arespond branch — _SlowOnCue (test_turn_failure_state_101), _HoldsOnCue (test_append_at_rest_k340), _Recording (test_background_notice_104), _RaisingResponder/_SlowResponder/_FastResponder (test_session_topology_failure_modes); system-channel branch — _Channel (test_environment_baseline_273), Channel (test_system_channel_272). Each (text, usage) byte-identical to its frozen branch by construction (same joined_prompt, same await path, same word-count usage). No arespond body touched (a subclass's arespond still calls self.respond — fine pre-fold; the fold privatises it). Builder correctly STOPPED on Plain (test_system_channel_272): it has no arespond/system_channel and its own test calls call_responder_metered(Plain(),"P") directly on its seam, so Plain stays on scripted_respond_to (resolved in the fold with that direct-call test). Graded by re-running: only test_system_channel_272 still binds scripted_respond_to (Plain), six double files + the new helper changed, full non-realmodel 1938 passed/0 failed (byte-identical), mypy clean 164 files, lint 2 kept, frozen_model_calls.py/scripted_respond_to.py/production/substrate-ui untouched, nothing deleted. scripted_respond_to.py now used only by Plain. The production fold is unblocked: respond_to->respond, remove respond(prompt)+respond_metered+MeteredResponder+_MeteredSeam+getattr probes, retire protocols.Responder, narrow Protocols inherit, DeterministicResponder hash->private (update the 3 subclasses' arespond), rewrite the oracle test 396 + Plain's direct call + test_api_sugar, paired with substrate_boundary.py, graded on the golden master + both repos.
phase: substrate-refactor-model-interface-completion (sequence stage 6)
pass_kind: functional
depends_on: [416, 417]
plan: process/planning/2026-11-27-refactor-stage6-completion/ROADMAP-2026-11-27-stage6-completion.md
---
```

## scope

Fold chain, after 417. Card 417 moved the plain (sync-`respond` fallback) doubles off `scripted_respond_to` onto a self-contained `plain_respond_to`. This card moves the REMAINING `scripted_respond_to` binders — the ones the frozen oracle serves through its async branches — so that after this card no double binds `scripted_respond_to` and the fold's `respond_to`→`respond` rename has no frozen-oracle coupling left to trip on. No production code; test doubles and `tests/support/` only.

The remaining binders, by frozen branch (confirm each by reading it):
- **arespond branch** — the double defines `async def arespond(self, prompt) -> str` and no `system_channel`; the frozen `call_responder` serves it via `await arespond(joined_prompt(system, prompt))`. These: `_SlowOnCue` (test_turn_failure_state_101), `_HoldsOnCue` (test_append_at_rest_k340), `_Recording` (test_background_notice_104) — each a `DeterministicResponder` subclass overriding `arespond`; and `_RaisingResponder`, `_SlowResponder`, `_FastResponder` (test_session_topology_failure_modes).
- **system-channel branch** — the double sets `system_channel = True` and defines `async def arespond(self, prompt, *, system="")`; the frozen `call_responder` serves it via `await arespond(prompt, system=system)` when system text is present, else `await arespond(joined_prompt(system, prompt))`. These: `_Channel` (test_environment_baseline_273), `Channel` (test_system_channel_272).

Do this:
1. Add two self-contained helpers to `tests/support/` (e.g. `async_respond_to.py`):
   - `async def arespond_respond_to(self, request) -> ModelResponse`: `joined = joined_prompt(request.system, request.prompt)`; `text = await self.arespond(joined)`; return `ModelResponse(text, ModelUsage(model=str(getattr(self, "_model", type(self).__name__)), prompt_tokens=len(joined.split()), completion_tokens=len(text.split()), wall_ms=0, estimated=True))`.
   - `async def channel_respond_to(self, request) -> ModelResponse`: `text = await self.arespond(request.prompt, system=request.system) if request.system else await self.arespond(joined_prompt(request.system, request.prompt))`; usage as above but `prompt_tokens=len(joined_prompt(request.system, request.prompt).split())` (the frozen metered rule counts the joined form even when text routes on the system flag).
   Import `joined_prompt` from `tests.support.frozen_model_calls` (reuse it).
2. Change each arespond-branch double's `respond_to = scripted_respond_to` to `respond_to = arespond_respond_to`; each system-channel double's to `respond_to = channel_respond_to`. Fix each file's import.
3. Do NOT touch the doubles' `arespond` bodies (a subclass's `arespond` may call `self.respond` — that is fine pre-fold; the fold privatises it later). Do NOT touch `Plain` (test_system_channel_272) or `test_reply_and_return_262`'s plain doubles (already on `plain_respond_to`). Do NOT edit `frozen_model_calls.py`.

After this card, `grep -rln 'respond_to = scripted_respond_to' tests/` returns nothing; `scripted_respond_to` (the helper) is unused. Leave `tests/support/scripted_respond_to.py` on disk (retired in the fold); do NOT delete it (no-deletions rule). If a double does not fit either branch (e.g. its `arespond` takes other args, or a test calls its seam through `call_responder_metered` directly), LEAVE it on `scripted_respond_to` and report it. No new signal tag. Run `.venv/bin/ruff format` on each edited file.

## prerequisites

- 416, 417

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `tests/support/scripted_respond_to.py`, `tests/support/frozen_model_calls.py` (the arespond + system-channel branches and `joined_prompt`), `tests/support/plain_respond_to.py` (the 417 shape to mirror); `src/substrate/adapters/models.py` (`ModelRequest`/`ModelResponse`/`ModelUsage`)
- the eight double files listed above; the 2026-11-27 fold-inventory BLACKBOARD entries (08b902a3, ee2006da) and card 417; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags.
### Invariants
- No double binds `respond_to = scripted_respond_to` after this card.
- `arespond_respond_to` / `channel_respond_to` reproduce the frozen arespond / system-channel `(text, usage)` byte-for-byte.
- `frozen_model_calls.py`, `scripted_respond_to.py`, production code, and substrate-ui are unchanged; `Plain` still binds `scripted_respond_to` only if its direct-oracle test forces it (report).

## artifact contract

### Files created or modified
- `tests/support/async_respond_to.py` (new) and the eight double files listed.
### Content assertions
- `grep -rln 'respond_to = scripted_respond_to' tests/` returns nothing (or only files the report names as STOPed, e.g. Plain's).
- `git diff --stat` shows only the new helper file and the migrated double files.
### Command exit codes
- `.venv/bin/python -m pytest -m "not realmodel"` returns 0 (matches the pre-change 1938).
- `.venv/bin/mypy --strict src/substrate/` returns 0 (unchanged); `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- The migrated files' tests pass unchanged: the async/channel helpers yield the same `(text, usage)` the frozen branches did; the slow/hold-on-cue sleeps and the cancellation tests still exercise `arespond`.
- Rubber Duck Pass: `scripted_respond_to` has no binder left; each double scripts through its own `arespond`; no record byte changed.

## done criteria

No double binds `scripted_respond_to` (save any STOPed and reported); the async and system-channel helpers are byte-identical to the frozen branches; the full non-realmodel suite passes unchanged; mypy and lint clean; the frozen oracle, `scripted_respond_to.py`, production, and substrate-ui untouched.

## self-review checklist
- [ ] Two helpers reproduce the arespond and system-channel frozen branches exactly (text routing + word-count usage on the joined form).
- [ ] Every arespond/subclass/system-channel binder moved; no `respond_to = scripted_respond_to` left except any reported STOP.
- [ ] Full non-realmodel suite green (1938); mypy + lint clean; frozen oracle + production + substrate-ui untouched; no new tag; nothing deleted.
```
