# Sprint 508 — move `run_notice` from `runs/hold.py` into `session/__init__.py` (stage 12, Card D second piece)

```yaml
---
id: 508
status: pending
phase: substrate-refactor-record (sequence stage 12 — module organization, Card D lifting residuals)
pass_kind: architecture
depends_on: [507]
plan: SEQUENCE :247; design r4:570 (lift the residual function-locals; the formatter that reads session Structs belongs in session); BLACKBOARD 2026-12-03 cycle-break order step 5 (Card D)
cross_repo: substrate only (no substrate-ui surface touched)
---
```

## Context the builder reads first

You are a fresh builder working for a supervisor. Read, in this order, before any edit:

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. The project's working agreement: `process/WORKING_AGREEMENT.md`.

That is the whole context you are given. Do not read other planning documents; this card names every file and line the move touches.

## Scope

After sprint 507, one function-local session→runs edge remains inside `session/__init__.py`: line 669 does `from ..runs import hold as _hold` purely to call `_hold.run_notice(run_ended)` at line 673. `run_notice` reads a session Struct (`TopologyRunEnded`, defined in `session/__init__.py:383`), uses session vocabulary (`RunOutcome` from `session/vocabulary.py:170`), and formats a string the session's own model reads inside the session's turn. It is session-notice code that happens to live in `runs/hold.py` beside the run table. The cure (r4:570; BLACKBOARD 2026-12-03): move `run_notice` + its private helper `_next_moves` + the constant `_NOTICE_CAP_CHARS` into `session/__init__.py` beside the already-adjacent `background_notice` formatter, then lift the function-local import at `:669` by deleting it (the call site becomes a module-local `run_notice(run_ended)`).

**Code moves (hand edits — not a `git mv`; the symbols move within a file):**

From `src/substrate/topologies/runs/hold.py` (the three contiguous symbols starting at line 270, verified at HEAD `ee96e0df`):
- `_NOTICE_CAP_CHARS = 4000` (line 272).
- `def run_notice(e: TopologyRunEnded) -> str:` and its body (line 275 through the line that ends with `return f"[run ... {_next_moves(e)}]"`).
- `def _next_moves(e: TopologyRunEnded) -> str:` and its body (line 286 through its final `return ""`).

Move these three to `src/substrate/topologies/session/__init__.py` IMMEDIATELY AFTER the `background_notice` function. `background_notice` ends at the line `return f"[background task ... {last}]"` around line 218; place `_NOTICE_CAP_CHARS`, `run_notice`, and `_next_moves` right after that function's closing line, before the next `class` (today `class Park`). Preserve the original docstrings, blank-line separation, and bodies BYTE FOR BYTE except where an import name is already present at the destination.

**Fix imports at the destination (`session/__init__.py`):**
- `TOOL_NAME_BUILD` and `TOOL_NAME_REVIEW` — `session/__init__.py` already imports from `..tool_loop.tools` at line 47 (`from ..tool_loop.tools import Tool, ollama_tools, parse_tool_call, suite_describe`). Add `TOOL_NAME_BUILD` and `TOOL_NAME_REVIEW` to that import tuple. Do NOT create a second line from the same module.
- `RunOutcome` — `session/__init__.py` already reaches `session/vocabulary.py` on other lines; grep the file for `from .vocabulary import` and add `RunOutcome` to the appropriate existing import, in alphabetical order with the other names. Do NOT add a new import line if one already exists.
- `TopologyRunEnded` — defined in this same module (`session/__init__.py:383`); no import needed.

If `TOOL_NAME_BUILD`, `TOOL_NAME_REVIEW`, or `RunOutcome` is already present in an import in `session/__init__.py` (unlikely but possible), leave it; a double-import is wrong.

**Lift the function-local import** at `session/__init__.py:669`: DELETE the line `from ..runs import hold as _hold` (and the comment on the preceding line only if that comment is exclusively about this import — the preceding comment is `# v0.14 (§ Z.1, K330): this session's runs that ended since the last step, each once.`, which is about the loop below and SHOULD STAY). Change `notices.append(_hold.run_notice(run_ended))` at `:673` to `notices.append(run_notice(run_ended))`. The call now resolves to the module-local function.

**Clean up `runs/hold.py`:**
- Delete the three moved symbols (`_NOTICE_CAP_CHARS`, `run_notice`, `_next_moves`) from `runs/hold.py`.
- Remove `"run_notice"` from `runs/hold.py`'s `__all__` list (line 390 at HEAD).
- Do NOT remove any other `__all__` entries. Keep `RunTable`, `make_run_tool`, etc., untouched.
- `hold.py`'s own imports: after the move, grep inside `runs/hold.py` to find any `TOOL_NAME_BUILD`, `TOOL_NAME_REVIEW`, `RunOutcome` reference that remains in the file. If none of those names is used elsewhere in `hold.py`, remove them from `hold.py`'s existing `from ..session.vocabulary import (…)` and `from ..tool_loop.tools import …` lines. If they are still used in another function, leave them alone.

**Repoint test importers:**

- `tests/test_tools_on_the_pattern_339.py:13`: `from substrate.topologies.runs.hold import RunTable, make_run_tool, run_notice` → split into `from substrate.topologies.runs.hold import RunTable, make_run_tool` (keep the other two) and a new line `from substrate.topologies.session import run_notice`. Place the new line with the other `substrate.topologies.session` imports in the file, in whatever alphabetical or source order the file already uses.
- `tests/test_callers_hold_330.py:21`: same shape — split into `from substrate.topologies.runs.hold import RunTable, make_run_tool` and `from substrate.topologies.session import run_notice`.

The test bodies at `test_tools_on_the_pattern_339.py:45,48,52` and `test_callers_hold_330.py:79` call `run_notice(…)` directly — those lines do NOT change; the import is the only edit.

If `make_run_tool` is NOT present in either file's current import tuple from `runs.hold` (grep to confirm — the inventory says it is), leave the kept line matching whatever the file imports today minus `run_notice`.

## The invariant (read before the first edit)

After your changes:
- `grep -rnE 'from \.\.runs import hold|from substrate\.topologies\.runs\.hold import.*run_notice|from substrate\.topologies\.runs import hold' src/ tests/` returns nothing.
- `grep -n 'run_notice' src/substrate/topologies/runs/hold.py` returns nothing.
- `grep -nE 'def run_notice|def _next_moves|_NOTICE_CAP_CHARS' src/substrate/topologies/session/__init__.py` finds exactly one of each.
- `grep -n '_hold' src/substrate/topologies/session/__init__.py` returns nothing.
- `lint-imports` passes in substrate (2 kept, 0 broken); substrate-ui's import-boundary test passes.
- Every record on disk byte-identical.

If any grep returns the wrong count or `lint-imports` flags a new broken contract, STOP and report.

## Prerequisites

- 507 closed (BLACKBOARD 2026-12-04, commits `be17f995` + `dab9eca`): `token_count` is in `substrate.language`; one session→runs function-local edge remained at `session/__init__.py:669`.

## Context files

Read each IN FULL (no `offset`/`limit` — kit rule):

- `../sdd-kit-3/AGENTS.md`.
- This card.
- `process/WORKING_AGREEMENT.md`.
- `src/substrate/topologies/runs/hold.py` — the three symbols at lines 270–?, their imports, the `__all__` list. Know what is moving and what stays.
- `src/substrate/topologies/session/__init__.py` — the `background_notice` function around line 209 (your insertion point is right after it), the `TopologyRunEnded` Struct at `:383`, the current `from ..tool_loop.tools import …` line near `:47`, every `from .vocabulary import …` line, and the function-local site at `:669`–`:673`.
- `src/substrate/topologies/session/vocabulary.py` — confirm `RunOutcome` is defined there (line 170).
- `src/substrate/topologies/tool_loop/tools.py` — confirm `TOOL_NAME_BUILD` and `TOOL_NAME_REVIEW` are defined there.
- Both test files that import `run_notice` (listed in Scope).

## Signal contract

### Emits

No new tag. Every committed record byte-identical.

### Invariants

- `run_notice`, `_next_moves`, `_NOTICE_CAP_CHARS` live in `session/__init__.py`. They are gone from `runs/hold.py`.
- `session/__init__.py` no longer contains `from ..runs import hold as _hold` anywhere.
- `runs/hold.py`'s `__all__` is unchanged apart from `"run_notice"` being removed; the module still exports `RunTable`, `make_run_tool`, and every other name it exported before.
- `lint-imports` passes in substrate (2 kept, 0 broken); substrate-ui's import-boundary test passes.
- Every record on disk byte-identical.

## Artifact contract

### Files modified

- `src/substrate/topologies/runs/hold.py` — three symbols deleted; `__all__` loses `"run_notice"`; any now-unused `TOOL_NAME_BUILD`/`TOOL_NAME_REVIEW`/`RunOutcome` import names trimmed if they have no other user in the file.
- `src/substrate/topologies/session/__init__.py` — three symbols added after `background_notice`; its `from ..tool_loop.tools import …` line gains `TOOL_NAME_BUILD`, `TOOL_NAME_REVIEW`; its `from .vocabulary import …` line gains `RunOutcome` (if not already there); the function-local `from ..runs import hold as _hold` at `:669` deleted; `_hold.run_notice(...)` at `:673` becomes `run_notice(...)`.
- `tests/test_tools_on_the_pattern_339.py` — one import line split.
- `tests/test_callers_hold_330.py` — one import line split.

### Content assertions

- `grep -c 'def run_notice' src/substrate/topologies/session/__init__.py` returns `1`.
- `grep -c 'def run_notice' src/substrate/topologies/runs/hold.py` returns `0`.
- `grep -n '_NOTICE_CAP_CHARS' src/substrate/topologies/runs/hold.py` returns nothing.
- `grep -n 'from \.\.runs import hold' src/substrate/topologies/session/__init__.py` returns nothing.
- `grep -n '"run_notice"' src/substrate/topologies/runs/hold.py` returns nothing.
- Both test files, after the edit, import `run_notice` from `substrate.topologies.session` (not from `substrate.topologies.runs.hold`).

### Command exit codes

Run on this machine from the substrate worktree root unless noted. Each must exit 0 before close.

- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` — golden master byte-identical, no record regenerated.
- `.venv/bin/python -m pytest tests/test_tools_on_the_pattern_339.py tests/test_callers_hold_330.py -q` — the two tests that import `run_notice`, 0 failures.
- `.venv/bin/python -m pytest -m "not realmodel" -q` — the full non-realmodel suite, 0 failures.
- `.venv/bin/substrate conformance --no-perf` — 15 passed, 0 failed, 1 deferred, 1 skipped.
- `.venv/bin/python -m mypy` — 0 errors.
- `.venv/bin/lint-imports` — 2 kept, 0 broken.
- `.venv/bin/ruff check .` and `.venv/bin/ruff format --check .` — clean.
- From `../substrate-ui`: `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` — 0 failures.

## Observation contract

The golden master is byte-identical. A session whose caller's model receives a run-ended notice still sees exactly the same string (`run_notice` returns the same bytes for the same event). A test that asserts the exact notice text (`test_callers_hold_330.py:79` and `test_tools_on_the_pattern_339.py:45,48,52`) still passes with no assertion change.

## Done criteria

`run_notice`, `_next_moves`, and `_NOTICE_CAP_CHARS` live in `session/__init__.py` beside `background_notice`. `runs/hold.py` no longer defines or exports `run_notice`. `session/__init__.py` no longer carries the `_hold` alias; its two test consumers import `run_notice` from `substrate.topologies.session`. The golden master, conformance, both suites, mypy, ruff and both import contracts are green. The session↔runs residue at `session/__init__.py:669` is gone; the TYPE_CHECKING-only import at `:85` remains and is correct (TYPE_CHECKING imports do not create runtime cycle edges).

## Notes to the builder

- This is a Move Function refactor, not a redesign. Do not change `run_notice`'s body, `_next_moves`'s body, `_NOTICE_CAP_CHARS`'s value, or any docstring. Do not rename the private helper. Do not reflow unrelated lines.
- `background_notice` is the natural placement neighbor — the loop at `:669`–`:673` calls `background_notice` on one branch and `run_notice` on another; putting them in the same section keeps that pair legible.
- The TYPE_CHECKING `from ..runs.hold import RunTable` at `session/__init__.py:85` stays. TYPE_CHECKING imports are not runtime cycle edges and `lint-imports` does not flag them.
- If `lint-imports` flags a new broken contract after your changes, STOP and report the exact contract and line — do not weaken the contract.
- If the full suite fails anywhere, read the first failure in full, diagnose the exact cause (no "flaky" — a failing test has a reason), and report it. Do not re-run to green.
- Do NOT touch `../substrate-ui/` in this card (no substrate-ui file imports `run_notice` — a grep over `../substrate-ui/` for `run_notice` confirms this).
- Commit exactly once, in the substrate worktree, with message form `session: lift run_notice out of runs/hold.py (sprint 508, Card D second piece)`. No `Co-Authored-By` trailers; no `🤖 Generated with [Claude Code]` footer (project rule). Do NOT push.

## Self-review checklist

Before declaring the card closed, re-run the checks yourself and confirm:

- [ ] `run_notice`, `_next_moves`, `_NOTICE_CAP_CHARS` in `session/__init__.py`; gone from `runs/hold.py`.
- [ ] `runs/hold.py`'s `__all__` no longer lists `"run_notice"`; other names unchanged.
- [ ] `session/__init__.py` no longer contains `_hold` or `from ..runs import hold`.
- [ ] Both test files import `run_notice` from `substrate.topologies.session`.
- [ ] Golden master byte-identical, no record regenerated.
- [ ] Full non-realmodel substrate suite 0 failures; two-file targeted suite 0 failures; conformance 0 failed; mypy 0 errors; lint-imports 2 kept, 0 broken; ruff clean; substrate-ui suite 0 failures.
- [ ] One commit (substrate only), no attribution footer, not pushed.

## Supervisor report shape

After the final gate exits 0, write one paragraph for the supervisor naming:
- The substrate commit SHA (no substrate-ui commit — no substrate-ui file changed).
- The grep output confirming the function-local import is gone and the three symbols are in exactly one place (`def run_notice` count 1 in session/__init__.py, 0 in runs/hold.py).
- The pass/fail tally from every command in Command exit codes.
- Any file you touched that is not listed above, with its reason.
