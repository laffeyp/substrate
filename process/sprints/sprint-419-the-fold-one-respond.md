# Sprint 419 — the fold: one respond(request) -> ModelResponse, paired (stage 6 completion)

```yaml
---
id: 419
status: superseded
status_note: 2026-11-28. SUPERSEDED — mis-scoped on the merged Responder's home, caught by builder-419's STOP (it read the full kit, traced both repos, made no edits, reverted clean). The card said the one Responder lives in adapters (per the design), but ModelRequest/ModelResponse live in adapters.models, so a merged Responder referencing them could only live at adapters-or-above; the import-linter layers put adapters ABOVE api, and test_api_sugar.py:49 requires api.Responder is reference.Responder, so api must re-export the one Responder — an api->adapters upward import the contract forbids (verified three ways: module, TYPE_CHECKING, lazy __getattr__). Same incomplete-inventory class as 410/412. Resolved (f1ad4b4c): move the records DOWN to types.py (the bottom layer) so protocols can name them; the merged Responder STAYS in protocols.py (redefined, not retired, not moved to adapters); api/models/reference keep importing Responder from protocols unchanged. The records move is card 419a (done); the fold is re-scoped as 420 (Responder redefined in protocols, not adapters). This card's edit list (adapters/ensemble/rate_limit respond_to->respond + removals, DeterministicResponder hash->_canned + 3 subclasses, the doubles' attribute rename, oracle/Plain/test_api_sugar, substrate-ui's 7 live files) is all correct and carries into 420 unchanged — only the Responder home changes.
phase: substrate-refactor-model-interface-completion (sequence stage 6)
pass_kind: architecture
depends_on: [416, 417, 418]
plan: process/planning/2026-11-27-refactor-stage6-completion/ROADMAP-2026-11-27-stage6-completion.md
---
```

## scope

The contract phase of the model-interface fold (design §"The Responder interface", lines 386-407). Collapse the model-call seam to ONE method, `async def respond(self, request: ModelRequest) -> ModelResponse`, which today is named `respond_to`. This is a single atomic change across substrate and substrate-ui (SEQUENCE "Stages that change the boundary module": paired commits, both gates green together). It necessarily exceeds the ≤2-file sweet spot — a logged bypass (hard rule 10); the design frames it as one Branch-by-Abstraction contract step. The migrate phase is done (production calls `respond_to`); fold-prep (cards 416-418) privatised every test double's sync `respond` to `_reply`/`_say`, so the rename below is collision-free except where this card names a collision.

**substrate side.**
1. `adapters/models.py`: `MeteredResponder` (the Protocol with `respond_to`) becomes the one `Responder`: rename the Protocol to `Responder` and its `respond_to` to `respond(self, request: ModelRequest) -> ModelResponse`. Keep it `runtime_checkable` (isinstance checks presence of `respond`; capabilities are declared by the narrow Protocols, not by signature — runtime_checkable ignores signatures). Remove `_MeteredSeam`.
2. Each adapter — `DeterministicResponder`, `OllamaResponder`, `CliResponder` — : rename its `respond_to` to `respond`; remove its old `respond(self, prompt)` and `respond_metered`. Keep `arespond`, `arespond_metered`, `achat_tools`, `astream` as the private helpers `respond` calls internally. `DeterministicResponder`'s hash body (today `respond(prompt)` at :254) becomes a private `_canned(self, prompt) -> str`; its `respond(request)` calls `self._canned(joined_prompt(...))`.
3. `ensemble.py` and `rate_limit.py`: rename `respond_to` to `respond`; remove their old `respond`, `respond_metered`, `arespond`, `arespond_metered` and the getattr probes (ensemble.py:77/101/108/112, rate_limit.py:177). Each keeps one `respond` delegating to `inner.respond`.
4. `protocols.py`: remove the `Responder` Protocol (lines 49-57) entirely — retire it. The one `Responder` lives in `adapters` (where `ModelRequest` is; `protocols` sits below `adapters`).
5. The two production importers of `protocols.Responder` — `api.py:114` and `adapters/models.py:41` — import `Responder` from `adapters`. Preserve `api.Responder is reference.Responder` (`test_api_sugar.py:49`): both re-export the one merged `Responder`. The test-support importers (`tests/support/pre373_*`, `pre375_*`, `pre376_*`) already import from `reference`/`adapters`; leave them.
6. Repo-wide, rename every remaining `respond_to` to `respond`: production call sites, the ~38 prepped doubles' `respond_to = <helper>` bindings and any `async def respond_to`, and the helpers `tests/support/plain_respond_to.py` / `async_respond_to.py` / `scripted_respond_to.py` (`plain_respond_to`→`plain_respond`, etc., or keep the helper name and only rename the bound attribute — your call, but the ATTRIBUTE each double binds must be `respond`). `frozen_model_calls.py` is the frozen "before" — do NOT rename its internals; it stays calling the old names on whatever double is passed.
7. The three `DeterministicResponder` subclasses whose `arespond` calls `self.respond(prompt)` — `_SlowOnCue` (test_turn_failure_state_101), `_HoldsOnCue` (test_append_at_rest_k340), `_Recording` (test_background_notice_104): change that inner call to `self._canned(prompt)` (the renamed hash).
8. `Plain` (test_system_channel_272) + the oracle test `test_respond_to_adapters_396.py`: `Plain` is called by `call_responder_metered(Plain(), "P")` directly (test_system_channel_272:123) through the frozen oracle, which calls `.respond(prompt)`. Keep a `respond(prompt)`-shaped method the frozen oracle can call on `Plain` — e.g. leave `Plain` bound to `scripted_respond_to` as `respond` is impossible (collision), so rename `Plain`'s scripting method and update the direct call: make `Plain` define `_reply(self, prompt)` and have the test call a thin seam, OR keep `Plain` as the one class that still carries `respond(prompt)` and is NOT asserted against the Protocol. The oracle test's own double keeps `respond_metered` (the frozen comparison target); rewrite the oracle's assertions to compare the new `respond` against `call_responder_metered`. Read both tests and resolve so the frozen oracle still has the method it calls and nothing binds `respond` twice.
9. `test_api_sugar.py`: `MyModel.respond(self, prompt)->str` becomes `async def respond(self, request: ModelRequest) -> ModelResponse`; keep the `isinstance(..., Responder)` asserts (presence of `respond`) and `api.Responder is reference.Responder`.

**substrate-ui side (paired, `../substrate-ui`).** Migrate its live Responder doubles and direct `.respond(prompt)` callers onto `respond(request)`:
- Doubles defining `def respond(self, prompt)->str`: `test_language_shift_route_172.py`, `test_driver_slash_pass_through_123.py`, `test_server_piece_b_review_folds.py` (its `_inner.respond` delegator), `test_end_interrupts_running_turn_107.py:40`, `test_shutdown_interrupts_running_turn_101.py:38` — move to `async def respond(self, request)->ModelResponse` returning a `ModelResponse` (word-count usage) or whatever each asserts.
- Direct callers `responder.respond("...")`: `test_driver_profile_120.py:153/172/187`, `test_old_tilde_workspace_159.py:56` — change to `(await responder.respond(ModelRequest(prompt="..."))).text` (these drive real drivers; keep the asserted substring on `.text`).
- `substrate_boundary.py` imports the adapter CLASSES (constructors unchanged) — its import lines stay; update only what it re-exports if a name changed.
- Update substrate's consumer contract: `tests/substrate_ui_boundary_names.py` + `tests/test_substrate_ui_boundary_contract.py` if any imported name changed (the adapter class names do not).

Do NOT change `ModelRequest`/`ModelResponse`/`ModelUsage` — the records stay byte-identical (one method produces the same `(text, usage)`). No new signal tag. If the surface cannot hold BOTH repos green in one pass, STOP and report the exact split point — do NOT leave either repo red (this is the card-412 discipline: a correct STOP is the job).

## prerequisites

- 416, 417, 418 (all doubles de-coupled)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- the design paper `RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` §"The `Responder` interface" (386-407), read IN FULL
- `process/BLACKBOARD.md` tail: the fold-scope + cross-repo entries (416-418 built, 08b902a3, ee2006da, eef39bf4)
- substrate: `src/substrate/protocols.py`, `adapters/models.py`, `ensemble.py`, `rate_limit.py`, `api.py`; `tests/test_api_sugar.py`, `test_respond_to_adapters_396.py`, `test_system_channel_272.py`, the three subclass-double files, `tests/support/{frozen_model_calls,plain_respond_to,async_respond_to,scripted_respond_to}.py`, `tests/substrate_ui_boundary_names.py`
- substrate-ui: `substrate_boundary.py`, the seven live test files listed; `process/WORKING_AGREEMENT.md` (both repos)

## signal contract

### Emits
No new tags. `ModelRequest`/`ModelResponse`/`ModelUsage` unchanged; records byte-identical.
### Invariants
- Exactly one model-call method: `Responder.respond(request: ModelRequest) -> ModelResponse`, in `adapters`. No `respond(self, prompt)`, `respond_to`, `respond_metered`, `MeteredResponder`, `_MeteredSeam`, or `protocols.Responder` anywhere in `src/`.
- `arespond`/`arespond_metered`/`achat_tools`/`astream` remain only as private helpers.
- No getattr probe of a Responder method remains in EITHER repository (the stage-6 done-when).
- `api.Responder is reference.Responder` holds.

## artifact contract

### Content assertions
- `grep -rnE '\.respond_to\(|def respond_to|respond_to =|MeteredResponder|_MeteredSeam|respond_metered' src/substrate/ tests/` returns nothing (except `frozen_model_calls.py`, the frozen before).
- `grep -rnE 'def respond\(self, prompt' src/substrate/` returns nothing.
- `grep -rnE "getattr\([^,]*, ?[\"'](respond|arespond|respond_metered|arespond_metered)" src/substrate/ ../substrate-ui --include='*.py'` returns nothing outside `frozen_model_calls.py` and substrate-ui `fixtures/`.
### Command exit codes
- substrate: `.venv/bin/python -m pytest -m "not realmodel"` returns 0; `scripts/ci_local.sh` (includes mypy, lint-imports, golden master, realmodel with Ollama up) returns 0.
- substrate-ui: build-table commands 1-7 (`ruff check`, `ruff format --check`, `gen_kinds.py --check`, `npm run build`, `npm run test:unit`, `harness/vm_smoke.ts`, `npm run test:py`) return 0. Report each.

## observation contract

`pass_kind: architecture`; grade on the FULL gate in BOTH repos. The golden master (`tests/test_golden_master_18_360.py`) is byte-identical — the one method produces the same `(text, usage)`. Both repos' suites green; neither left red. Rubber Duck Pass: one method remains; the 18 records do not change; substrate-ui's doubles and callers moved with the surface; no getattr probe of a Responder in either repo.

## done criteria

One `Responder.respond(request) -> ModelResponse` in `adapters`; the duplicates, `MeteredResponder`, `_MeteredSeam`, `protocols.Responder`, and every getattr probe are gone in both repos; `api.Responder is reference.Responder` holds; the golden master is byte-identical; substrate's `ci_local.sh` (non-realmodel AND realmodel) and substrate-ui's build-table 1-7 pass; neither repo red.

## self-review checklist
- [ ] One `respond(request)->ModelResponse`; no `respond_to`/`respond(prompt)`/`respond_metered`/`MeteredResponder`/`_MeteredSeam`/`protocols.Responder`; helpers private.
- [ ] `DeterministicResponder` hash is `_canned`; the three subclasses call it; `Plain` + oracle resolved; `test_api_sugar.MyModel` on the one method; `api.Responder is reference.Responder`.
- [ ] No getattr Responder probe in either repo; golden master byte-identical; substrate ci_local.sh (incl. realmodel) green; substrate-ui 1-7 green; neither repo red; nothing deleted; no new tag.
```
