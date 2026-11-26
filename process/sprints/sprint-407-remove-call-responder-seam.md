# Sprint 407 — remove the call_responder seam (stage 6 finish)

```yaml
---
id: 407
status: superseded
status_note: 2026-11-26. Builder read the full kit and HALTED without editing — correctly. This card's premise ("No caller remains", invariant "No module imports call_responder_metered") is false: removing the functions breaks the non-realmodel suite AT COLLECTION. Verified at grade. Four test modules import call_responder_metered at top level (test_metering.py:27, test_system_channel_272.py:19, test_assay_control_plane.py:31, test_assay_grader_error_and_qualifiers.py:28; test_assay_realmodel.py too) plus the two byte-identity oracle tests (test_model_request_395.py:27, test_respond_to_adapters_396.py:32) — marker filtering runs AFTER import, so `-m "not realmodel"` does not spare them. Six pre*.py historical snapshots (tests/support/pre373_r1_ensemble, pre373_r2_pipeline, pre375_adversarial_pair, pre376_pair_coding, pre382_coding_flow, pre383_code_evolution) import call_responder as frozen old topology code. Plus ensemble.py:49,74 comments and ~10 models.py docstrings reference the names. The real surface is ~15 files, not 4. Superseded by the 407a/407b/407c chain (see the 2026-11-26 agent-resolved BLACKBOARD entry): 407a freezes the old seam into a tests/support fixture and re-points the 6 snapshots to it; 407b migrates the test modules off the live functions (oracle tests check respond_to against the frozen reference; helper tests re-point to respond_to); 407c removes the 3 live functions + re-exports + sweeps the comments/docstrings. The getattr probes inside call_responder are already dead in LIVE code (every production path uses respond_to/isinstance); this chain removes the dead seam itself to meet the literal done-when.
phase: substrate-refactor-model-interface (sequence stage 6)
pass_kind: functional
depends_on: [404, 406]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Branch by Abstraction's last step: every caller now goes through `respond_to`, so delete the old branch and the `getattr` probes inside it. This closes the SEQUENCE stage-6 done-when — "No getattr probe of a Responder remains."

Remove from `adapters/models.py`:
- `call_responder` (`:970`) — its body is the last place a responder is probed: `_has_system_channel(responder)`, `getattr(responder, "arespond", None)`, `isinstance(responder, DeterministicResponder)` + `responder.respond`, `asyncio.to_thread(responder.respond, ...)`. Its discipline (async `arespond` awaited directly = cancellable; `DeterministicResponder` sync = byte-identical CI record, N-DET-1; other blocking responder offloaded to a thread) already lives in each adapter's own `respond_to` (`DeterministicResponder` :273, `OllamaResponder` :557, `CliResponder` :934), so nothing is lost.
- `call_responder_metered` (`:1004`) — `getattr(responder, "arespond_metered", None)`, its `_has_system_channel` probe, `getattr(responder, "_model", ...)`. No caller remains (its one in-tree caller was its own fallback; the `respond_to` impls replaced the rest). The only other mention is a docstring in `respond_to` (`:938`), fixed below.
- `_has_system_channel` (`:959`) — used only by the two functions above (card 405 removed the session caller). Remove it.

Keep `joined_prompt` (`:964`) — the `respond_to` impls and session streaming still call it.

Fix the two `respond_to` docstrings that reference the removed function by name (`DeterministicResponder.respond_to` :273-area, `CliResponder.respond_to` :934): state the word-count stand-in rule directly ("derives a `ModelUsage` by counting `joined_prompt(system, prompt).split()` for the prompt and `text.split()` for the completion, `wall_ms=0`, `estimated=True`") instead of "byte-identical to what `call_responder_metered` returns / which this card leaves unchanged." No behavior change; the derivation is unchanged.

Retire the re-exports (the functions no longer exist):
- `adapters/__init__.py` — drop `call_responder`, `call_responder_metered` from the import block (`:36,37`) and `__all__` (`:105,106`); KEEP `joined_prompt` (`:38,107`). Fix the module docstring line (`:6`) that calls them "the async `call_responder` helpers."
- `reference/__init__.py` — drop `call_responder`, `call_responder_metered` from the import (`:21,22`) and `__all__` (`:36,38`).
- `reference/_models.py` — drop them from the import (`:22,23`) and `__all__` (`:32,33`); fix the docstring line (`:6`).

Out of scope (record, do not touch): the `getattr(self, "_model", type(self).__name__)` inside the `respond_to` impls is the adapter reading its OWN model-identity field with a class-name fallback, not a cross-component probe of a responder passed in; it stays. The base `Responder` Protocol and `_MeteredSeam` stay (widening `Responder` with `respond_to` is the deferred design-vision refinement per the BLACKBOARD, not this card). No new signal tag.

This card touches four files (one in `adapters`, three re-export surfaces) because the removal is atomic: deleting the definition without the re-exports leaves imports pointing at a gone symbol (mypy + lint break). One concept — remove the dead `call_responder` seam — so it stays one card rather than a chain that would have broken intermediate states.

## prerequisites

- 404, 406 (every `call_responder` invocation migrated to `respond_to`)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `src/substrate/adapters/models.py` — the three functions (`:959`, `:970`, `:1004`), the four `respond_to` impls (`:141` Protocol, `:273`, `:557`, `:934`), `joined_prompt` (`:964`)
- `src/substrate/adapters/__init__.py`, `src/substrate/reference/__init__.py`, `src/substrate/reference/_models.py` — the re-export surfaces
- `tests/test_golden_master_18_360.py`; `process/WORKING_AGREEMENT.md`; the SEQUENCE stage-6 "Done when"

## signal contract

### Emits
No new tags. `ModelUsage` unchanged.
### Invariants
- `call_responder`, `call_responder_metered`, `_has_system_channel` do not exist in `adapters/models.py`.
- `joined_prompt` still exists and is still exported from `adapters`.
- No module imports `call_responder` or `call_responder_metered`.
- The four `respond_to` impls are behaviorally unchanged (only two docstrings edited).

## artifact contract

### Files created or modified
- `adapters/models.py`, `adapters/__init__.py`, `reference/__init__.py`, `reference/_models.py`.
### Content assertions
- `grep -rn 'call_responder' src/substrate/ tests/` returns nothing (no def, no call, no import, no `__all__`, no docstring).
- `grep -rn '_has_system_channel' src/substrate/` returns nothing.
- `grep -rn 'def joined_prompt' src/substrate/adapters/models.py` returns one line; `grep -n 'joined_prompt' src/substrate/adapters/__init__.py` still shows the export.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -m "not realmodel"` returns 0 (venv, not uv; NO realmodel) — every record byte-identical.
- `.venv/bin/python -m pytest -m "not realmodel"` (the full non-realmodel suite) returns 0.
- `.venv/bin/mypy --strict src/substrate/` returns 0.
- `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- The golden master passes: removing `call_responder` changes no record, because `respond_to` already produced every one.
- The full non-realmodel suite passes: nothing imported the removed symbols.
- Rubber Duck Pass: the removed functions had no callers (`respond_to` replaced them); the discipline (cancellation, determinism, thread-offload) lives in the `respond_to` impls; `joined_prompt` and the `respond_to` behavior are unchanged.

## done criteria

`call_responder`, `call_responder_metered`, `_has_system_channel` are gone from the codebase; no module imports them; `joined_prompt` stays and stays exported; the golden master is byte-identical; the full non-realmodel suite, mypy, and lint-imports are clean. The SEQUENCE stage-6 done-when — no `getattr` probe of a responder remains — holds.

## self-review checklist
- [ ] Three functions removed; `grep call_responder` / `grep _has_system_channel` over src/ and tests/ return nothing.
- [ ] `joined_prompt` kept and still exported; the two `respond_to` docstrings no longer name the removed function.
- [ ] Golden master byte-identical; full non-realmodel suite green; mypy + lint-imports clean; base `Responder` and `_MeteredSeam` untouched; no new tag.
```
