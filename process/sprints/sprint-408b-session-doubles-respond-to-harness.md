# Sprint 408b — give the harness session doubles a respond_to seam (regression fix, 2/2)

```yaml
---
id: 408b
status: closed
status_note: 2026-11-26. Builder read the full SDD kit (named the files). Six arespond-double files given respond_to = scripted_respond_to on each session-driven double (_RaisingResponder/_SlowResponder/_FastResponder, Plain/Channel, _Channel, _SlowOnCue, _Recording, _HoldsOnCue); the :119 frozen call_responder_metered call in test_system_channel_272 left as 407b set it. FakeHarness in test_mcp_channel_284 given system_channel = True. FINDING (builder, correct): system_channel alone left mcp_channel_284 one-red — a THIRD stage-6 Protocol addition had also de-recognized FakeHarness. Card 400 narrowed the model-id/driver-command resolution (session/__init__.py:981,1441) to isinstance(driver, DriverMetadata), and DriverMetadata (models.py:197) requires name AND command; FakeHarness had only name, so usage.model tagged the class name 'FakeHarness' vs the pinned fixture's 'fake-harness' (pre-stage-6 these were getattr(..., default) reads). Builder added command: tuple[str, ...] = () to FakeHarness (inside the double class, no reply/assertion changed), restoring the exact pre-stage-6 DriverMetadata surface and matching tests/fixtures/characterization/mcp_write_file.frames.json byte-for-byte. Judged the faithful completion of the card's intent (make FakeHarness behave as before stage 6) rather than stopping one-red on a contained, unambiguous gap — sound. Graded by re-running the FULL non-realmodel suite myself (304s): 1943 passed, 14 skipped, 44 deselected (realmodel), 0 FAILED. The seven files pass alone (37), golden master byte-identical (19), lint-imports 2 kept/0 broken, src/substrate untouched (diff is the 7 test files, 22 insertions). The escaped regression is CLOSED — the full non-realmodel suite is green. 407c can now remove the live call_responder family on a green suite.
phase: substrate-refactor-model-interface (sequence stage 6, regression fix)
pass_kind: functional
depends_on: [408a]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Close the regression: drive the full non-realmodel suite from 15 failed to 0. 408a fixed the 12 plain-respond doubles; this fixes the remaining seven files (15 failures), which are two separate causes.

**Six files — the double has `arespond` (sync `respond` too, in some); add `respond_to = scripted_respond_to`** (the 408a helper). The frozen `call_responder_metered` has no `arespond_metered` on these, so it routes through the double's own `arespond` (verified: `DeterministicResponder` defines `respond`/`arespond`/`respond_to` but NOT `arespond_metered`). For the three `DeterministicResponder` subclasses, the assignment overrides the inherited `respond_to` (which computes inline and bypasses their overridden `arespond`) and routes through their `arespond`:
- `test_session_topology_failure_modes.py` — `_RaisingResponder` (its `arespond` raises — the raise must propagate to a ProducerFailed, which `scripted_respond_to` preserves), `_SlowResponder`, `_FastResponder`. Each session-driven double gets the line.
- `test_system_channel_272.py` — `Plain` (respond-only) and `Channel` (`arespond` + `system_channel=True`). Both get the line. Leave the `:119` call on the frozen `call_responder_metered` (card 407b) as is.
- `test_environment_baseline_273.py` — `_Channel` (`arespond` + `system_channel=True`).
- `test_turn_failure_state_101.py` — `_SlowOnCue(DeterministicResponder)` (overrides `arespond`).
- `test_background_notice_104.py` — `_Recording(DeterministicResponder)` (overrides `arespond` to record).
- `test_append_at_rest_k340.py` — `_HoldsOnCue(DeterministicResponder)` (overrides `arespond`).

**One file — `test_mcp_channel_284.py`: add `system_channel = True` to `FakeHarness`** (a class attribute beside `name`/`stream_format`). This is card-405 fallout, not the `respond_to` cause: card 405 added `system_channel` as a member of the `StreamingResponder` Protocol, so `isinstance(FakeHarness, StreamingResponder)` went False (FakeHarness declared `astream` + `stream_format` but not `system_channel`), the session stopped taking the streaming path for it, and fell through to `respond_to`. FakeHarness's `astream` takes `*, system=""`, so `system_channel = True` is accurate and restores `_streams(FakeHarness)` → the streaming path runs. Do NOT give FakeHarness a `respond_to` — it is a streaming driver; the fix is to make it a recognized `StreamingResponder` again.

Touch ONLY the double classes (the `respond_to` line, or the `system_channel` attribute). Change no scripted replies, no assertions. Do NOT touch `adapters/models.py`, `session/__init__.py`, or any non-failing test. No new signal tag. `test_handoff_control_334.py` is already green — it imports `Capture` from `test_changes_reach_next_prompt_300` (fixed in 408a); do not touch it.

## prerequisites

- 408a (the helper exists and the plain doubles are fixed)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `tests/support/scripted_respond_to.py`, `tests/support/frozen_model_calls.py`
- `src/substrate/adapters/models.py` — `DeterministicResponder` (`respond`/`arespond`/`respond_to`, no `arespond_metered`), `StreamingResponder` (card 400/405, `system_channel` member)
- `src/substrate/topologies/session/__init__.py` — `_streams` (`:862`), the `driver.respond_to` sites
- the seven test files above — read each double before editing
- `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags.
### Invariants
- The six `arespond`-double files carry `respond_to = scripted_respond_to` on each session-driven double.
- `FakeHarness` in `test_mcp_channel_284.py` has `system_channel = True`.
- No scripted reply, assertion, or non-double code changed; `adapters/models.py` and `session/__init__.py` unchanged.

## artifact contract

### Files created or modified
- the seven test files above.
### Content assertions
- `grep -rln 'scripted_respond_to' tests/` now shows the 408a set plus the six new files.
- `grep -n 'system_channel = True' tests/test_mcp_channel_284.py` returns a line inside `FakeHarness`.
- `git diff src/substrate/` is empty.
### Command exit codes
- The seven files pass alone: `.venv/bin/python -m pytest tests/test_mcp_channel_284.py tests/test_session_topology_failure_modes.py tests/test_system_channel_272.py tests/test_turn_failure_state_101.py tests/test_environment_baseline_273.py tests/test_background_notice_104.py tests/test_append_at_rest_k340.py -m "not realmodel"` returns 0 (venv, not uv; NO realmodel).
- `.venv/bin/python -m pytest -m "not realmodel"` returns 0 — the FULL non-realmodel suite is GREEN (0 failed). Report the exact pass/fail line.
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -m "not realmodel"` returns 0.
- `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- The six `arespond` files go green: the session gets a `respond_to` that routes through each double's `arespond`, so raises, slow timing, recording and hold behaviors all run as before stage 6.
- `test_mcp_channel_284` goes green: FakeHarness is a recognized `StreamingResponder` again, so the session streams it.
- The full non-realmodel suite is 0-failed; the golden master is byte-identical.
- Rubber Duck Pass: the doubles' replies/arespond are unchanged; `respond_to` delegates to the frozen reference; `FakeHarness` regains streaming recognition. No src code moved.

## done criteria

The seven files pass; the full non-realmodel suite is green (0 failed); the golden master is byte-identical; lint-imports clean; `src/substrate/` untouched. The escaped regression is closed and 407c can remove the live `call_responder` family on a green suite.

## self-review checklist
- [ ] Six `arespond`-double files carry the `respond_to` line; `FakeHarness` has `system_channel = True`.
- [ ] Full non-realmodel suite 0-failed; golden master byte-identical.
- [ ] No reply/assertion changed; `src/substrate/` unchanged; lint-imports clean; no new tag.
```
