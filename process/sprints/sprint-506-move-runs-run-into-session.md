# Sprint 506 — move `runs/run.py` into `session/` (stage 12, cycle break step 4)

```yaml
---
id: 506
status: pending
phase: substrate-refactor-record (sequence stage 12 — module organization, cycle break)
pass_kind: architecture
depends_on: [505]
plan: SEQUENCE :247 (remove the session/tool_loop/session_registry/runs cycles); design r4:570 cause 3, r4:542 (application support moves into the layer that uses it); BLACKBOARD 2026-12-03 cycle-break order step 4
cross_repo: substrate + substrate-ui (one boundary line)
---
```

## Context the builder reads first

You are a fresh builder working for a supervisor. Read, in this order, before any edit:

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. The project's working agreement: `process/WORKING_AGREEMENT.md`.

That is the whole context you are given. Do not read other planning documents; this card names every file and line the move touches.

## Scope

After sprint 505, `delegate.py` lives inside `session/` and the module-level session↔tool_loop up-edge is gone. This sprint closes the session↔runs cycle (design r4 cause 3) at the module level.

The current state (grep this tree to confirm):
- `runs/run.py` defines `RunSpec`, `first_message`, `compose_run`, `write_report`, and imports from `..session` at module level (`ReportWritten`, `Returned`, `UserMessage`, and several names from `.session.vocabulary`).
- `session/__init__.py` reaches UP into `runs.run` function-locally at two sites (`:1258` for `first_message`, `:2001` for `compose_run`), and `session/config.py:32` has a TYPE_CHECKING `from ..runs.run import RunSpec` for its `run: RunSpec | None` field.

Those three session→runs edges are the cycle this card removes.

The cure (r4:542 — application support moves into the layer that uses it): `run.py`'s contents ARE session-run infrastructure (they use session Structs, session vocabulary, and are invoked only by `session_topology`). Move the whole module into `session/`.

**Move (`git mv`):** `src/substrate/topologies/runs/run.py` → `src/substrate/topologies/session/run.py`.

**Convert the moved file's own imports:**
- `from ..session import ReportWritten, Returned, UserMessage` → `from . import ReportWritten, Returned, UserMessage`.
- `from ..session.vocabulary import (...)` → `from .vocabulary import (...)`.
- Every other `from ..session*` / `from .session*` in the file becomes intra-package.
- Non-session imports (`...api`, `...kernel.*`, `..runs.*` sibling if any, stdlib, third-party) keep their relative depth (gaining one `.` where they cross up to `topologies/`, or staying put if they go through `api`). Read the file IN FULL and recompute each import's correct relative path from the new location `src/substrate/topologies/session/run.py`.

**Repoint importers** (the full set, from `grep` on this tree):

- `src/substrate/topologies/session/config.py:32` — TYPE_CHECKING. `from ..runs.run import RunSpec` → `from .run import RunSpec`.
- `src/substrate/topologies/session/__init__.py:1258` — function-local. `from ..runs.run import first_message as _run_first_message` → `from .run import first_message as _run_first_message`. Keep it function-local; do NOT lift to module level (load order — `session/__init__.py` must define `ReportWritten`, `Returned`, `UserMessage` BEFORE `session/run.py` loads, and a module-level import at the top of `__init__.py` reverses that order).
- `src/substrate/topologies/session/__init__.py:2001` — function-local. `from ..runs.run import compose_run` → `from .run import compose_run`. Keep it function-local for the same reason.
- `src/substrate/topologies/runs/build.py:36` — `from .run import RunSpec` → `from ..session.run import RunSpec`.
- `src/substrate/topologies/runs/review.py:31` — `from .run import RunSpec` → `from ..session.run import RunSpec`.
- `tests/substrate_ui_boundary_names.py:76` — the `(path, name)` pair `("substrate.topologies.runs.run", "RunSpec")` → `("substrate.topologies.session.run", "RunSpec")`.
- `tests/test_hold_table_registry_447.py:21` — `from substrate.topologies.runs.run import RunSpec` → `from substrate.topologies.session.run import RunSpec`.
- `tests/test_callers_hold_330.py:22` — same shape.
- `tests/test_run_session_329.py:17` — `from substrate.topologies.runs.run import RunSpec, write_report` → `from substrate.topologies.session.run import RunSpec, write_report`.
- `tests/test_trigger_names_264.py:59` — same shape.
- `../substrate-ui/substrate_boundary.py:61` — `from substrate.topologies.runs.run import RunSpec` → `from substrate.topologies.session.run import RunSpec`. The `__all__` entry at `:181` stays as `"RunSpec"`.

**File-path readers (not import readers).** Run `grep -rn 'runs/run\.py\|runs\\.run' src/ tests/ scripts/` and `grep -rn 'runs/run\.py' ../substrate-ui/` to find any site that reads `runs/run.py` by file path or references the string `runs.run` in a message/docstring that would mislead a reader. Repoint only the ones that mechanically depend on the path; leave prose that describes historical location alone if clearly historical (prefix a comment if a line is ambiguous).

**DO NOT TOUCH:**
- `runs/hold.py` — its module-level `from ..session import …` imports stay (they are runs → session, the DOWN edge the design keeps).
- `runs/build.py` and `runs/review.py` — only the one `RunSpec` import line in each changes; their `from ..session import session_topology` and other session imports stay.
- The session→runs function-local import at `session/__init__.py:669` `from ..runs import hold as _hold` — Card D removes this with the other residual function-locals.
- The TYPE_CHECKING `from ..runs.hold import RunTable` at `session/__init__.py:85` — Card D handles.
- `../substrate-ui/scripts/gen_kinds.py:50` imports `RunSpec` from `substrate_boundary`, not directly — nothing to change there.
- `../substrate-ui/build/python/lib/python3.14/site-packages/substrate/` — the installed-package snapshot, regenerated by `npm run fetch-python` — never hand-edit.
- The `web/vm/signals/` JSON — vocabulary data on records.

## The invariant (read before the first edit)

After your changes, `grep -rnE '^from \.\.runs\.run|^from substrate\.topologies\.runs\.run' src/substrate/topologies/session/` returns nothing: `session/*` no longer reaches `runs.run` at module level (TYPE_CHECKING import at `config.py:32` is covered by this because it reads with `^from`). The two function-local imports inside `session/__init__.py` at `:1258` and `:2001` point at `.run` (intra-package), not `..runs.run`.

Independently: `grep -rnE 'substrate\.topologies\.runs\.run|from \.\.runs\.run|from \.\.?runs import.*run' src/ tests/ scripts/ ../substrate-ui/substrate_boundary.py` returns nothing; every `runs.run` path has become `session.run`.

If either grep returns anything, STOP and report.

## Load-order check

The move puts `run.py` inside the `session` package; `session/__init__.py` loads BEFORE any `from substrate.topologies.session.run import …` by a third party. Inside `session/run.py`, `from . import ReportWritten, Returned, UserMessage` attaches to `session/__init__.py`'s module object — those names must already be defined there when `run.py` loads. The current function-local imports inside `session_topology` already avoid loading `run.py` at package-init time; keep them function-local for exactly this reason. If a load-order error shows up at import of `substrate.topologies.session`, STOP — do NOT "fix" by reordering `session/__init__.py` or by making the function-local imports module-level; report the exact traceback.

## Prerequisites

- 505 closed (BLACKBOARD 2026-12-04, commits `9b42eb72` + `2abfd24`): `delegate.py` lives inside `session/`; the session↔tool_loop module-level up-edge is gone.

## Context files

Read each IN FULL (no `offset`/`limit`, no grep excerpts — kit rule for read-the-file tasks):

- `../sdd-kit-3/AGENTS.md`.
- This card.
- `process/WORKING_AGREEMENT.md` (its canonical home registry has rows for `RunSpec`, `runs/run.py`, and related entities that must stay accurate after the move; you are NOT required to edit those rows — the supervisor handles the registry update).
- `src/substrate/topologies/runs/run.py` — the file being moved; re-derive each import's correct new-location depth.
- `src/substrate/topologies/runs/build.py` and `src/substrate/topologies/runs/review.py` — the two intra-`runs/` consumers.
- `src/substrate/topologies/runs/hold.py` — do not edit; read it to confirm it does NOT import from `.run` (grep returned no match; confirm by reading).
- `src/substrate/topologies/session/__init__.py` — the two function-local import sites and the surrounding code; confirm `ReportWritten`, `Returned`, `UserMessage` are defined ABOVE both function-local sites.
- `src/substrate/topologies/session/config.py` — the TYPE_CHECKING import at `:32`.
- `../substrate-ui/substrate_boundary.py` — the one allowed line.
- Each test file listed in Scope, so you see what the import name is used for (path repoint only; test behaviour must not change).

## Signal contract

### Emits

No new tag. Every committed record byte-identical.

### Invariants

- `src/substrate/topologies/session/run.py` exists; `src/substrate/topologies/runs/run.py` is gone.
- `runs/__init__.py` does NOT re-export anything from `run.py` today (verified) and does not need editing; if the file surfaces something, read it and decide — do not add new public exports.
- No module-level `from ..runs.run` or `from substrate.topologies.runs.run` import appears in `src/substrate/topologies/session/*.py` (the TYPE_CHECKING at `config.py:32` became intra-package and no longer matches that pattern). The two function-local imports inside `session_topology` now point at `.run`.
- `lint-imports` passes in substrate (2 kept, 0 broken); substrate-ui's import-boundary test passes.
- Every record on disk byte-identical.

## Artifact contract

### Files modified

- `git mv src/substrate/topologies/runs/run.py src/substrate/topologies/session/run.py`.
- The moved file's own imports (intra-package to `session/*`; correct depth for `api`/`kernel`/etc.).
- `src/substrate/topologies/session/config.py` (one line).
- `src/substrate/topologies/session/__init__.py` (two function-local import lines).
- `src/substrate/topologies/runs/build.py` (one line).
- `src/substrate/topologies/runs/review.py` (one line).
- The five test files listed in Scope.
- `../substrate-ui/substrate_boundary.py` (one line).

### Content assertions

- `test -f src/substrate/topologies/session/run.py && test ! -e src/substrate/topologies/runs/run.py`.
- `grep -rnE 'substrate\.topologies\.runs\.run|from \.\.runs\.run' src/ tests/ scripts/` returns nothing.
- `grep -nE 'substrate\.topologies\.runs\.run' ../substrate-ui/substrate_boundary.py` returns nothing.
- `grep -nE 'session\.run' ../substrate-ui/substrate_boundary.py` finds the repointed import.
- `grep -rnE '^from \.\.runs\.run|^from substrate\.topologies\.runs\.run' src/substrate/topologies/session/` returns nothing.

### Command exit codes

Run on this machine from the substrate worktree root unless noted. Each must exit 0 before close.

- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` — golden master byte-identical, no record regenerated.
- `.venv/bin/python -m pytest tests/test_run_session_329.py tests/test_callers_hold_330.py tests/test_hold_table_registry_447.py tests/test_trigger_names_264.py tests/substrate_ui_boundary_names.py -q` — the run-specific plus boundary tests, 0 failures.
- `.venv/bin/python -m pytest -m "not realmodel" -q` — the full non-realmodel suite, 0 failures.
- `.venv/bin/substrate conformance --no-perf` — 15 passed, 0 failed, 1 deferred, 1 skipped.
- `.venv/bin/python -m mypy` — 0 errors.
- `.venv/bin/lint-imports` — 2 kept, 0 broken.
- `.venv/bin/ruff check .` and `.venv/bin/ruff format --check .` — clean.
- From `../substrate-ui`: `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` — 0 failures.

## Observation contract

The golden master is byte-identical (pure relocation; no record changes). A substrate-ui run (build or review) still constructs a `RunSpec`, calls `session_topology` with it in `SessionConfig.run`, runs the session to a `ReportWritten`, and writes the report. The boundary-names test on the substrate side stays green with its one repointed `(path, name)` pair.

## Done criteria

`run.py` lives at `src/substrate/topologies/session/run.py`. No `src/substrate/topologies/session/*.py` imports `..runs.run` at module level; the two function-local imports inside `session_topology` point at `.run`. Every importer — `config.py`, `session/__init__.py`'s two function-local sites, `runs/build.py`, `runs/review.py`, the five test files, and the one substrate-ui boundary line — reaches `run.py` at its new path. The golden master, conformance, both suites, mypy, ruff and both import contracts are green.

## Notes to the builder

- This is a Move Function refactor, not a redesign. Do not change `RunSpec`'s fields, `compose_run`'s signature, `first_message`'s shape, `write_report`'s behaviour, or the `__all__` list. Do not rename anything. Do not reflow unrelated lines; `ruff format` will handle formatting if the file's own layout changes.
- Keep the two sites inside `session_topology` function-local. Lifting them to module level will likely create a circular package load.
- If `lint-imports` flags a new broken contract after your changes, STOP and report the exact contract and line — do not weaken the contract.
- If the full suite fails anywhere, read the first failure in full, diagnose the exact cause (no "flaky" — a failing test has a reason), and report it. Do not re-run to green.
- Do NOT touch `runs/hold.py`'s module-level imports from session — those are the DOWN edge the design keeps.
- Do NOT touch `session/__init__.py:669` (`from ..runs import hold as _hold`) or `:85` (TYPE_CHECKING `RunTable`) — Card D's work.
- Do NOT touch `../substrate-ui/build/python/lib/python3.14/site-packages/substrate/*` — the installed-package snapshot, regenerated by `npm run fetch-python`.
- Commit exactly once per repo: substrate first with message form `session: move run.py into session/ (sprint 506, stage 12 cycle break step 4)`; substrate-ui second with `substrate: run.py moved into session/ (substrate-ui follow-on for sprint 506)`. No `Co-Authored-By` trailers; no `🤖 Generated with [Claude Code]` footer (project rule). Do NOT push.

## Self-review checklist

Before declaring the card closed, re-run the checks yourself and confirm:

- [ ] `session/run.py` present; `runs/run.py` gone; `__all__` identical to before.
- [ ] No module-level `..runs.run` / `substrate.topologies.runs.run` import in `src/substrate/topologies/session/*.py` (grep clean per the pattern in Content assertions).
- [ ] Every importer in the Scope list points at `session.run`; the substrate-ui boundary line is the only line that imports substrate from substrate-ui.
- [ ] Golden master byte-identical, no record regenerated.
- [ ] Full non-realmodel substrate suite 0 failures; run-specific suite 0 failures; conformance 0 failed; mypy 0 errors; lint-imports 2 kept, 0 broken; ruff clean; substrate-ui suite 0 failures.
- [ ] Two commits (substrate + substrate-ui), no attribution footers, not pushed.

## Supervisor report shape

After the final gate exits 0, write one paragraph for the supervisor naming:
- The commit SHA in each repository.
- The grep output confirming `session/*` no longer reaches `runs.run` at module level (should be empty for the `^from` pattern).
- The pass/fail tally from every command in Command exit codes.
- Any file you touched that is not listed above, with its reason.
