# Sprint 399 — migrate swebench_solver to respond_to (stage 6 redo)

```yaml
---
id: 399
status: closed
status_note: 2026-11-26. Builder read the full SDD kit (named the files). The four swebench_solver call sites (localize.py, localize_elements.py, reproduction.py, repair.py — repair takes list[MeteredResponder]) migrated off call_responder_metered onto reply = await r.respond_to(ModelRequest(prompt=prompt)); response, usage = reply.text, reply.usage; params retyped Responder→MeteredResponder. Mypy-forced cascade (resolve-and-record, card-398 precedent — a Responder-typed value is not a MeteredResponder): assemble.py (in the graded package, retyped both responders params), assay/swebench_matrix.py and assay/swebench_solve_and_grade.py (pass list[Responder] into swebench_repair_topology — retyped + _wrap_ollama's return); swebench_suite.py uses list[Any], no change. Test doubles across 5 swebench test files gained async respond_to (non-raising build ModelResponse with the word-count ModelUsage; raising delegate through respond). Byte-identity by construction (no site passes system; respond_to == call_responder_metered, card 395); the card-363 repair slot-emission determinism is untouched (test_bundled_swebench_repair reads the committed record, not regenerated). Graded via the venv, NO realmodel/Docker: 19 passed (test_swebench_solver + bundled repair determinism + repro base validate; 50 across all affected swebench tests), full mypy --strict clean on 164 files, lint-imports 2 kept/0 broken, no call_responder in the package, adapters/models.py and protocols.py untouched.
phase: substrate-refactor-model-interface (sequence stage 6)
pass_kind: functional
depends_on: [395, 396, 397, 398]
plan: process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md
---
```

## scope

Migrate the swebench_solver package's four `call_responder_metered` call sites onto `respond_to`, same mechanical change as cards 397/398:

- `swebench_solver/localize.py:76`, `localize_elements.py:132`, `reproduction.py:112`, `repair.py:76` — each a single-positional `response, usage = await call_responder_metered(r, prompt)`. Replace with `reply = await r.respond_to(ModelRequest(prompt=prompt)); response, usage = reply.text, reply.usage`. Retype each model-calling parameter `Responder` → `MeteredResponder` (from `substrate.adapters`); drop the `call_responder_metered` import; keep `Responder` imported only where an `isinstance(x, Responder)` discriminator uses it.

swebench has NO golden-master record (its producers are non-deterministic, so the golden master skips swebench_repair). Byte-identity holds BY CONSTRUCTION — card 395 proved `respond_to` equals `call_responder_metered` for the same prompt, and these sites pass no `system`. The guard is the deterministic swebench tests, which exercise the structure and the repair determinism (card 363): run them with Docker and live-model gates OFF.

Do NOT touch `call_responder`/`call_responder_metered` in `adapters/models.py`, the `getattr` probes, session, tool_loop, the other topologies, `protocols.py`, or the base `Responder`. No new signal tag. Do NOT regenerate any record or fixture — if a determinism test diverges, STOP and report.

## prerequisites

- 395, 396, 397, 398

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `src/substrate/topologies/swebench_solver/localize.py`, `localize_elements.py`, `reproduction.py`, `repair.py` — the call sites
- `src/substrate/adapters/models.py` — `MeteredResponder`, `ModelRequest`, `respond_to`, `call_responder_metered`
- `src/substrate/topologies/code_review/__init__.py` (the card-397 pattern just applied)
- `tests/test_swebench_solver.py`, `tests/test_bundled_swebench_repair.py` (the repair determinism, card 363), `tests/test_swebench_repro_base_validate.py` — the deterministic guards; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. `ModelUsage` produced unchanged.
### Invariants
- The four swebench files call `respond_to` via `MeteredResponder`; none imports `call_responder_metered`.
- The swebench repair determinism is unchanged (`test_bundled_swebench_repair` byte-stable across seeds).
- `call_responder`, the `getattr` probes, the base `Responder`, `adapters/models.py`, `protocols.py` unchanged.

## artifact contract

### Files created or modified
- the four `swebench_solver/*.py`; any test double now needing `respond_to`.
### Content assertions
- `grep -rn 'call_responder' src/substrate/topologies/swebench_solver/` returns nothing.
- `git diff src/substrate/adapters/models.py src/substrate/protocols.py` is empty.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_swebench_solver.py tests/test_bundled_swebench_repair.py tests/test_swebench_repro_base_validate.py -m "not realmodel and not swebench_harness"` returns 0 (venv, not uv; NO realmodel, NO Docker).
- `.venv/bin/mypy --strict src/substrate/topologies/swebench_solver/` returns 0.
- `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- The deterministic swebench tests pass; the repair determinism holds (byte-stable), proving the model-call swap did not perturb the solver's order or payloads.
- Rubber Duck Pass: the `ModelUsage` frames are identical; only the call expression changed; `respond_to` == `call_responder_metered` by card 395.

## done criteria

The four swebench_solver files call `respond_to`; none imports `call_responder_metered`; the deterministic swebench tests pass with realmodel and Docker off; mypy + lint-imports clean; `call_responder` and the base `Responder` untouched.

## self-review checklist
- [ ] Four files migrated; no `call_responder` import remains in the package.
- [ ] Deterministic swebench tests pass; NO realmodel/Docker test in the grade.
- [ ] mypy + lint-imports clean; `adapters/models.py` and `protocols.py` unchanged; no new tag.
```
