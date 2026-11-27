# Sprint 416 — fold-prep: privatise the hand-rolled doubles' scripting respond (stage 6 completion, fold chain)

```yaml
---
id: 416
status: closed
status_note: 2026-11-27. Fold-prep pure rename across 8 test files (test_assay_swebench_host needed nothing — its double has only respond_to). 16 hand-rolled doubles each defined a scripting respond(self, prompt)->str plus a respond_to calling self.respond(request.prompt); at the fold's respond_to->respond(request) that collides with respond(prompt). Each scripting method is now private and its respond_to repoints to it; every respond_to body (the _stub_response call, the inline word-count ModelUsage, every raise) untouched, so the returned ModelResponse is byte-identical. git diff 31 insertions / 31 deletions, exactly offsetting. Two grep-verified deviations from the card: (1) the card's parenthetical double-counts were stale — test_swebench_solver has 5 (card said 2), test_best_of_n_verified and test_research_sweep have 2 each (card implied 1); the content assertion (def respond(self,prompt gone) governs, all 16 renamed. (2) three spy doubles (test_best_of_n_verified:55, test_research_sweep:100, test_fanout_review:145) already bind a self._reply INSTANCE ATTRIBUTE (the stored reply string); a method named _reply is shadowed by the attribute (Python attribute-over-method resolution), so those three use _say and the other 13 stateless doubles use _reply — both preserve byte-identity. Graded by re-running: collision grep empty, git diff only the 8 test files (no production, no shared helper, no substrate-ui), full non-realmodel 1938 passed/0 failed (matches pre-change exactly — pure rename), mypy clean 164 files, lint 2 kept. Fold chain next: privatise/replace the 20 shared-helper doubles' sync respond + the frozen-oracle coupling, then the atomic fold (respond_to->respond, remove duplicates/MeteredResponder/_MeteredSeam/getattr probes, narrow Protocols) paired with substrate-ui.
phase: substrate-refactor-model-interface-completion (sequence stage 6)
pass_kind: functional
depends_on: [413, 414, 415]
plan: process/planning/2026-11-27-refactor-stage6-completion/ROADMAP-2026-11-27-stage6-completion.md
---
```

## scope

First card of the fold chain. The fold collapses the model-call seam to one `respond(request: ModelRequest) -> ModelResponse` (it renames today's `respond_to` to `respond`). Nine test files hold hand-rolled doubles that carry BOTH a scripting `def respond(self, prompt: str) -> str` AND a `respond_to` whose body calls `self.respond(request.prompt)`. At the rename `respond_to` → `respond(request)`, that collides with the existing `respond(prompt)` (card-412 inventory). Remove the collision now, ahead of the fold, without changing any behavior.

Do this, in each file, for each such double:
1. Rename its `def respond(self, prompt: str) -> str` to `def _reply(self, prompt: str) -> str` (a private scripting helper). Body unchanged.
2. In its `respond_to`, change `self.respond(request.prompt)` to `self._reply(request.prompt)`. Everything else in `respond_to` (the `_stub_response` call, the inline `ModelUsage`, a raise) stays exactly as is.
3. If the file drives that double's `.respond(` directly anywhere (a test calling it, not through the topology), that call moves to `_reply` too — grep each file and confirm the only caller of the double's old `respond` is its own `respond_to`. If a test asserts on `.respond(` directly, STOP and report (it is a method-subject call the earlier cards should have moved).

`test_assay_swebench_host.py`'s double has only `respond_to` (a fixed reply, no `respond`) — nothing to do there unless it also carries a `respond`; grep to confirm. Do NOT change `respond_to`'s returned `ModelResponse` (text or usage) — this is a pure rename, byte-identical output. Do NOT touch production code, the shared `tests/support/scripted_respond_to.py` helper, or the 20 files that bind it (a later card). No new signal tag. Run `.venv/bin/ruff format` on each edited file.

Files (confirm the double count per file by grep): test_coding_flow.py (2), test_best_of_n_verified.py, test_research_sweep.py, test_fanout_review.py, test_swebench_solver.py (2), test_swebench_repair.py, test_swebench_reproduction.py (2), test_swebench_localize_elements.py.

## prerequisites

- 413, 414, 415

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- the nine test files above; `src/substrate/adapters/models.py` (the fold target: the one `respond(request)` the rename produces; `ModelRequest`/`ModelResponse`/`ModelUsage`)
- the 2026-11-27 corrected-scope BLACKBOARD entry (ee2006da) and the card-412 inventory; `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags.
### Invariants
- No hand-rolled double in the nine files defines a public `respond(self, prompt`; each scripts through a private `_reply`.
- Each `respond_to` returns the SAME `ModelResponse` (text and usage) it returned before — pure rename.
- Production code, the shared helper, and the 20 helper-bound files are unchanged.

## artifact contract

### Files created or modified
- The nine `tests/test_*.py` files listed above (only those with such a double).
### Content assertions
- `grep -rnE 'def respond\(self, prompt' tests/test_coding_flow.py tests/test_best_of_n_verified.py tests/test_research_sweep.py tests/test_fanout_review.py tests/test_swebench_solver.py tests/test_swebench_repair.py tests/test_swebench_reproduction.py tests/test_swebench_localize_elements.py` returns nothing.
- `git diff --stat` shows only those test files (the ones that had the double).
### Command exit codes
- `.venv/bin/python -m pytest -m "not realmodel"` returns 0.
- `.venv/bin/mypy --strict src/substrate/` returns 0 (unchanged — no src touched); `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- The nine files' tests pass unchanged: `respond_to` produces the same `ModelResponse`, now via `_reply`.
- Rubber Duck Pass: a pure rename removed the `respond(prompt)` name so the fold's `respond_to`→`respond` cannot collide; no behavior and no record byte changed.

## done criteria

No hand-rolled double in the nine files carries a public `respond(self, prompt`; each `respond_to` scripts through `_reply` and returns the same `ModelResponse`; the full non-realmodel suite passes; mypy and lint-imports clean; production and the shared helper untouched.

## self-review checklist
- [ ] Every such double's `respond`→`_reply`; `respond_to` calls `_reply`; returned `ModelResponse` unchanged.
- [ ] No `def respond(self, prompt` left in the nine files; only those files changed; ruff-formatted.
- [ ] Full non-realmodel suite green; mypy + lint-imports clean; production, the shared helper, and the 20 helper-bound files untouched; no new tag.
```
