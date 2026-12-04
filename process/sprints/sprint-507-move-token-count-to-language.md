# Sprint 507 — move `token_count` into `substrate.language` (stage 12, Card D first piece)

```yaml
---
id: 507
status: pending
phase: substrate-refactor-record (sequence stage 12 — module organization, Card D lifting residuals)
pass_kind: architecture
depends_on: [506]
plan: SEQUENCE :247; design r4:570 (lift the residual function-locals; count_tokens moves to a leaf util below both); BLACKBOARD 2026-12-03 cycle-break order step 5 (Card D)
cross_repo: substrate + substrate-ui (one shell script line)
---
```

## Context the builder reads first

You are a fresh builder working for a supervisor. Read, in this order, before any edit:

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. The project's working agreement: `process/WORKING_AGREEMENT.md`.

That is the whole context you are given. Do not read other planning documents; this card names every file and line the move touches.

## Scope

After sprints 503–506, the session↔runs↔tool_loop cross-package cycles are broken at module level. Three function-local imports remain inside `topologies/`; this card removes one of them. `tool_loop/substrate_tools.py:356` imports `from ..session.token_count import count_tokens` function-local. The docstring on that call says: "this module loads before the session package; the indirection also lets tests substitute a count." The function-local pattern is the workaround for a layering problem that now can be fixed structurally: `token_count` depends only on `tokenizers` (third-party) and stdlib. It is a leaf utility that happens to live inside `session/`.

The cure (r4:570; BLACKBOARD 2026-12-03): move `token_count` to a leaf below both `session/` and `tool_loop/`. `substrate.language` is the existing bottom-layer package (`pyproject.toml` layers contract: `substrate.types | substrate.language`). Its own modules import only intra-`language` and stdlib — so adding `language/token_count.py` keeps `language` at the leaf.

**Moves (`git mv`):**
- `src/substrate/topologies/session/token_count.py` → `src/substrate/language/token_count.py`.
- `src/substrate/topologies/session/tokenizers/` → `src/substrate/language/tokenizers/` (the whole directory — both `claude-tokenizer.json` and `LICENSE`).

The module defines `_TOKENIZER_FILE: Final[Path] = Path(__file__).parent / "tokenizers" / "claude-tokenizer.json"`, so the tokenizer path resolves relative to `__file__` and works at the new location once the `tokenizers/` directory moves with it. No path-string edit inside the module.

**Convert the moved file's own imports (if any):**

Open `token_count.py` at the new location and read its imports IN FULL. They are stdlib + `tokenizers` only — no substrate-relative import exists today, so no depth change is needed. If an import changed in a later edit (confirm by reading the file), recompute the correct depth from the new location.

**Repoint importers** (the full set, from `grep` on this tree):

- `src/substrate/topologies/tool_loop/substrate_tools.py:356` — function-local inside `_estimate_tokens`. `from ..session.token_count import count_tokens` → `from ...language.token_count import count_tokens`. (From `tool_loop/substrate_tools.py`, `...` goes up to `substrate/`, then `.language.token_count`.) Keep the import function-local — the docstring's second reason (tests can substitute the count) stands, and lifting it to module level is out of scope for this card.
- `tests/test_prompt_window_261.py:20` — `from substrate.topologies.session.token_count import count_tokens` → `from substrate.language.token_count import count_tokens`.
- `tests/test_count_claude_tokens_352.py:22` — `from substrate.topologies.session.token_count import CLAUDE_FACTOR, count_tokens` → `from substrate.language.token_count import CLAUDE_FACTOR, count_tokens`.
- `tests/support/substrate_tools_pre_seam_436.py:279` — `from substrate.topologies.session.token_count import count_tokens` → `from substrate.language.token_count import count_tokens`. Keep the surrounding monkeypatch target string in the test files consistent with the new import path if any test patches `substrate.topologies.session.token_count.count_tokens` as a string (grep the five test files above for that string and repoint it; `substrate_tools.py`'s function-local path was the only known string-patched site, so a monkeypatch target `substrate.topologies.tool_loop.substrate_tools._estimate_tokens` stays unchanged — only a monkeypatch target that names `substrate.topologies.session.token_count` directly needs repointing).
- `tests/test_model_classes_278.py:27` — `from substrate.topologies.session.token_count import count_tokens` → `from substrate.language.token_count import count_tokens`.
- `../substrate-ui/scripts/fetch-python-runtime.sh:210` — the shell script runs a Python one-liner. `from substrate.topologies.session.token_count import count_tokens` → `from substrate.language.token_count import count_tokens`. The `count_tokens('hello world') == 2` sanity assert stays.

Run `grep -rnE 'session\.token_count|session/token_count|session/tokenizers' src/ tests/ scripts/ ../substrate-ui/` once the edits are done; it must return nothing. Also `grep -rnE 'session\.tokenizers|session/tokenizers' ../substrate-ui/` must be empty (no substrate-ui file references the data dir directly).

**DO NOT TOUCH:**
- Any other `tool_loop/substrate_tools.py` import (the `SessionStatus` function-local at `:839` stays — Card D-tail work).
- `session/__init__.py:669` (`from ..runs import hold`) — the next card in this chain handles it.
- `session/__init__.py:85` TYPE_CHECKING `from ..runs.hold import RunTable` — TYPE_CHECKING imports are not runtime cycle edges; leave them.
- `../substrate-ui/build/python/lib/python3.14/site-packages/substrate/*` — the installed-package snapshot, regenerated by `npm run fetch-python` — never hand-edit. (That snapshot will carry a stale `topologies/session/token_count.py` until the next `fetch-python-runtime.sh` run; it is NOT part of the source tree and does not affect `lint-imports` or mypy on the tree.)
- The `tokenizers/LICENSE` text — moves intact with the directory; do not edit it.

## The invariant (read before the first edit)

After your changes:
- `grep -rnE 'session\.token_count|from \.\.session\.token_count|substrate\.topologies\.session\.token_count' src/ tests/ scripts/ ../substrate-ui/scripts/` returns nothing.
- `substrate/language/token_count.py` exists; `substrate/topologies/session/token_count.py` is gone; `substrate/language/tokenizers/claude-tokenizer.json` exists; `substrate/topologies/session/tokenizers/` is gone.
- `from substrate.language.token_count import count_tokens; assert count_tokens('hello world') == 2` succeeds in the project's `.venv`. (The shell script in substrate-ui runs exactly this assertion.)

If any of these fail, STOP and report.

## Prerequisites

- 506 closed (BLACKBOARD 2026-12-04, commits `893ddf22` + `b7a9a0e`): `runs/run.py` lives inside `session/`; the session↔runs module-level cycle edges are gone.

## Context files

Read each IN FULL (no `offset`/`limit` — kit rule):

- `../sdd-kit-3/AGENTS.md`.
- This card.
- `process/WORKING_AGREEMENT.md`.
- `src/substrate/topologies/session/token_count.py` — the file being moved; 50 lines, nothing surprising.
- `src/substrate/topologies/session/tokenizers/LICENSE` — moves intact; read so the move is deliberate.
- `src/substrate/language/__init__.py` — confirm the leaf layer's public surface; your move should NOT add `token_count` to `__all__` here unless a later card's design requires it (this card is pure relocation — do not add new public re-exports).
- `src/substrate/topologies/tool_loop/substrate_tools.py` — ONLY the `_estimate_tokens` function around line 356, so you understand the function-local site; do not alter unrelated lines.
- Each of the five test files listed in Scope.
- `../substrate-ui/scripts/fetch-python-runtime.sh` around line 210 — the one Python one-liner.
- `pyproject.toml`'s `[tool.importlinter]` layers block — confirm `substrate.language` sits at the bottom with `substrate.types`, so moving a module in there does not cross a layer line.

## Signal contract

### Emits

No new tag. Every committed record byte-identical.

### Invariants

- `src/substrate/language/token_count.py` exists with its original body unchanged; `src/substrate/language/tokenizers/claude-tokenizer.json` and `tokenizers/LICENSE` exist; the old locations under `session/` are gone.
- The sole substrate-ui reference (one shell-script line) points at the new path.
- `lint-imports` passes in substrate (2 kept, 0 broken); substrate-ui's import-boundary test passes.
- Every record on disk byte-identical.
- `count_tokens('hello world') == 2` still holds (the tokenizer loaded from the new location gives the same counts; the file is literally the same bytes).

## Artifact contract

### Files modified

- `git mv src/substrate/topologies/session/token_count.py src/substrate/language/token_count.py`.
- `git mv src/substrate/topologies/session/tokenizers src/substrate/language/tokenizers`.
- `src/substrate/topologies/tool_loop/substrate_tools.py` — one line (the function-local import).
- Four test files + one support module (`test_prompt_window_261.py`, `test_count_claude_tokens_352.py`, `tests/support/substrate_tools_pre_seam_436.py`, `test_model_classes_278.py`).
- `../substrate-ui/scripts/fetch-python-runtime.sh` — one line.

### Content assertions

- `test -f src/substrate/language/token_count.py && test ! -e src/substrate/topologies/session/token_count.py`.
- `test -f src/substrate/language/tokenizers/claude-tokenizer.json && test -f src/substrate/language/tokenizers/LICENSE && test ! -e src/substrate/topologies/session/tokenizers`.
- `grep -rnE 'substrate\.topologies\.session\.token_count|from \.\.session\.token_count' src/ tests/ scripts/` returns nothing.
- `grep -n 'substrate.topologies.session.token_count' ../substrate-ui/scripts/fetch-python-runtime.sh` returns nothing.
- `grep -nE 'substrate\.language\.token_count' ../substrate-ui/scripts/fetch-python-runtime.sh` finds the repointed line.

### Command exit codes

Run on this machine from the substrate worktree root unless noted. Each must exit 0 before close.

- `.venv/bin/python -c "from substrate.language.token_count import count_tokens, CLAUDE_FACTOR; n = count_tokens('hello world'); assert n == 2, n; assert CLAUDE_FACTOR == 1.50, CLAUDE_FACTOR; print('ok', n, CLAUDE_FACTOR)"` — a one-liner sanity-check that the module loads and counts match at the new path.
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` — golden master byte-identical, no record regenerated.
- `.venv/bin/python -m pytest tests/test_prompt_window_261.py tests/test_count_claude_tokens_352.py tests/test_model_classes_278.py -q` — the token-count-touching tests, 0 failures.
- `.venv/bin/python -m pytest -m "not realmodel" -q` — the full non-realmodel suite, 0 failures.
- `.venv/bin/substrate conformance --no-perf` — 15 passed, 0 failed, 1 deferred, 1 skipped.
- `.venv/bin/python -m mypy` — 0 errors.
- `.venv/bin/lint-imports` — 2 kept, 0 broken.
- `.venv/bin/ruff check .` and `.venv/bin/ruff format --check .` — clean.
- From `../substrate-ui`: `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` — 0 failures.

## Observation contract

The golden master is byte-identical (pure relocation; no record changes). `count_tokens` continues to resolve the tokenizer file from the package directory and produce the same counts. A substrate-ui session that compacts a prompt still reads token counts through the same function; a test that counts "hello world" still gets 2.

## Done criteria

`token_count.py` and its `tokenizers/` data directory live under `src/substrate/language/`. No `src/substrate/topologies/*/` file imports `session.token_count`; the sole remaining `token_count` import inside `topologies/` is the one `substrate_tools.py` function-local that now points at `substrate.language.token_count`. Every importer — the four test files, one test-support module, and one substrate-ui shell line — reaches `token_count` at its new path. The golden master, conformance, both suites, mypy, ruff and both import contracts are green.

## Notes to the builder

- This is a Move Function refactor, not a redesign. Do not change `count_tokens`'s body, `_tokenizer`'s `lru_cache`, `TOKENIZER_NAME`, `CLAUDE_FACTOR`, or `__all__`. Do not rename anything. Do not reflow unrelated lines.
- Keep `substrate_tools.py`'s `_estimate_tokens` import function-local — the docstring explains why it's function-local (lets tests substitute the count); this card does not change that pattern.
- Do NOT add `token_count` / `count_tokens` / `CLAUDE_FACTOR` to `src/substrate/language/__init__.py`'s `__all__` in this card. A later card's design can promote it if needed; today the module is imported by its dotted path.
- Do NOT touch `../substrate-ui/build/python/lib/python3.14/site-packages/substrate/*` — the installed snapshot, regenerated by `fetch-python-runtime.sh`.
- If `lint-imports` flags a new broken contract after your changes, STOP and report the exact contract and line — do not weaken the contract.
- If the full suite fails anywhere, read the first failure in full, diagnose the exact cause (no "flaky" — a failing test has a reason), and report it. Do not re-run to green.
- Commit exactly once per repo: substrate first with message form `language: move token_count out of session/ (sprint 507, Card D first piece)`; substrate-ui second with `substrate: token_count moved into substrate.language (substrate-ui follow-on for sprint 507)`. No `Co-Authored-By` trailers; no `🤖 Generated with [Claude Code]` footer (project rule). Do NOT push.

## Self-review checklist

Before declaring the card closed, re-run the checks yourself and confirm:

- [ ] `substrate/language/token_count.py` + `substrate/language/tokenizers/{claude-tokenizer.json,LICENSE}` present; old locations gone.
- [ ] `grep -rnE 'session\.token_count|session/token_count|session/tokenizers' src/ tests/ scripts/ ../substrate-ui/` returns nothing.
- [ ] `from substrate.language.token_count import count_tokens, CLAUDE_FACTOR` succeeds; `count_tokens('hello world') == 2`.
- [ ] Golden master byte-identical, no record regenerated.
- [ ] Full non-realmodel substrate suite 0 failures; token-count-touching suite 0 failures; conformance 0 failed; mypy 0 errors; lint-imports 2 kept, 0 broken; ruff clean; substrate-ui suite 0 failures.
- [ ] Two commits (substrate + substrate-ui), no attribution footers, not pushed.

## Supervisor report shape

After the final gate exits 0, write one paragraph for the supervisor naming:
- The commit SHA in each repository.
- The grep output confirming `session.token_count` is gone from the tree (should be empty).
- The pass/fail tally from every command in Command exit codes.
- Any file you touched that is not listed above, with its reason.
