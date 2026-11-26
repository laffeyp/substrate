# Sprint 390 — ModelRequest and the one metered respond (stage 6, model interface)

```yaml
---
id: 390
status: closed
status_note: 2026-11-26. Stage 6's first card, additive only (models.py +62/-0; protocols.py and call_responder/call_responder_metered byte-unchanged). ModelRequest(prompt, system="") and ModelResponse(text, usage) are frozen Structs (models.py:104,118), exported from adapters/__init__. respond_to(ModelRequest)->ModelResponse on DeterministicResponder (models.py:155, body awaits nothing — inline, preserving CI determinism; usage derived by the same word-count rule as call_responder_metered, model="DeterministicResponder") and OllamaResponder (models.py:434, awaits arespond_metered, real ModelUsage, system taken natively). Byte-identity proven: test_model_request_390 asserts respond_to == call_responder_metered on a seeded DeterministicResponder for empty and non-empty system (field-for-field ModelUsage equality). Graded via the venv: 21 passed (byte-identity + golden master — no record changed, no topology calls respond_to yet), mypy --strict clean on 5 files. The Responder Protocol widening, the other adapters, the call-site migration, and removing call_responder + the getattr probes are cards 391-393.
phase: substrate-refactor-model-interface (sequence stage 6)
pass_kind: functional
depends_on: []
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Stage 6 is Branch by Abstraction over the model seam: today `Responder` declares `respond(prompt)->str` but the code reaches a dozen methods by `getattr`, and `call_responder` / `call_responder_metered` (`adapters/models.py:764,797`) branch on `system_channel`, `arespond`, `isinstance(DeterministicResponder)`, and `arespond_metered`. This first card introduces the abstraction BESIDE the old code (new forms before conversions); it removes no branch and no call site yet.

Add two frozen types and one method:

- `ModelRequest` — a frozen Struct carrying the call's input: `prompt: str` and `system: str = ""` (system text becomes a field, per the design, not a `system=` kwarg probed by `_has_system_channel`). Home it in `adapters/models.py` beside `ModelUsage`.
- `ModelResponse` — a frozen Struct carrying `text: str` and `usage: ModelUsage` (the merge: every call returns usage; the plain/metered split goes away at the method level).
- `async def respond_to(self, request: ModelRequest) -> ModelResponse` — the one metered async call, added to the adapters (not yet to the `Responder` Protocol's single-method contract; that protocol widening is card 393's job once every caller is migrated). Each adapter implements its OWN invocation discipline inside this method, so the caller never branches:
  - `DeterministicResponder` runs synchronously inline (its body awaits nothing), preserving the fixed-order determinism CI records depend on (N-DET-1 / conformance check 9), and derives its `ModelUsage` by the SAME word-count rule `call_responder_metered` uses now (prompt/completion token = `len(text.split())`, `wall_ms=0`, `estimated=True`, `model` = its identity) — byte-identical.
  - `OllamaResponder` awaits its async client and returns the provider's real `ModelUsage`, taking `system` natively (it sets `system_channel=True` today); a responder with no native system channel folds `system` into the prompt by the existing `joined_prompt` rule.

The behavior guard is byte-identity: a Producer that calls `respond_to` must record the SAME `ModelUsage` and text it records through `call_responder_metered` today. Prove it by calling both paths on the same `DeterministicResponder` and asserting equal `ModelResponse`/`ModelUsage`. Do NOT change `call_responder`, the call sites, the `getattr` probes, or the `Responder` Protocol in this card. Do NOT invent a signal tag — `ModelUsage` is unchanged.

Capabilities declared at construction (the `getattr` probes' replacement) and the tool/stream/metadata seams come in cards 391–393; this card is the core request/response merge only.

## prerequisites

- none (stage 6 is independent of stages 3–5 in its code)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` — the "Model interface" section (the `respond` / capability-Protocol design; Branch by Abstraction; system text as a `ModelRequest` field; the merged metered method)
- `src/substrate/adapters/models.py` — `ModelUsage` (:78), `DeterministicResponder` (:102), `OllamaResponder` (:163), `call_responder` (:764), `call_responder_metered` (:797), `_has_system_channel`/`joined_prompt` (:753,758)
- `src/substrate/protocols.py` — the current `Responder` Protocol (:49) — read, do not change in this card
- `src/substrate/adapters/__init__.py` — the adapter exports
- `tests/test_golden_master_18_360.py` and a model-path test (grep `call_responder_metered` under `tests/`) — the byte-identity guard; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. `ModelUsage` is produced unchanged.
### Invariants
- `respond_to(ModelRequest)` on `DeterministicResponder` returns a `ModelResponse` whose `text` and `usage` are byte-identical to `call_responder_metered`'s result for the same prompt/system.
- `OllamaResponder.respond_to` awaits its async client and returns the provider's real `ModelUsage`; `system` rides in `ModelRequest`, taken natively where the adapter supports it, else folded by `joined_prompt`.
- `call_responder`, `call_responder_metered`, every call site, every `getattr` probe, and the `Responder` Protocol are unchanged.

## artifact contract

### Files created or modified
- `adapters/models.py` (the two Structs, the `respond_to` method on both adapters); `adapters/__init__.py` (export `ModelRequest`, `ModelResponse`); `tests/test_model_request_390.py`.
### Content assertions
- `grep -nE 'class ModelRequest|class ModelResponse|def respond_to' src/substrate/adapters/models.py` finds all three.
- `call_responder` and `call_responder_metered` bodies are unchanged (`git diff` shows no edit to :764–:825).
### Command exit codes
- `.venv/bin/python -m pytest tests/test_model_request_390.py tests/test_golden_master_18_360.py` returns 0 (venv, not uv).
- `.venv/bin/mypy --strict src/substrate/adapters/` returns 0.

## observation contract

`pass_kind: functional`.
- `test_model_request_390.py` asserts `respond_to` and `call_responder_metered` return equal `(text, ModelUsage)` on a seeded `DeterministicResponder`, for both an empty and a non-empty `system`.
- The golden master stays green (no record changed; the new method is unused by any topology yet).
- Rubber Duck Pass: the new method emits the same `ModelUsage` the old path does; nothing else moves.

## done criteria

`ModelRequest`, `ModelResponse` and `respond_to` exist and are exported; `DeterministicResponder.respond_to` is byte-identical to `call_responder_metered`; `OllamaResponder.respond_to` awaits natively; the old path and all call sites are untouched; the golden master passes; mypy --strict clean.

## self-review checklist
- [ ] `ModelRequest`/`ModelResponse`/`respond_to` added beside the old path; no branch or call site changed.
- [ ] `DeterministicResponder.respond_to` == `call_responder_metered` (shown in the test, both system cases).
- [ ] Golden master byte-unchanged; mypy --strict clean; no new signal tag.
```
