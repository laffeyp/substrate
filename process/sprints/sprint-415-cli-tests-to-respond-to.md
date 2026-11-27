# Sprint 415 — migrate the CliResponder tests onto respond_to (stage 6 completion, contract chain)

```yaml
---
id: 415
status: closed
status_note: 2026-11-27. Three CliResponder test files moved off respond(prompt)/arespond(prompt) onto the one async respond_to; three test files, no production code. CliResponder.respond_to (card 396) inlines the same cancellable CLI subprocess call and routes text through arespond (system over its flag, else joined_prompt), so cwd, system-on-stdin, and cancellation all hold on respond_to; the sync/async pairs collapsed into the one method. test_cli_responder_cwd_114: respond + arespond cwd assertions collapsed to one (await ...respond_to(...)).text; this is the -1 in the suite count. test_cli_prompt_on_stdin: BIG-prompt + system="S" over respond_to(ModelRequest(prompt=BIG, system="S")). test_cli_responder_cancel_102: create_task(r.respond_to(...)) then cancel — the subprocess-kill assertion holds because respond_to inlines the same cancellable call. Graded by re-running: only the three files changed, grep clean (no old-method call sites), the three files 7 passed, full non-realmodel 1938 passed/0 failed (was 1939; -1 from the cwd pair collapse), mypy clean 164 files, lint-imports 2 kept/0 broken, no production moved. Method-subject tests remaining: test_harness_stream_283, test_metering, test_respond_to_adapters_396.
phase: substrate-refactor-model-interface-completion (sequence stage 6)
pass_kind: functional
depends_on: [413, 414]
plan: process/planning/2026-11-27-refactor-stage6-completion/ROADMAP-2026-11-27-stage6-completion.md
---
```

## scope

Contract chain, next method-subject migrate (after 413, 414). Three test files drive `CliResponder` through `respond(prompt)`/`arespond(prompt)` — the methods the fold removes. Move their coverage onto the surviving `respond_to`. One concept (CliResponder tests → respond_to); three sibling test files, mechanical and same-shaped; no production code touched.

Verified in `models.py`: `CliResponder.respond_to` (card 396) inlines the SAME cancellable CLI subprocess call and routes text through `arespond` — with a system channel the system text rides its own flag (`arespond(prompt, system=system)`), without one it folds via `joined_prompt`. So the cwd, the system-on-stdin, and the cancellation behaviors all hold for `respond_to`; the sync/async `respond`/`arespond` pairs collapse into the one async method.

The three files:
- `tests/test_cli_responder_cwd_114.py` — `CliResponder(cwd=...).respond("hi")` and `.arespond("hi")` return the working dir. Both collapse to `(await CliResponder(cwd=...).respond_to(ModelRequest(prompt="hi"))).text`.
- `tests/test_cli_prompt_on_stdin.py` — a BIG prompt and `system="S"` route over stdin / the system flag; `respond(BIG, system="S")` and `arespond(BIG, system="S")` become `respond_to(ModelRequest(prompt=BIG, system="S"))`.
- `tests/test_cli_responder_cancel_102.py` — `task = create_task(r.arespond("hello"))` then cancel kills the subprocess; becomes `create_task(r.respond_to(ModelRequest(prompt="hello")))` (respond_to inlines the same cancellable call). Verify the cancellation assertion (the subprocess is killed) holds on respond_to.

Preserve every distinct assertion (the returned cwd, the stdin/system routing, the truncation/empty-output errors if present, the cancellation kill). If any behavior does not transfer to `respond_to` (e.g. a test of the sync-vs-async distinction itself, which collapses), DROP it with its reason (resolved-here), as 413 did. If a behavior genuinely does not transfer, STOP and report. No new signal tag. Run `.venv/bin/ruff format` on the edited files before finishing.

## prerequisites

- 413, 414

## context_files

- `../sdd-kit-3/AGENTS.md` and the whole kit, read IN FULL
- the three test files above; `src/substrate/adapters/models.py` (`CliResponder.respond_to` and `arespond`, `ModelRequest`, `ModelResponse`, `joined_prompt`)
- the card-413 and card-414 built BLACKBOARD entries (the pattern); `process/WORKING_AGREEMENT.md`

## signal contract

### Emits
No new tags.
### Invariants
- The three files reference `respond_to` only; no `respond`/`arespond`/`respond_metered` call sites remain.
- Every asserted behavior (cwd, stdin/system routing, output errors, cancellation kill) still has an assertion via `respond_to`.
- `models.py` and all production code are unchanged.

## artifact contract

### Files created or modified
- `tests/test_cli_responder_cwd_114.py`, `tests/test_cli_prompt_on_stdin.py`, `tests/test_cli_responder_cancel_102.py`.
### Content assertions
- `grep -rnE '\.respond\(|\.arespond\(|respond_metered' tests/test_cli_responder_cwd_114.py tests/test_cli_prompt_on_stdin.py tests/test_cli_responder_cancel_102.py` returns nothing.
- `git diff --stat` shows only those three files.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_cli_responder_cwd_114.py tests/test_cli_prompt_on_stdin.py tests/test_cli_responder_cancel_102.py -m "not realmodel"` returns 0.
- `.venv/bin/python -m pytest -m "not realmodel"` returns 0.
- `.venv/bin/mypy --strict src/substrate/` returns 0; `.venv/bin/lint-imports` reports contracts kept.

## observation contract

`pass_kind: functional`.
- The three files pass on `respond_to`: cwd returned, system-on-stdin routed, cancellation kills the subprocess.
- Rubber Duck Pass: coverage moved from `respond`/`arespond` to `respond_to`; the sync/async pairs collapsed; every behavior assertion survives.

## done criteria

The three CliResponder test files exercise `respond_to` with cwd, stdin/system, output-error, and cancellation assertions preserved; no old-method reference remains; the files and the full non-realmodel suite pass; mypy and lint-imports clean; no production code changed.

## self-review checklist
- [ ] Three files on `respond_to`; each behavior assertion kept; sync/async pairs collapsed.
- [ ] No old-method call site in the three files; only they changed; ruff-formatted.
- [ ] Files + full non-realmodel suite green; mypy + lint-imports clean; production untouched; no new tag.
```
