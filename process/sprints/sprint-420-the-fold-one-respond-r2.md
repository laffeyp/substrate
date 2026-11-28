# Sprint 420 — the fold: one respond(request) -> ModelResponse, paired (stage 6 completion, r2)

```yaml
---
id: 420
status: pending
phase: substrate-refactor-model-interface-completion (sequence stage 6)
pass_kind: architecture
depends_on: [416, 417, 418, "419a (records moved to types)"]
plan: process/planning/2026-11-27-refactor-stage6-completion/ROADMAP-2026-11-27-stage6-completion.md
---
```

## scope

Re-scope of the superseded card 419, with its layering contradiction resolved by card 419a (`ModelRequest`/`ModelResponse`/`ModelUsage` now live in `substrate.types`, the bottom layer, re-exported from `adapters.models`). The contract phase of the model-interface fold (design §"The Responder interface", 386-407): collapse the model-call seam to ONE method, `async def respond(self, request: ModelRequest) -> ModelResponse` (today `respond_to`). One atomic cross-repo change (SEQUENCE: paired commits, both gates green together). Exceeds ≤2 files — a logged bypass (hard rule 10); the design frames it as one Branch-by-Abstraction contract step. The migrate is done; fold-prep (416-418) privatised every double's sync `respond`, so the rename is collision-free except where named.

**THE ONE DIFFERENCE from superseded 419:** the merged `Responder` STAYS in `protocols.py`, redefined — NOT moved to adapters. Because the records are now in `types` (below `protocols`), `protocols.py` can name them. So `api.py:114`, `adapters/models.py:41`, and `reference` keep importing `Responder` from `protocols` UNCHANGED, and `api.Responder is reference.Responder` holds trivially. No `api->adapters` edge. Everything else below is as 419 had it.

**substrate side.**
1. `protocols.py`: REDEFINE the `Responder` Protocol (lines 49-57) — replace `def respond(self, prompt: str) -> str` with `async def respond(self, request: ModelRequest) -> ModelResponse`. Add `from .types import ModelRequest, ModelResponse` (protocols->types is downward, legal). Keep `@runtime_checkable` (isinstance checks presence of `respond`; signatures are ignored, which is why capabilities are declared by the narrow Protocols). Remove `_MeteredSeam` and the old `MeteredResponder` Protocol from `adapters/models.py` (the one `Responder` now in protocols subsumes it).
2. `adapters/models.py` — `DeterministicResponder`, `OllamaResponder`, `CliResponder`: rename each `respond_to` to `respond`; remove each old `respond(self, prompt)` and `respond_metered`. Keep `arespond`, `arespond_metered`, `achat_tools`, `astream` as the private helpers `respond` calls. `DeterministicResponder`'s hash body (`respond(prompt)` at the old :254) becomes `_canned(self, prompt) -> str`; its `respond(request)` calls `self._canned(joined_prompt(...))`.
3. `ensemble.py`, `rate_limit.py`: rename `respond_to` to `respond`; remove their old `respond`, `respond_metered`, `arespond`, `arespond_metered` and the getattr probes (ensemble.py:77/101/108/112, rate_limit.py:177). Each keeps one `respond` delegating to `inner.respond`.
4. Repo-wide, rename every remaining `respond_to` to `respond`: production call sites, the ~38 prepped doubles' `respond_to = <helper>` bindings and any `async def respond_to`, and the helpers `plain_respond_to`/`async_respond_to`/`scripted_respond_to` (rename the bound ATTRIBUTE each double sets to `respond`; the helper function names may stay). Do NOT touch `frozen_model_calls.py` internals (the frozen "before").
5. The three `DeterministicResponder` subclasses whose `arespond` calls `self.respond(prompt)` — `_SlowOnCue`, `_HoldsOnCue`, `_Recording`: change that inner call to `self._canned(prompt)`.
6. `Plain` (test_system_channel_272) + the oracle test `test_respond_to_adapters_396.py`: `Plain` is called by `call_responder_metered(Plain(), "P")` directly through the frozen oracle, which calls `.respond(prompt)`. Resolve so the frozen oracle still has the method it calls and nothing binds `respond` twice on `Plain` (e.g. keep `Plain` carrying a sync `respond(prompt)` the oracle calls and NOT also binding the new async `respond` — read both tests and settle it green). The oracle's own double keeps `respond_metered` (the frozen comparison target); rewrite its assertions to compare the new `respond` against `call_responder_metered`.
7. `test_api_sugar.py`: `MyModel.respond(self, prompt)->str` becomes `async def respond(self, request: ModelRequest) -> ModelResponse`; keep the `isinstance(..., Responder)` asserts and `api.Responder is reference.Responder`.

**substrate-ui side (paired, `../substrate-ui`).** Migrate its live Responder doubles and direct `.respond(prompt)` callers onto `respond(request)`:
- Doubles defining `def respond(self, prompt)->str`: `test_language_shift_route_172.py`, `test_driver_slash_pass_through_123.py`, `test_server_piece_b_review_folds.py`, `test_end_interrupts_running_turn_107.py:40`, `test_shutdown_interrupts_running_turn_101.py:38` → `async def respond(self, request)->ModelResponse`.
- Direct callers `responder.respond("...")`: `test_driver_profile_120.py:153/172/187`, `test_old_tilde_workspace_159.py:56` → `(await responder.respond(ModelRequest(prompt="..."))).text`.
- `substrate_boundary.py` imports the adapter CLASSES (constructors unchanged); import lines stay. Update substrate's consumer contract (`tests/substrate_ui_boundary_names.py`, `tests/test_substrate_ui_boundary_contract.py`) only if an imported name changed (the class names do not).

Do NOT change `ModelRequest`/`ModelResponse`/`ModelUsage` (records byte-identical). No new signal tag. If the surface cannot hold BOTH repos green in one pass, STOP and report the exact split point — do NOT leave either repo red.

## prerequisites

- 416, 417, 418, 419a

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- the design paper §"The `Responder` interface" (386-407), read IN FULL
- `process/BLACKBOARD.md` tail: cards 416-418 built, 419a built (4a2321af), the layering resolution (f1ad4b4c), the cross-repo entry (eef39bf4)
- substrate: `src/substrate/protocols.py`, `types.py`, `adapters/models.py`, `ensemble.py`, `rate_limit.py`, `api.py`; `tests/test_api_sugar.py`, `test_respond_to_adapters_396.py`, `test_system_channel_272.py`, the three subclass-double files, `tests/support/{frozen_model_calls,plain_respond_to,async_respond_to,scripted_respond_to}.py`, `tests/substrate_ui_boundary_names.py`
- substrate-ui: `substrate_boundary.py`, the seven live test files listed; both repos' `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. Records byte-identical.
### Invariants
- Exactly one model-call method: `Responder.respond(request: ModelRequest) -> ModelResponse`, in `protocols` (referencing the records from `types`). No `respond(self, prompt)`, `respond_to`, `respond_metered`, `MeteredResponder`, `_MeteredSeam` anywhere in `src/`.
- `arespond`/`arespond_metered`/`achat_tools`/`astream` remain only as private helpers.
- No getattr probe of a Responder method in EITHER repo (the stage-6 done-when).
- `api.Responder is reference.Responder` holds; `lint-imports` kept.

## artifact contract

### Content assertions
- `grep -rnE '\.respond_to\(|def respond_to|respond_to =|MeteredResponder|_MeteredSeam|respond_metered' src/substrate/ tests/` returns nothing except `frozen_model_calls.py`.
- `grep -rnE 'def respond\(self, prompt' src/substrate/` returns nothing.
- `grep -rnE "getattr\([^,]*, ?[\"'](respond|arespond|respond_metered|arespond_metered)" src/substrate/ ../substrate-ui --include='*.py'` returns nothing outside `frozen_model_calls.py` and substrate-ui `fixtures/`.
### Command exit codes
- substrate: `.venv/bin/python -m pytest -m "not realmodel"` returns 0; `scripts/ci_local.sh` (mypy, lint-imports, golden master, realmodel with Ollama up) returns 0.
- substrate-ui: build-table 1-7 return 0 (report each; run at least ruff + test:unit + test:py).

## observation contract

`pass_kind: architecture`; grade on the FULL gate in BOTH repos. The golden master (`tests/test_golden_master_18_360.py`) is byte-identical. Both suites green; neither left red. Rubber Duck Pass: one method remains; the 18 records unchanged; substrate-ui's doubles and callers moved with the surface; no getattr Responder probe in either repo; `api.Responder is reference.Responder`.

## done criteria

One `Responder.respond(request) -> ModelResponse` in `protocols`; the duplicates, `MeteredResponder`, `_MeteredSeam`, every getattr probe gone in both repos; `api.Responder is reference.Responder`; golden master byte-identical; substrate `ci_local.sh` (incl. realmodel) and substrate-ui 1-7 pass; neither repo red; lint-imports kept.

## self-review checklist
- [ ] One `respond(request)->ModelResponse` in `protocols` (records from `types`); no `respond_to`/`respond(prompt)`/`respond_metered`/`MeteredResponder`/`_MeteredSeam`; helpers private; api/models/reference imports unchanged.
- [ ] `DeterministicResponder` hash is `_canned`; the three subclasses call it; `Plain`+oracle resolved; `test_api_sugar.MyModel` on the one method; `api.Responder is reference.Responder`; lint-imports kept.
- [ ] No getattr Responder probe in either repo; golden master byte-identical; substrate ci_local.sh (incl. realmodel) green; substrate-ui 1-7 green; neither repo red; nothing deleted; no new tag.
```
