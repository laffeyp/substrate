# Sprint 411 — async-ify the swebench host path onto respond_to (stage 6 completion, chain M)

```yaml
---
id: 411
status: closed
status_note: 2026-11-27. Builder read the full SDD kit (named the files). RE-SCOPED mid-build to Option A (sync wrapper) after the builder found the async conversion escapes the three assay files: solve_on_host/solve_in_container have two SYNC callers in scripts/ (assay_host_run.py:54, assay_container_run.py:55, each then .strip()) that mypy-on-src and the test suite do not cover, so an async reshape would go green while the scripts broke — the exact green-masks-broken failure this epic exists to fix. Verified at grade (scripts call sync then .strip; _solve_producer runs `await asyncio.to_thread(solve)` in a worker thread; scripts call on the main thread — no running loop in either, so asyncio.run is valid). Option A built: swebench_host.py and swebench_agent.py keep _pick_file/_edit/solve_on_host/solve_in_container SYNC; each file's LOCAL _Responder Protocol redefined to `async def respond_to(self, request: ModelRequest) -> ModelResponse`; each responder.respond(prompt) -> asyncio.run(responder.respond_to(ModelRequest(prompt=...))).text, preserving .strip()/.splitlines(). A second scope-boundary double surfaced (builder stopped for my okay): _Stub in tests/test_assay_swebench_host.py drove the migrated _pick_file on the old respond(prompt) interface; migrated to async respond_to (ModelResponse with a ModelUsage stub), assertions unchanged — three files total. swebench_matrix.py and the two scripts unchanged (the solves stay sync, so asyncio.to_thread(solve) and the scripts' sync patch=solve(); patch.strip() are still correct); async propagated nowhere. Graded by re-running MYSELF: full non-realmodel suite 1943 passed/0 failed (300s), targeted assay+matrix+golden-master 28 passed, mypy --strict clean 164 files, lint-imports 2 kept/0 broken, assay respond( grep empty, git diff exactly the three files; builder's realmodel run 44 passed (swebench realmodel is Docker-gated/skipped, so the non-realmodel matrix test with DeterministicResponder covers the asyncio.run bridge). Design ground: "a blocking implementation is wrapped once at the edge." The two STOP-and-reshape findings (the scripts, the _Stub double) kept the migration honest — both were resolved, not masked. Chain M remaining: the EnsembleResponder/RateLimitedResponder decorators and the adapters' internal respond, then the contract card.
phase: substrate-refactor-model-interface-completion (sequence stage 6)
pass_kind: functional
depends_on: [410]
plan: process/planning/2026-11-27-refactor-stage6-completion/ROADMAP-2026-11-27-stage6-completion.md
---
```

## scope

RE-SCOPED 2026-11-27 to the sync-wrapper shape (Option A), after builder-411 found the async conversion escapes the three files: `solve_on_host`/`solve_in_container` have two SYNC callers outside — `scripts/assay_host_run.py:54` and `scripts/assay_container_run.py:55`, each doing `patch = solve_...(...)` then `patch.strip()`. Making the solves async breaks those scripts at runtime, and mypy-on-`src/` plus the test suite do not cover `scripts/`, so the full gate would go green while the scripts break — the exact failure this epic exists to fix.

Chain M, the three sync swebench callers of the old `respond(prompt)->str` (`assay/swebench_host.py:38,45`; `assay/swebench_agent.py:102`), typed against a file-local `_Responder` Protocol. Keep the solve path SYNC and bridge the one async merged method `respond_to(request) -> ModelResponse` at each call site. This is valid because the call runs with NO running event loop in both contexts: `_solve_producer` runs `solve` via `await asyncio.to_thread(solve)` (a worker thread), and the two scripts call it on the main thread.

Do this (two files only):
1. `assay/swebench_host.py`: change the local `_Responder` Protocol to declare the async merged method (`async def respond_to(self, request: ModelRequest) -> ModelResponse`); `_pick_file`, `_edit`, `solve_on_host` stay `def` (sync). The two `responder.respond(prompt)` sites become `asyncio.run(responder.respond_to(ModelRequest(prompt=prompt))).text`, preserving `.strip()/.splitlines()`. Add `import asyncio` and `from ..adapters import ModelRequest`.
2. `assay/swebench_agent.py`: same local-Protocol change; `solve_in_container` stays sync; `responder.respond(...)` at `:102` becomes `asyncio.run(responder.respond_to(ModelRequest(prompt=...))).text` (inside its `for step in range(max_steps)` loop — one `asyncio.run` per step is correct; the steps are slow model calls).

Do NOT change `swebench_matrix.py` (it stays sync), the two scripts, the decorators, the adapters' `respond`, `respond_to`'s definition, `protocols.Responder`, `MeteredResponder`, `_MeteredSeam`, the capability Protocols, or substrate-ui. No new signal tag. Behavior-preserving: `respond_to` is the merged metered path; `.text` discards usage exactly as bare `respond` returned text; no record changes.

## prerequisites

- 410 (the leaf migrate step; the pattern is set)

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `process/planning/2026-11-27-refactor-stage6-completion/ROADMAP-2026-11-27-stage6-completion.md`; the 2026-11-27 agent-resolved and built BLACKBOARD entries
- `src/substrate/assay/swebench_host.py`, `swebench_agent.py`, `swebench_matrix.py` (read all three in full, including `_solve_producer`)
- `src/substrate/adapters/models.py` (`ModelRequest`, `respond_to`, `MeteredResponder`); `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags. `ModelResponse`/`ModelUsage` unchanged.
### Invariants
- No `respond(prompt)` call remains in `assay/`; the two files call `asyncio.run(responder.respond_to(...)).text`, and the local `_Responder` Protocols declare the async `respond_to`.
- `_pick_file`/`_edit`/`solve_on_host`/`solve_in_container` stay sync; `swebench_matrix.py` and the two scripts are unchanged.
- The decorators, adapters, Protocols, and substrate-ui are untouched.

## artifact contract

### Files created or modified
- `assay/swebench_host.py`, `assay/swebench_agent.py`, and `tests/test_assay_swebench_host.py` (its `_Stub` double drives the migrated `_pick_file`, so it moves to the new seam too). `swebench_matrix.py` and the two scripts stay unchanged.
### Content assertions
- `grep -rn '\.respond(' src/substrate/assay/ | grep -v respond_to` returns nothing.
- `git diff --stat` shows only those three files; `swebench_matrix.py`, `scripts/assay_host_run.py`, and `scripts/assay_container_run.py` are unchanged (the scripts still call the sync solves and `.strip()` the result).
- `git diff ../substrate-ui` shows no change this card made (a pre-existing `BLACKBOARD.md` edit may be present from session start).
### Command exit codes
- `.venv/bin/python -m pytest -m "not realmodel"` returns 0 (the assay matrix tests drive the swebench topology with a deterministic responder, which has `respond_to`).
- `.venv/bin/python -m pytest -m "realmodel"` returns 0 (Ollama up).
- `.venv/bin/mypy --strict src/substrate/` returns 0; `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`. Grade on the FULL gate (non-realmodel AND realmodel), not a subset.
- The assay matrix tests pass: the swebench topology runs its solver producer with the async solve path against a deterministic responder.
- Rubber Duck Pass: the swebench host path is async on `respond_to`; the Producer body awaits the solver; the text produced is identical; no record changes.

## done criteria

The two swebench solver files call `asyncio.run(responder.respond_to(...)).text` in place of `responder.respond(prompt)`; the solves stay sync; no `respond(prompt)` call remains in `assay/`; `swebench_matrix.py` and the two scripts are unchanged; the full non-realmodel and realmodel suites, mypy, and lint-imports are clean; substrate-ui untouched.

## self-review checklist
- [ ] Two local `_Responder` Protocols declare async `respond_to`; the solves stay sync and call `asyncio.run(respond_to(...)).text`.
- [ ] No `respond(prompt)` in `assay/`; `swebench_matrix.py` and both scripts unchanged; propagation did not escape the two files.
- [ ] Full non-realmodel AND realmodel suites green; mypy + lint-imports clean; decorators/adapters/Protocols/substrate-ui untouched; no new tag.
```
