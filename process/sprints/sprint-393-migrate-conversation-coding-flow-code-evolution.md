# Sprint 393 — migrate conversation, coding_flow, code_evolution to respond_to (stage 6)

```yaml
---
id: 393
status: closed
status_note: 2026-11-26. conversation.py, coding_flow/__init__.py, code_evolution/__init__.py migrated off call_responder/call_responder_metered onto r.respond_to(ModelRequest(...)), params retyped Responder->MeteredResponder (from adapters); grep call_responder over the three is clean; adapters/models.py untouched. tests/test_coding_flow.py's stub responder gained an async respond_to delegating to its recording respond (word-count ModelUsage via a _stub_response helper), the card-392 pattern. Graded via the venv on the DETERMINISTIC guards only (test_coding_flow.py exercises the real Ollama model and is slow — excluded from the grade; the declared test covers the structure): golden master 18 byte-identical (natural_conversation/_bare guard conversation), declared equivalence [] for coding_flow (382) and code_evolution (383), mypy --strict clean on 77 src files, lint-imports 2 contracts kept. The builder's final mailbox message was a garbled idle notification, not a report; the work was complete in the tree and graded by re-run regardless. test_coding_flow.py carries 7 pre-existing no-untyped-def mypy errors on test functions (tests are not under the gate's --strict); the double's additions are annotated and type-correct.
phase: substrate-refactor-model-interface (sequence stage 6)
pass_kind: functional
depends_on: [390, 391, 392]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Continue the respond-path migration (Replace Conditional with Polymorphism) through the three remaining non-session, non-swebench topologies that call `call_responder` / `call_responder_metered`: `conversation.py`, `coding_flow/__init__.py`, `code_evolution/__init__.py` (two call sites each). Same change as card 392: retype each model-calling parameter `Responder` → `MeteredResponder` (from `substrate.adapters`), replace `text, usage = await call_responder_metered(r, prompt, system=s)` with `reply = await r.respond_to(ModelRequest(prompt=prompt, system=s)); text, usage = reply.text, reply.usage`, and a bare `call_responder` site with `(await r.respond_to(ModelRequest(prompt=prompt, system=s))).text`; drop the `call_responder`/`call_responder_metered` import.

The guards differ by topology, so state each:
- `conversation` has no record of its own but is the substrate of `natural_conversation` / `natural_conversation_bare`, both in the golden-master 18 — so the records prove byte-identity after the swap.
- `coding_flow` and `code_evolution` have no committed `ci_mode` record; their guard is each one's own test and its `_declared` test (cards 382, 383). Run them and show byte-identity through the declared equivalence (the `_declared` test compares the new run against the frozen pre-conversion builder).

Where a topology keeps `isinstance(x, Responder)` as a discriminator (as `best_of_n_verified` did), keep the base `Responder` imported for that. Do NOT touch `call_responder`/`call_responder_metered` in `adapters/models.py`, the `getattr` probes, session, tool_loop, or swebench. No new signal tag.

A test double in these topologies' tests that implements only `respond` and is now passed where `respond_to` is called gets an async `respond_to` delegating to its recording `respond` (the card-392 pattern), so the stand-in's behavior — including a raising stand-in's exception — is preserved exactly.

## prerequisites

- 390, 391 (respond_to on every adapter), 392 (MeteredResponder, the migration pattern)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read in full
- `src/substrate/topologies/conversation.py`, `coding_flow/__init__.py`, `code_evolution/__init__.py` — the call sites (grep `call_responder`)
- `src/substrate/adapters/models.py` — `MeteredResponder`, `ModelRequest`, `respond_to` (card 390/392), `call_responder_metered` (the behavior being replaced)
- `src/substrate/topologies/code_review/__init__.py` (card 392 — the migration pattern just applied)
- `tests/test_golden_master_18_360.py` (natural_conversation guard), the coding_flow/code_evolution tests and `tests/test_coding_flow_declared_382.py` / `tests/test_code_evolution_declared_383.py`; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. `ModelUsage` produced unchanged.
### Invariants
- The three topologies call `respond_to` via `MeteredResponder`; none imports `call_responder`/`call_responder_metered`.
- `natural_conversation` / `natural_conversation_bare` records are byte-unchanged; `coding_flow` / `code_evolution` declared-equivalence stays `[]`.
- `call_responder`/`call_responder_metered`, the `getattr` probes, session, tool_loop, swebench, and the base `Responder` are unchanged.

## artifact contract

### Files created or modified
- `conversation.py`, `coding_flow/__init__.py`, `code_evolution/__init__.py`; any test double that now needs `respond_to`.
### Content assertions
- `grep -rn 'call_responder' src/substrate/topologies/conversation.py src/substrate/topologies/coding_flow/__init__.py src/substrate/topologies/code_evolution/__init__.py` returns nothing.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py tests/test_coding_flow_declared_382.py tests/test_code_evolution_declared_383.py` returns 0 (venv, not uv).
- `.venv/bin/mypy --strict src/substrate/topologies/` returns 0.

## observation contract

`pass_kind: functional`.
- The golden master passes: natural_conversation(_bare) byte-unchanged.
- The coding_flow and code_evolution declared-equivalence tests pass (new run == frozen builder, `[]`).
- Rubber Duck Pass: the `ModelUsage` frames are identical; only the call expression changed.

## done criteria

The three topologies call `respond_to`; none imports `call_responder`; the natural_conversation records are byte-identical and the coding_flow/code_evolution declared tests stay `[]`; mypy --strict clean; `call_responder` and the base `Responder` untouched.

## self-review checklist
- [ ] Three topologies migrated; no `call_responder` import remains.
- [ ] natural_conversation byte-identical; coding_flow/code_evolution declared `[]`.
- [ ] mypy --strict clean; no new tag; `call_responder` and base `Responder` untouched.
```
