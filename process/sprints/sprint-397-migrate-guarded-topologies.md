# Sprint 397 — migrate the guarded topologies to respond_to (stage 6 redo)

```yaml
---
id: 397
status: closed
status_note: 2026-11-26. Builder read the full SDD kit (named the files). code_review/__init__.py (reviewer+judge), best_of_n_verified.py (drafter + verify: Check | MeteredResponder, keeping base Responder imported for the isinstance(verify, Responder) discriminator), research_sweep.py (reader/critic/synthesizer) migrated off call_responder_metered onto reply = await r.respond_to(ModelRequest(prompt=...)); text,usage = reply.text,reply.usage; params retyped Responder->MeteredResponder (from adapters). All sites used a single positional prompt, no system=, no bare call_responder. Ripple (resolve-and-record, legitimate — the card's observation contract named fanout_review): fanout_review.py's two pass-through annotations retyped to match the narrowed code_review_topology callee (annotation-only, no logic); three test files' spy/raising doubles gained an async respond_to delegating to their recording respond with a word-count ModelUsage (the _VerdictJudge double subclasses DeterministicResponder and inherited respond_to, no change). Graded via the venv: 52 passed (golden master 18 BYTE-IDENTICAL, no record regenerated, + the three topology tests + fanout), mypy --strict clean on 82 files, lint-imports 2 kept/0 broken, no call_responder in the three files, adapters/models.py and protocols.py untouched.
phase: substrate-refactor-model-interface (sequence stage 6)
pass_kind: functional
depends_on: [395, 396]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Replace Conditional with Polymorphism at the first call sites. Move three topologies off `call_responder_metered` onto the adapter's `respond_to`, bounded to the three application topologies that hold a committed `ci_mode` record in the golden master — `code_review`, `best_of_n_verified`, `research_sweep` — so byte-identity is proven directly by `test_golden_master_18_360.py`. `swebench_solver` (non-deterministic, no golden-master guard) and `session` (call sites interleaved with the capability probes) are later cards.

In `code_review/__init__.py`, `applications/best_of_n_verified.py`, `applications/research_sweep.py`: retype each model-calling parameter `Responder` → `MeteredResponder` (from `substrate.adapters` — it is already homed there, card 396), and replace each `text, usage = await call_responder_metered(r, prompt, system=s)` with `reply = await r.respond_to(ModelRequest(prompt=prompt, system=s)); text, usage = reply.text, reply.usage`; a bare `call_responder` site becomes `(await r.respond_to(ModelRequest(prompt=prompt, system=s))).text`. Drop the `call_responder`/`call_responder_metered` import from those three files. Keep the base `Responder` imported where a topology uses `isinstance(x, Responder)` as a discriminator.

Do NOT touch `call_responder`/`call_responder_metered` in `adapters/models.py` (other callers remain), the `getattr` probes, session, tool_loop, swebench, `protocols.py`, or the base `Responder`. No new signal tag — byte-identity is the point.

A test double in these topologies' tests that implements only `respond` and is now passed where `respond_to` is called gets an async `respond_to` delegating to its recording `respond` (so the stand-in's behavior, including a raising stand-in's exception, is preserved exactly).

## prerequisites

- 395, 396 (respond_to on every adapter; MeteredResponder in adapters)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `src/substrate/adapters/models.py` — `MeteredResponder`, `ModelRequest`, `respond_to`, `call_responder_metered` (the behavior being replaced)
- `src/substrate/topologies/code_review/__init__.py`, `applications/best_of_n_verified.py`, `applications/research_sweep.py` — the call sites (grep `call_responder`)
- `tests/test_golden_master_18_360.py` (all three topologies are in the 18), each topology's own test and its `_declared` test; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. `ModelUsage` produced unchanged (byte-identical records).
### Invariants
- The three topologies call `respond_to` via `MeteredResponder`; none imports `call_responder_metered`.
- `call_responder`/`call_responder_metered`, the `getattr` probes, the base `Responder`, `protocols.py`, and all other call sites are unchanged.

## artifact contract

### Files created or modified
- `code_review/__init__.py`, `applications/best_of_n_verified.py`, `applications/research_sweep.py`; any test double now needing `respond_to`.
### Content assertions
- `grep -rn 'call_responder' src/substrate/topologies/code_review/__init__.py src/substrate/topologies/applications/best_of_n_verified.py src/substrate/topologies/applications/research_sweep.py` returns nothing.
- `git diff src/substrate/adapters/models.py src/substrate/protocols.py` is empty.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py tests/test_code_review_topology.py tests/test_best_of_n_verified.py tests/test_research_sweep.py tests/test_fanout_review.py` returns 0 (venv, not uv; no `-m realmodel`).
- `.venv/bin/mypy --strict src/substrate/topologies/ src/substrate/adapters/` returns 0.
- `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- The golden master passes: the three `ci_mode` records are byte-identical after the swap (same `ModelUsage`, same text, same order).
- Each topology's own test passes; `fanout_review` (composes code_review) still typechecks.
- Rubber Duck Pass: the model-call frames (`ModelUsage`) are identical; only the call expression changed.

## done criteria

The three guarded topologies call `respond_to` through `MeteredResponder`; none imports `call_responder_metered`; the golden master is byte-unchanged; mypy + lint-imports clean; `call_responder` and the base `Responder` untouched.

## self-review checklist
- [ ] Three topologies migrated; no `call_responder` import remains in them.
- [ ] Golden master byte-identical; each topology's test passes.
- [ ] mypy + lint-imports clean; `adapters/models.py` and `protocols.py` unchanged; no new tag.
```
