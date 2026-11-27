# Sprint 410 (M1) — migrate the leaf respond(prompt) callers to respond_to (stage 6 completion, chain M)

```yaml
---
id: 410
status: closed-partial
status_note: 2026-11-27. Builder read the full SDD kit (named the files). 1 of 4 declared leaf sites migrated: reference/walkthrough.py:166 -> (await writer.respond_to(ModelRequest(prompt=...))).text, awaited directly because it sits in the coroutine _run_r3; ModelRequest imported from ..adapters (an allowed edge). Behavior-preserving: respond and respond_to both route through _request, ModelRequest(prompt=...) leaves system="" so OllamaResponder's constructor _system is used exactly as the bare respond did; .text discards usage as bare respond returned text. The migrated line is a realmodel CLI path (python -m substrate.reference.walkthrough) with no automated test; verified statically (mypy --strict clean 164 files, _run_r3 is a coroutine, import clean) plus the builder's full-gate run (non-realmodel 1943 passed, realmodel 44 passed, both green). Graded by re-running: git diff is only walkthrough.py, mypy clean, lint-imports 2 kept, golden master byte-identical, the three assay sites still hold respond(prompt). CLOSED PARTIAL. The other three sites (assay/swebench_host.py:38,45 _pick_file/_edit; assay/swebench_agent.py:102 solve_in_container) are NOT leaf swaps: they are SYNC functions typed against a file-local _Responder Protocol declaring respond(self, prompt: str) -> str, and respond_to is async. Migrating them forces _pick_file/_edit/solve_on_host/solve_in_container to async, redefines each file's local _Responder Protocol to the async respond_to, and propagates await to their callers (the assay harness, which runs sync in containers) — a sync-to-async reshape of the swebench host path, its own chain-M card. Builder correctly STOPPED rather than forcing asyncio.run or reshaping. Deferred to card 411.
phase: substrate-refactor-model-interface-completion (sequence stage 6)
pass_kind: functional
depends_on: []
plan: process/planning/2026-11-27-refactor-stage6-completion/ROADMAP-2026-11-27-stage6-completion.md
---
```

## scope

Chain M, migrate phase (see the 2026-11-27 agent-resolved BLACKBOARD entry correcting the shape: the merge is migrate-then-contract, because `respond(request)` and `respond(prompt)` share the name `respond` and cannot coexist). `respond_to(request) -> ModelResponse` is the merged method, already on every adapter. This card moves the LEAF callers of the old `respond(prompt) -> str` onto it; the decorators and the contract are later cards.

Migrate these `responder.respond(prompt)` call sites to `(await responder.respond_to(ModelRequest(prompt=prompt))).text` (or the sync-equivalent the site needs), preserving every surrounding `.strip()/.splitlines()`:
- `src/substrate/assay/swebench_host.py:38,45`
- `src/substrate/assay/swebench_agent.py:102`
- `src/substrate/reference/walkthrough.py:166`

Read each site: some are sync (`responder.respond(prompt)` with no await) in sync code; `respond_to` is async. Where the call site is sync, resolve on the grounds — the site may need to become async, or already runs in an async context. If a site cannot migrate without changing its sync/async shape beyond this card's scope, STOP and report it rather than forcing it.

Do NOT touch the decorators (`EnsembleResponder` in `ensemble.py`, `RateLimitedResponder` in `rate_limit.py`) or the adapters' internal `respond` — those are the next card. Do NOT remove `respond(prompt)`, rename `respond_to`, change the Protocols, or touch substrate-ui. No new signal tag.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- `process/planning/2026-11-27-refactor-stage6-completion/ROADMAP-2026-11-27-stage6-completion.md`; the 2026-11-27 agent-resolved BLACKBOARD entry
- `src/substrate/adapters/models.py` (`ModelRequest`, `respond_to` on each adapter) — the merged method
- the four files above; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags.
### Invariants
- The four leaf sites call `respond_to`; none calls `respond(prompt)`.
- `respond(prompt)->str`, `respond_to`, `MeteredResponder`, `_MeteredSeam`, the decorators, and the Protocols are otherwise unchanged.

## artifact contract

### Files created or modified
- `assay/swebench_host.py`, `assay/swebench_agent.py`, `reference/walkthrough.py`.
### Content assertions
- `grep -rn '\.respond(' src/substrate/assay/ src/substrate/reference/walkthrough.py | grep -v respond_to` returns nothing.
- `git diff ../substrate-ui` is empty.
### Command exit codes
- `.venv/bin/python -m pytest -m "not realmodel"` returns 0; `.venv/bin/python -m pytest -m "realmodel"` returns 0 (Ollama up).
- `.venv/bin/mypy --strict src/substrate/` returns 0; `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`. Grade on the FULL gate (non-realmodel AND realmodel), not the golden master alone.
- The swebench and walkthrough paths produce the same text through `respond_to` (`.text` discards usage as the old `respond` returned bare text).
- Rubber Duck Pass: four call expressions changed; the old method still exists for the decorators and the contract card.

## done criteria

The four leaf sites call `respond_to`; the full non-realmodel and realmodel suites, mypy and lint-imports are clean; substrate-ui untouched; nothing else changed.

## self-review checklist
- [ ] Four leaf sites on `respond_to`; decorators and adapters' internal `respond` untouched.
- [ ] Full non-realmodel AND realmodel suites green; mypy + lint-imports clean; substrate-ui untouched; no new tag.
```
