# Sprint 405 — migrate the streaming system_channel probe (stage 6 redo)

```yaml
---
id: 405
status: closed
status_note: 2026-11-26. Builder read the full SDD kit (named the files). The system_channel getattr probe in session's streaming path migrated to typed access: (1) system_channel added to StreamingResponder as an @property (NOT a plain annotation — CliResponder.system_channel is a read-only @property, and under mypy --strict a read-only property does not satisfy a settable protocol variable; sibling stream_format is already a @property for the same reason — sound, faithfulness held); (2) _streams is now def _streams(driver) -> TypeGuard[StreamingResponder], so if _streams(driver) narrows driver; (3) _harness_stream retyped driver: Any -> StreamingResponder, _has_system_channel(driver) -> driver.system_channel, joined_prompt kept. Byte-identity by construction (driver.system_channel == _has_system_channel for a real CliResponder; the streaming path is not in CI, golden master unaffected). Graded via the venv: 35 passed (golden master + capability/metadata faithfulness + session e2e, no realmodel), mypy --strict clean on 82 files, lint-imports 2 kept/0 broken; _has_system_channel's definition in adapters/models.py (kept for the removal card), call_responder, base Responder, protocols.py untouched. Every capability getattr probe of a responder is now typed isinstance; the only responder getattr left is inside call_responder/call_responder_metered (arespond, arespond_metered, _has_system_channel, _model), removed with those functions in card 407.
phase: substrate-refactor-model-interface (sequence stage 6)
pass_kind: functional
depends_on: [400, 401]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Replace the last capability `getattr` probe outside `call_responder` — the `system_channel` probe in session's streaming path — with typed access. At `session/__init__.py:899`, `_harness_stream` does `if system_text and _has_system_channel(driver):` where `_has_system_channel` is `bool(getattr(responder, "system_channel", False))`. The driver here is always a streaming driver (the function runs only when `_streams(driver)` holds), and `system_channel` is the streaming driver's property for "my `astream` takes system text natively" (`CliResponder.system_channel`, `models.py:695`).

Do this:

1. **Add `system_channel: bool` to `StreamingResponder`** (`adapters/models.py`, card 400) — a streaming driver declares whether its `astream` takes system natively. `CliResponder` satisfies it (it has the property); confirm the card-400 faithfulness test (`isinstance(CliResponder, StreamingResponder)` True) still holds.
2. **Make `_streams` a `TypeGuard`** — `def _streams(driver: object) -> TypeGuard[StreamingResponder]` (it already returns `isinstance(driver, StreamingResponder) and bool(driver.stream_format)`), so `if _streams(driver):` narrows `driver` to `StreamingResponder` at the call sites.
3. **Retype `_harness_stream(driver: Any, ...)` → `driver: StreamingResponder`** (it is only called under a `_streams(driver)` guard; with the TypeGuard the callers narrow). Replace `_has_system_channel(driver)` → `driver.system_channel`; keep `joined_prompt` (it is a plain function, still used at :902). Drop the `_has_system_channel` from the local import; keep `joined_prompt`.

Do NOT remove `_has_system_channel` from `adapters/models.py` (its internal `call_responder` callers remain until the removal card), `call_responder`, the base `Responder`, or `protocols.py`. No new signal tag.

Byte-identity: the streaming path is not exercised in CI (the CI driver is `DeterministicResponder`, not a `StreamingResponder`), so the golden master is unaffected; `driver.system_channel` equals `_has_system_channel(driver)` for the real streaming driver by construction.

## prerequisites

- 400 (StreamingResponder), 401 (the stream probes migrated, `_streams` exists)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `src/substrate/adapters/models.py` — `StreamingResponder` (card 400), `CliResponder.system_channel` (:695), `_has_system_channel` (:953)
- `src/substrate/topologies/session/__init__.py` — `_streams` (:862), `_harness_stream` (:866, driver: Any), the probe (:899)
- `tests/test_capability_protocols_400.py`, `tests/test_metadata_probes_402.py` (the faithfulness tests); `tests/test_golden_master_18_360.py`; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags.
### Invariants
- `StreamingResponder` gains `system_channel: bool`; `CliResponder` still satisfies it (faithfulness test green).
- `_streams` is a `TypeGuard[StreamingResponder]`; `_harness_stream` takes `StreamingResponder`; `session/__init__.py` no longer calls `_has_system_channel`.
- `_has_system_channel` / `call_responder` in `adapters/models.py`, the base `Responder`, and `protocols.py` are unchanged.

## artifact contract

### Files created or modified
- `adapters/models.py` (system_channel on StreamingResponder), `session/__init__.py`.
### Content assertions
- `grep -n '_has_system_channel' src/substrate/topologies/session/__init__.py` returns nothing.
- `grep -nE "getattr\([a-z_]*(driver|responder)[^)]*system_channel" src/substrate/topologies/` returns nothing.
- `git diff src/substrate/protocols.py` is empty; `_has_system_channel`'s definition in `adapters/models.py` is unchanged.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py tests/test_capability_protocols_400.py tests/test_metadata_probes_402.py tests/test_session_topology_e2e.py -m "not realmodel"` returns 0 (venv, not uv; NO realmodel).
- `.venv/bin/mypy --strict src/substrate/topologies/ src/substrate/adapters/` returns 0.
- `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- The golden master passes (streaming path not exercised in CI; records unchanged).
- The capability faithfulness tests pass: `CliResponder` is still a `StreamingResponder` with the added `system_channel` member.
- Rubber Duck Pass: `driver.system_channel` reads the same value `_has_system_channel(driver)` returned; only the access form changed.

## done criteria

The `system_channel` probe in session's streaming path is typed `driver.system_channel` behind the `StreamingResponder` TypeGuard narrow; `session/__init__.py` no longer calls `_has_system_channel`; the faithfulness tests and golden master pass; mypy + lint-imports clean; `_has_system_channel` in `adapters/models.py` and the base `Responder` untouched.

## self-review checklist
- [ ] `system_channel` on `StreamingResponder`; `CliResponder` still satisfies it; `_streams` is a TypeGuard; `_harness_stream` typed `StreamingResponder`.
- [ ] No `_has_system_channel` / `getattr(system_channel)` in `session/__init__.py`.
- [ ] Golden master + faithfulness tests pass; mypy + lint-imports clean; `_has_system_channel` def and base `Responder` untouched; no new tag.
```
