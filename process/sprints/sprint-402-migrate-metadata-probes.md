# Sprint 402 — migrate the metadata probes to typed access (stage 6 redo)

```yaml
---
id: 402
status: closed
status_note: 2026-11-26. Builder read the full SDD kit (named the files). ModelIntrospection(Protocol, runtime_checkable) added to adapters/models.py:216 (context_tokens(self)->int + a read-only model property), exported; a public model property on OllamaResponder (:384) returns self._model (__init__ stays the single writer). Public-model decision (agent-resolved): the Protocol declares a public model rather than naming private _model, so the probe reaches the id by typed isinstance, not getattr into a private member — grounds: card-400 DriverMetadata precedent (declared metadata in adapters), PRINCIPLES commitment 2, PEP 544. Six probes migrated with exact defaults: transcript command (or () kept), the type(responder).__name__=="DeterministicResponder" check → isinstance(responder, DeterministicResponder), context_tokens → isinstance(ModelIntrospection) + responder.context_tokens(), _model → responder.model or driver_name; session name (757 default "driver", 974 default type name) and command (1431 default ()) → isinstance(DriverMetadata). One sound deviation at transcript:153 — dropped the card's literal redundant inner isinstance since the line already sits inside the isinstance(ModelIntrospection) block (a redundant check would be a dead branch). Verified directly: isinstance(OllamaResponder, ModelIntrospection) True, Deterministic/Cli False; OllamaResponder.model == the ctor id; CliResponder is DriverMetadata only; the two surfaces are disjoint. The card's observation contract named transcript/context tests that do not exist, so the Supervisor added tests/test_metadata_probes_402.py (4 tests pinning the ModelIntrospection/DriverMetadata faithfulness + the public model) to close that guard gap — the OllamaResponder True-branch had no non-realmodel test, the golden master only exercising the DeterministicResponder else-branch. Graded via the venv: golden master byte-identical, capability + the new 402 test pass, mypy --strict clean on 82 files, lint-imports 2 kept/0 broken; call_responder, base Responder, protocols.py untouched.
phase: substrate-refactor-model-interface (sequence stage 6)
pass_kind: functional
depends_on: [400, 401]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Replace the driver-metadata `getattr` probes with `isinstance` narrowing on `DriverMetadata` (card 400) and a new `ModelIntrospection` Protocol, preserving each probe's default exactly.

1. **Add `ModelIntrospection(Protocol)` to `adapters/models.py`** (`@runtime_checkable`, homed in adapters — NOT protocols.py), declaring the introspection OllamaResponder exposes: `context_tokens(...)` (the method, `models.py` — the one that raises `DriverIntrospectionUnavailable` when unknown) and `model` — the model id the record tags. `_model` is private today (`OllamaResponder.__init__` sets `self._model`); expose it as a public `model` property on `OllamaResponder` and declare `model` on the Protocol, rather than naming a private member in a Protocol — this is the cleaner, declared-metadata form the design wants; record the choice. Export `ModelIntrospection`.

2. **Migrate the six metadata probes**, each keeping its exact default:
   - `transcript.py:147` `tuple(... getattr(responder, "command", ()) ...)` → read `responder.command` when `isinstance(responder, DriverMetadata)`, else `()`.
   - `transcript.py:148-150` `type(responder).__name__ == "DeterministicResponder"` → `isinstance(responder, DeterministicResponder)` (a real type check, not a name string; this is the one `DeterministicResponder` name-string check in this function).
   - `transcript.py:151` `live_probe = getattr(responder, "context_tokens", None); if callable(live_probe):` → `if isinstance(responder, ModelIntrospection):` then call `responder.context_tokens(...)` typed.
   - `transcript.py:153` `getattr(responder, "_model", driver_name) or driver_name` → `responder.model if isinstance(responder, ModelIntrospection) else driver_name` (keep the `or driver_name` fallback for an empty id).
   - `session/__init__.py:757` and `:974` `getattr(driver, "name", <default>)` → `driver.name if isinstance(driver, DriverMetadata) else <default>` (keep the exact defaults: `"driver"` at 757, `type(driver).__name__` at 974).
   - `session/__init__.py:1431` `getattr(driver, "command", ())` → `driver.command if isinstance(driver, DriverMetadata) else ()`.

Import `DriverMetadata`, `ModelIntrospection`, `DeterministicResponder` from `substrate.adapters`. Do NOT migrate the `call_responder` call sites (card 403), remove `call_responder`, touch the base `Responder` or `protocols.py`. No new signal tag.

## prerequisites

- 400 (DriverMetadata), 401 (the tool/stream probes gone)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `src/substrate/adapters/models.py` — `DriverMetadata` (card 400), `OllamaResponder.context_tokens` / `self._model` (:330), `DriverIntrospectionUnavailable`
- `src/substrate/topologies/session/transcript.py` — the `_driver_context`/resolve function (probe sites 147-153)
- `src/substrate/topologies/session/__init__.py` — the name/command probes (757, 974, 1431)
- `tests/test_capability_protocols_400.py`; the transcript/context tests (grep `context_tokens` / `driver_context` under `tests/`); `tests/test_golden_master_18_360.py`; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags.
### Invariants
- `ModelIntrospection` declares `context_tokens` + `model`; `OllamaResponder` exposes a public `model`; both home in adapters; `protocols.py` untouched.
- The six metadata probes become `isinstance` narrows with their exact defaults preserved; no `getattr(driver|responder, "command"|"context_tokens"|"_model"|"name")` remains in `session/__init__.py` or `transcript.py`.
- `call_responder`, the base `Responder`, and the session `call_responder` call sites are unchanged.

## artifact contract

### Files created or modified
- `adapters/models.py` (ModelIntrospection + public `model`), `adapters/__init__.py` (export); `session/transcript.py`, `session/__init__.py`.
### Content assertions
- `grep -nE 'class ModelIntrospection' src/substrate/adapters/models.py` finds it.
- `grep -rnE 'getattr\([a-z_]*(driver|responder)[^)]*(command|context_tokens|_model|"name")' src/substrate/topologies/session/__init__.py src/substrate/topologies/session/transcript.py` returns nothing.
- `git diff src/substrate/protocols.py` is empty.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -k "not realmodel" tests/test_capability_protocols_400.py` returns 0, plus the transcript/context tests (venv, not uv; NO realmodel).
- `.venv/bin/mypy --strict src/substrate/topologies/ src/substrate/adapters/` returns 0.
- `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- The golden master passes: session's record byte-unchanged (CI driver is `DeterministicResponder` — `isinstance(driver, DriverMetadata)` is False, so the defaults fire exactly as the `getattr` defaults did).
- The transcript/context tests pass: the context-token resolution for a `ModelIntrospection` driver (OllamaResponder) and the `DeterministicResponder` fixed-context path both unchanged.
- Rubber Duck Pass: each probe is an `isinstance` True exactly when the old `getattr` found the attribute, with the same default on the else branch.

## done criteria

The six metadata probes are typed access behind `isinstance` on `DriverMetadata`/`ModelIntrospection`; `ModelIntrospection` exists with a public `model` on OllamaResponder; the defaults are preserved; the golden master is byte-identical; mypy + lint-imports clean; `call_responder` and the base `Responder` untouched.

## self-review checklist
- [ ] `ModelIntrospection` + public `model`; `protocols.py` untouched; lint-imports green.
- [ ] Six probes migrated with exact defaults; no `getattr(name|command|context_tokens|_model)` in the two files; the `DeterministicResponder` name-string check became `isinstance`.
- [ ] Golden master byte-identical; mypy clean; `call_responder` and base `Responder` untouched; no new tag.
```
