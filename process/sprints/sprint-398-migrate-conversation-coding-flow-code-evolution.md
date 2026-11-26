# Sprint 398 — migrate conversation, coding_flow, code_evolution to respond_to (stage 6 redo)

```yaml
---
id: 398
status: closed
status_note: 2026-11-26. Builder read the full SDD kit (named the files). conversation.py (one bare call_responder → (await r.respond_to(ModelRequest(prompt=user_msg))).text), coding_flow/__init__.py, code_evolution/__init__.py migrated off call_responder_metered onto respond_to; params retyped Responder→MeteredResponder (from adapters); ci_responders/walkthrough builders → list[MeteredResponder]; no topology used isinstance(x, Responder) so the base Responder import dropped cleanly. test_coding_flow.py's _CorrectingStub and _Boom doubles gained an async respond_to delegating to respond (_Boom still raises). Graded via the venv on the deterministic guards only: golden master 18 byte-identical (natural_conversation/_bare guard conversation; no record regenerated), coding_flow (382) and code_evolution (383) declared-equivalence both [], mypy --strict clean on 77 files, lint-imports 2 kept/0 broken; the topologies' own tests 20 passed with the @realmodel test DESELECTED via -m "not realmodel" (the card-393 grading mistake not repeated). adapters/models.py, protocols.py, call_responder, the probes, the base Responder untouched.
phase: substrate-refactor-model-interface (sequence stage 6)
pass_kind: functional
depends_on: [395, 396, 397]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Continue the respond-path migration through the three remaining non-session, non-swebench topologies that call `call_responder` / `call_responder_metered`: `conversation.py`, `coding_flow/__init__.py`, `code_evolution/__init__.py`. Same change as card 397: retype each model-calling parameter `Responder` → `MeteredResponder` (from `substrate.adapters`), replace `text, usage = await call_responder_metered(r, prompt, system=s)` with `reply = await r.respond_to(ModelRequest(prompt=prompt, system=s)); text, usage = reply.text, reply.usage`, and a bare `call_responder` with `(await r.respond_to(ModelRequest(prompt=prompt, system=s))).text`; drop the `call_responder` imports.

The guards differ by topology — state each:
- `conversation` is the substrate of `natural_conversation` / `natural_conversation_bare`, both in the golden-master 18 — the records prove byte-identity after the swap.
- `coding_flow` and `code_evolution` have no committed `ci_mode` record; their guard is each one's `_declared` test (`tests/test_coding_flow_declared_382.py`, `tests/test_code_evolution_declared_383.py` — new run vs the frozen pre-conversion builder, `[]`) and its own non-realmodel tests.

GRADING RULE — do NOT include a realmodel test in the grade. `tests/test_coding_flow.py` contains `@pytest.mark.realmodel test_walkthrough_ensemble_closes_the_loop`, which drives the live Ollama model and stalls (this exact mistake cost a prior session a grade). Run the deterministic guards named above, and if you include `test_coding_flow.py` at all, pass `-m "not realmodel"`.

Keep the base `Responder` imported where a topology uses `isinstance(x, Responder)`. Do NOT touch `call_responder`/`call_responder_metered` in `adapters/models.py`, the `getattr` probes, session, tool_loop, swebench, `protocols.py`, or the base `Responder`. No new signal tag. A test double implementing only `respond` that is now driven through `respond_to` gets an async `respond_to` delegating to its recording `respond` (the card-397 pattern).

## prerequisites

- 395, 396, 397

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `src/substrate/topologies/conversation.py`, `coding_flow/__init__.py`, `code_evolution/__init__.py` — the call sites (grep `call_responder`)
- `src/substrate/adapters/models.py` — `MeteredResponder`, `ModelRequest`, `respond_to`, `call_responder_metered`
- `src/substrate/topologies/code_review/__init__.py` (card 397 — the just-applied pattern)
- `tests/test_golden_master_18_360.py` (natural_conversation guard), `tests/test_coding_flow_declared_382.py`, `tests/test_code_evolution_declared_383.py`; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. `ModelUsage` produced unchanged.
### Invariants
- The three topologies call `respond_to` via `MeteredResponder`; none imports `call_responder`/`call_responder_metered`.
- `natural_conversation` / `natural_conversation_bare` records byte-unchanged; `coding_flow` / `code_evolution` declared-equivalence `[]`.
- `call_responder`, the `getattr` probes, the base `Responder`, `adapters/models.py`, `protocols.py` unchanged.

## artifact contract

### Files created or modified
- `conversation.py`, `coding_flow/__init__.py`, `code_evolution/__init__.py`; any test double now needing `respond_to`.
### Content assertions
- `grep -rn 'call_responder' src/substrate/topologies/conversation.py src/substrate/topologies/coding_flow/__init__.py src/substrate/topologies/code_evolution/__init__.py` returns nothing.
- `git diff src/substrate/adapters/models.py src/substrate/protocols.py` is empty.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py tests/test_coding_flow_declared_382.py tests/test_code_evolution_declared_383.py` returns 0 (venv, not uv; NO realmodel).
- `.venv/bin/mypy --strict src/substrate/topologies/` returns 0.
- `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- The golden master passes: natural_conversation(_bare) byte-unchanged.
- The coding_flow and code_evolution declared-equivalence tests pass (`[]`).
- Rubber Duck Pass: the `ModelUsage` frames are identical; only the call expression changed.

## done criteria

The three topologies call `respond_to`; none imports `call_responder`; natural_conversation records byte-identical and the coding_flow/code_evolution declared tests `[]`; mypy + lint-imports clean; `call_responder` and the base `Responder` untouched.

## self-review checklist
- [ ] Three topologies migrated; no `call_responder` import remains.
- [ ] natural_conversation byte-identical; coding_flow/code_evolution declared `[]`; NO realmodel test in the grade.
- [ ] mypy + lint-imports clean; `adapters/models.py` and `protocols.py` unchanged; no new tag.
```
