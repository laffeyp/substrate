# Sprint 410 (M1) — migrate the leaf respond(prompt) callers to respond_to (stage 6 completion, chain M)

```yaml
---
id: 410
status: pending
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
