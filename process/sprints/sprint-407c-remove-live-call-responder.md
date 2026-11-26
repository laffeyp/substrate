# Sprint 407c — remove the live call_responder family (stage 6 finish, 3/3)

```yaml
---
id: 407c
status: closed
status_note: 2026-11-26. Builder read the full SDD kit (named the files). Branch by Abstraction's removal step on a green suite: _has_system_channel, call_responder, call_responder_metered removed from adapters/models.py + dropped from its __all__; the now-dead top-level `import asyncio` removed too (its only use was call_responder's to_thread; OllamaResponder/CliResponder keep their local `import asyncio as _asyncio`) — a correct extra catch. joined_prompt kept (models.py:950) and still imported + in adapters/__init__.py __all__. The docstrings that explained a mechanism by naming a deleted function rewritten to state the mechanism directly (ModelRequest, DeterministicResponder.respond_to, OllamaResponder.respond/arespond/respond_to, CliResponder.arespond/respond_to) + the two ensemble.py comments; no behavior change. Re-exports dropped from adapters/__init__.py, reference/__init__.py, reference/_models.py (imports + __all__ + module docstrings), joined_prompt kept. Graded by re-running myself: grep call_responder and grep _has_system_channel over src/substrate/ both EMPTY; joined_prompt present + exported; mypy --strict clean on 164 files; lint-imports 2 kept/0 broken; golden master byte-identical (19); FULL non-realmodel suite 1943 passed, 0 FAILED, 14 skipped, 44 deselected (272s) — unchanged from the pre-removal green, since respond_to already produced every record and the removed functions had no callers. The frozen tests/support/frozen_model_calls.py, the oracle tests, the pre*.py snapshots, the base Responder, and _MeteredSeam are untouched. STAGE 6 DONE-WHEN MET: no getattr probe of a Responder remains in live src/substrate/ code — the model interface is narrow typed capability Protocols (ToolCalling/Streaming/DriverMetadata/ModelIntrospection) + one merged metered respond_to, with system text a ModelRequest field. The deferred base-Responder widening (respond_to->respond merge, collapse _MeteredSeam) is a design-vision refinement the SEQUENCE did not gate stage 6 on.
phase: substrate-refactor-model-interface (sequence stage 6)
pass_kind: functional
depends_on: [407a, 407b, 408a, 408b]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Branch by Abstraction's last step, now unblocked: every caller (production and test) is off the live `call_responder` family, and the full non-realmodel suite is green (card 408b). Delete the live functions and the `getattr` probes inside them, closing the SEQUENCE stage-6 done-when — "No getattr probe of a Responder remains."

Remove from `adapters/models.py`:
- `_has_system_channel` (`:959`), `call_responder` (`:970`), `call_responder_metered` (`:1003`) — the three functions and the `getattr(responder, ...)` probes they hold. Drop `"call_responder"` (`:54`) and `"call_responder_metered"` (`:58`) from the module `__all__`.
- Keep `joined_prompt` (`:964`) — the `respond_to` impls and session streaming still call it.

Rewrite the docstrings that explain a mechanism by naming a deleted function — describe the mechanism directly, do not just cut the sentence (the explanation is load-bearing):
- `:111`, `:114` (ModelRequest) — drop "a `system=` kwarg a caller probes for via `_has_system_channel`" / "the old `call_responder` / getattr-probe path"; say `system` is a field each adapter's `respond_to` reads.
- `:275`, `:280` (DeterministicResponder.respond_to) — state the word-count usage rule directly (model = class name, prompt_tokens = `len(joined_prompt(system, prompt).split())`, completion_tokens = `len(text.split())`, wall_ms=0, estimated=True); drop "Added beside `call_responder_metered`, which…".
- `:538`, `:549` (OllamaResponder.respond/arespond) — these say "the path `call_responder` prefers"; say instead that `respond_to` awaits `arespond` for a cancellable call.
- `:561`, `:562` (OllamaResponder.respond_to) — describe what it returns directly (the provider's real `(text, usage)` wrapped as a `ModelResponse`); drop "which this card leaves unchanged."
- `:870` (CliResponder.arespond) — "the path `call_responder` prefers" → the path `respond_to` uses.
- `:937`-`:943` (CliResponder.respond_to) — state the derivation directly (routes the text through `arespond`, system text on its own flag when `system_channel` else folded via `joined_prompt`; word-count usage); drop every "`call_responder_metered`…byte-identical" phrase.

Sweep the two comments in `adapters/ensemble.py` (`:49`, `:74`) that reference `call_responder`/`call_responder_metered` — reword to describe the duck-typing / word-count stand-in rule without the dead name.

Drop the re-exports:
- `adapters/__init__.py` — remove `call_responder`, `call_responder_metered` from the import (`:36`, `:37`) and `__all__` (`:105`, `:106`); KEEP `joined_prompt` (`:38`, `:107`); fix the module docstring (`:6`) "the async `call_responder` helpers."
- `reference/__init__.py` — drop them from the import (`:21`, `:22`) and `__all__` (`:36`, `:38`).
- `reference/_models.py` — drop them from the import (`:22`, `:23`) and `__all__` (`:32`, `:33`); fix the docstring (`:6`).

Out of scope (record, do not touch): the frozen copies in `tests/support/frozen_model_calls.py`, the oracle tests importing from it, and the six `pre*.py` snapshots — they are the preserved "before," like the existing snapshots; the grep is scoped to `src/substrate/`. The `getattr(self, "_model", type(self).__name__)` inside the `respond_to` impls (adapter reading its own identity) stays. The base `Responder` and `_MeteredSeam` stay (the Responder widening is the deferred design-vision refinement). No new signal tag.

Four source files beyond models.py because the removal is atomic: a definition deleted while a re-export or `__all__` still names it fails import/lint. One concept — delete the dead live seam.

## prerequisites

- 407a, 407b, 408a, 408b (every caller migrated; suite green)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `src/substrate/adapters/models.py` — the three functions, the `respond_to` impls, `joined_prompt`, the `__all__`
- `src/substrate/adapters/ensemble.py`, `src/substrate/adapters/__init__.py`, `src/substrate/reference/__init__.py`, `src/substrate/reference/_models.py`
- `tests/support/frozen_model_calls.py` (the frozen copy — context, do NOT touch)
- `tests/test_golden_master_18_360.py`; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags.
### Invariants
- `call_responder`, `call_responder_metered`, `_has_system_channel` do not exist in `src/substrate/`.
- `joined_prompt` still exists in `models.py` and is still exported from `adapters`.
- No `src/substrate/` module imports or re-exports the removed names; no docstring/comment in `src/substrate/` names them.
- The four `respond_to` impls are behaviorally unchanged (docstrings only).

## artifact contract

### Files created or modified
- `adapters/models.py`, `adapters/ensemble.py`, `adapters/__init__.py`, `reference/__init__.py`, `reference/_models.py`.
### Content assertions
- `grep -rn 'call_responder' src/substrate/` returns nothing.
- `grep -rn '_has_system_channel' src/substrate/` returns nothing.
- `grep -n 'def joined_prompt' src/substrate/adapters/models.py` returns one line; `grep -n 'joined_prompt' src/substrate/adapters/__init__.py` still shows the import and the `__all__` entry.
### Command exit codes
- `.venv/bin/python -m pytest -m "not realmodel"` returns 0 — the full non-realmodel suite stays GREEN (venv, not uv; NO realmodel). Report the pass count (expect 1943).
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -m "not realmodel"` returns 0 — byte-identical.
- `.venv/bin/mypy --strict src/substrate/` returns 0.
- `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- The full non-realmodel suite stays green: nothing in `src/substrate/` or `tests/` imports the removed live names (tests use the frozen copies).
- The golden master is byte-identical: `respond_to` already produced every record.
- Rubber Duck Pass: the removed functions had no callers left; the discipline lives in the `respond_to` impls; `joined_prompt` and the `respond_to` behavior are unchanged; the frozen `tests/support` copy is the preserved reference.

## done criteria

`call_responder`, `call_responder_metered`, `_has_system_channel` are gone from `src/substrate/`; no `src/substrate/` module imports, re-exports, or names them; `joined_prompt` stays and stays exported; the full non-realmodel suite is green; the golden master is byte-identical; mypy + lint-imports clean. The SEQUENCE stage-6 done-when — no `getattr` probe of a responder remains in live code — holds.

## self-review checklist
- [ ] Three functions removed; `grep call_responder` / `grep _has_system_channel` over `src/substrate/` return nothing.
- [ ] `joined_prompt` kept and still exported; the docstrings/comments describe mechanisms directly, naming no removed function.
- [ ] Full non-realmodel suite green; golden master byte-identical; mypy + lint-imports clean; frozen fixture, base `Responder`, `_MeteredSeam` untouched; no new tag.
```
