# Sprint 412 (M3) — the contract fold: one respond, paired (stage 6 completion, chain M)

```yaml
---
id: 412
status: superseded
status_note: 2026-11-27. SUPERSEDED — mis-scoped from an incomplete (src-only) inventory, the same error class as the stage-6 failure. builder-412 read the full kit, traced BOTH repos, made no edits, and STOPPED. The card called the fold a "mechanical ~32-site rename of dead methods." It is not. Verified: 50 substrate test files reference the affected surface; the "dead" methods are LIVE TEST SUBJECTS — test_adapters_ensemble.py (11 tests) asserts on EnsembleResponder.respond/respond_metered/arespond/arespond_metered (every method the fold removes), test_rate_limit.py drives RateLimitedResponder.arespond for the semaphore cap, and test_reference/test_cli_responder_*/test_harness_stream_283/test_errors_name_the_value_297 drive CliResponder.respond/arespond and OllamaResponder.respond_metered directly — these need rewrites onto the one method, not a sed. ~30 test doubles carry `def respond(self, prompt)->str` AND `respond_to` whose body calls self.respond(request.prompt); renaming respond_to->respond collides, three coordinated edits per double. ~20 session doubles bind respond_to=scripted_respond_to on DeterministicResponder subclasses that override arespond to call self.respond(prompt) — the fold removes DeterministicResponder.respond(prompt), breaking that inheritance. tests/support/frozen_model_calls.py is the byte-identity ORACLE ("the before, do not edit to track live code") and calls respond/arespond/arespond_metered — editing it bears on golden-master byte-identity and is a design decision, not an atomic-commit edit. substrate-ui carries a SECOND FULL COPY of models.py (harness/fixtures/code/models.py: its own OllamaResponder/CliResponder/DeterministicResponder + respond_metered + the probe at :734) plus ~8 test files with the same double idiom. The contract fold is therefore a large non-mechanical CHAIN, not one card, and the inventory must be re-taken including tests/ and the substrate-ui vendored copy. Re-planned in the 2026-11-27 corrected-inventory BLACKBOARD entry.
phase: substrate-refactor-model-interface-completion (sequence stage 6)
pass_kind: architecture
depends_on: [410, 411]
plan: process/planning/2026-11-27-refactor-stage6-completion/ROADMAP-2026-11-27-stage6-completion.md
---
```

## scope

Chain M contract phase (2026-11-27 inventory entry). Collapse the model-call seam to ONE method. This card does the fold WITHOUT the narrow-Protocol inheritance (that de-recognizes two capability doubles and is card 413/M4). It is cross-repo: removing `respond(prompt)` changes the public `Responder` surface, so substrate-ui's Responder doubles and its `getattr` probe change in the same pair of commits (SEQUENCE "Stages that change the boundary module").

substrate side:
1. `adapters/models.py`: `MeteredResponder` becomes the one `Responder` Protocol with `respond(self, request: ModelRequest) -> ModelResponse` (rename its `respond_to` to `respond`). Remove `_MeteredSeam`. Keep `arespond` (CliResponder) and `arespond_metered` (OllamaResponder) as the private helpers that `respond` calls internally (they have no other callers — inventory).
2. Remove `respond(self, prompt: str) -> str` from `protocols.Responder`, every adapter (`DeterministicResponder`, `OllamaResponder`, `CliResponder`), and both decorators (`EnsembleResponder` in `ensemble.py`, `RateLimitedResponder` in `rate_limit.py`). Remove `respond_metered` (dead) and the decorators' now-dead `arespond`/`arespond_metered`. Each decorator keeps only its `respond` (renamed from `respond_to`, delegating to `inner.respond`).
3. Retire `protocols.Responder`: the merged `Responder` lives in `adapters` (where `ModelRequest` is; `protocols` sits below `adapters`). The 2 importers of `protocols.Responder` move to `adapters`. Preserve the `api.Responder is reference.Responder` identity (`test_api_sugar.py:49`): both re-export the one merged `Responder`.
4. Rename every `respond_to(` → `respond(` at the call sites: the ~32 production sites and the test doubles that carry `respond_to` (the session doubles' `respond_to = scripted_respond_to`, the `scripted_respond_to` helper, `frozen_model_calls.py`'s copy, the oracle tests). Mechanical; verify by grep.
5. `test_api_sugar.py`: its `MyModel` has `respond(prompt)->str` and is asserted `isinstance(Responder)`; move it to the one `respond(request)->ModelResponse` so it still satisfies the merged Responder.

substrate-ui side (paired, `../substrate-ui`): move its Responder test doubles and `.respond(prompt)` callers onto the one `respond(request)->ModelResponse`; the `getattr` probe at `harness/fixtures/code/models.py:734` and its `.respond` callers change with the surface. `substrate_boundary.py` re-exports are updated. (The `build/python/.../site-packages/substrate/` copy is the bundled wheel; not edited.)

Do NOT make the narrow capability Protocols inherit `Responder` (card 413). Do NOT touch the ScriptedResponder consolidation (chain S). No new signal tag. If the surface is larger than one turn can hold green in BOTH repos, STOP and report where to split — do NOT leave either repo red.

## prerequisites

- 410, 411 (the leaf and sync callers migrated)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- the design paper `RESEARCH-2026-11-09-substrate-design-and-boundary-r3.md` §"The `Responder` interface" (lines 386–407), read IN FULL
- `process/planning/2026-11-27-refactor-stage6-completion/ROADMAP-...md`; the 2026-11-27 contract-inventory BLACKBOARD entry
- `src/substrate/protocols.py`, `src/substrate/adapters/models.py`, `ensemble.py`, `rate_limit.py`; `tests/test_api_sugar.py`, `tests/support/scripted_respond_to.py`, `tests/support/frozen_model_calls.py`
- `../substrate-ui/substrate_boundary.py`, `../substrate-ui/harness/fixtures/code/models.py`, and its Responder test doubles; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. `ModelResponse`/`ModelUsage` unchanged; records byte-identical.
### Invariants
- One model-call method remains: `Responder.respond(request: ModelRequest) -> ModelResponse`, in `adapters`. No `respond(prompt)->str`, `respond_to`, `respond_metered`, `MeteredResponder`, or `_MeteredSeam` anywhere.
- `arespond`/`arespond_metered` remain only as private helpers of `respond`.
- The narrow capability Protocols are unchanged (no inheritance yet).
- `api.Responder is reference.Responder` holds.

## artifact contract

### Content assertions
- `grep -rnE '\.respond_to\(|def respond_to|MeteredResponder|_MeteredSeam|respond_metered' src/substrate/ tests/` returns nothing.
- `grep -rnE 'def respond\(self, prompt' src/substrate/` returns nothing.
- `grep -n 'def respond' src/substrate/adapters/models.py` shows the one `respond(self, request: ModelRequest)`.
### Command exit codes
- `.venv/bin/python -m pytest -m "not realmodel"` returns 0; `.venv/bin/python -m pytest -m "realmodel"` returns 0 (Ollama up).
- `.venv/bin/mypy --strict src/substrate/` returns 0; `.venv/bin/lint-imports` reports contracts kept.
- substrate-ui: its build-table commands 1–7 (`cd ../substrate-ui`; ruff check, ruff format, `gen_kinds.py --check`, `npm run build`, `npm run test:unit`, `harness/vm_smoke.ts`, `npm run test:py`) pass. Run `test:py` at least; report what ran.

## observation contract

`pass_kind: architecture`; grade on the FULL gate in BOTH repos. The golden master is byte-identical (the one method produces the same `(text, usage)`). Both repos' suites green; neither left red. Rubber Duck Pass: one method remains; the records do not change; substrate-ui's doubles and probe moved with the surface.

## done criteria

One `Responder.respond(request) -> ModelResponse` in `adapters`; the duplicates, `MeteredResponder`, `_MeteredSeam`, and `protocols.Responder` are gone; `api.Responder is reference.Responder` holds; the golden master is byte-identical; substrate's full non-realmodel and realmodel suites, mypy, lint-imports are clean AND substrate-ui's checks pass; the narrow-Protocol inheritance is untouched.

## self-review checklist
- [ ] One `respond(request)->ModelResponse`; no `respond_to`/`respond(prompt)`/`MeteredResponder`/`_MeteredSeam`; `arespond`/`arespond_metered` are private helpers.
- [ ] `protocols.Responder` retired; `api.Responder is reference.Responder`; `test_api_sugar.MyModel` on the one method; narrow Protocols unchanged.
- [ ] Golden master byte-identical; substrate full non-realmodel AND realmodel green; mypy + lint-imports clean; substrate-ui checks pass; neither repo red; no new tag.
```
