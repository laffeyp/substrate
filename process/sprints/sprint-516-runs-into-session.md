# Sprint 516 — move `runs/` package into `session/runs/` (stage 12, Contents of topologies/, 3 of 5)

```yaml
---
id: 516
status: pending
phase: substrate-refactor-record (sequence stage 12 — module organization, Contents of topologies/)
pass_kind: architecture
depends_on: [515]
plan: SEQUENCE :247; design r4 §"Contents of `topologies/`" (`runs/` → `session/runs/`); hard-rule-6 exception logged — atomic: `runs/` sits BELOW `session/` in the current intra-topologies layers contract, so moving the whole package into `session/` and updating the contract and its two documented TYPE_CHECKING `ignore_imports` entries must land together or `lint-imports` fails between files.
cross_repo: substrate only
hard_rule_6_exception: YES — same precedent as cards 495/500/512/513. Moving a sub-package reaches every one of its importers at once.
---
```

## Context the builder reads first

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. `process/WORKING_AGREEMENT.md`.

## Scope

Move `src/substrate/topologies/runs/` (package: `__init__.py`, `build.py`, `hold.py`, `review.py`, `review_styles/`) into `src/substrate/topologies/session/runs/`. After sprint 506, `run.py` already lives at `session/run.py` separately and stays there; this card moves ONLY the remaining `runs/` package.

**Moves (`git mv`):**
- `git mv src/substrate/topologies/runs/__init__.py src/substrate/topologies/session/runs/__init__.py` (create the `session/runs/` folder on disk first).
- `git mv src/substrate/topologies/runs/build.py src/substrate/topologies/session/runs/build.py`.
- `git mv src/substrate/topologies/runs/hold.py src/substrate/topologies/session/runs/hold.py`.
- `git mv src/substrate/topologies/runs/review.py src/substrate/topologies/session/runs/review.py`.
- `git mv src/substrate/topologies/runs/review_styles src/substrate/topologies/session/runs/review_styles` (the whole directory).

After the moves, `src/substrate/topologies/runs/` no longer exists; `test ! -e src/substrate/topologies/runs` must hold.

**Convert each moved file's own imports.** Read every moved file IN FULL. A file at `topologies/runs/build.py` that imports `from ..session.X` now lives at `topologies/session/runs/build.py`, so `..session.X` becomes `..X` (same-package reach). A file importing `from ...kernel.X` goes one dot deeper: `....kernel.X`. Example changes expected:
- `build.py`: `from ..session import session_topology` → `from .. import session_topology`; `from ..session.config import SessionConfig` → `from ..config import SessionConfig`; etc.
- `review.py`: same pattern.
- `hold.py`: `from ..session import …` → `from .. import …`; its `from ..tool_loop.kinds import TOOL_CALL`, `from ..tool_loop.tools import ...` now cross up one more level: `from ...tool_loop.kinds import TOOL_CALL`, `from ...tool_loop.tools import ...`.
- `build.py` and `review.py` also import `from ..tool_loop.*` — same `..` → `...` adjustment.
- `__init__.py`: adjust whatever its imports say.
- Non-session kernel/api imports cross up one more `.` (added depth).

Live-grep the moved files after your first edit pass to confirm no `from ..session` relative import remains inside `session/runs/*.py`.

**Repoint external importers** (live-grep authoritative):

- `src/substrate/topologies/session/config.py:31` TYPE_CHECKING `from ..runs.hold import RunTable` → `from .runs.hold import RunTable` (intra-package now).
- `src/substrate/topologies/session/__init__.py:107` TYPE_CHECKING `from ..runs.hold import RunTable` → `from .runs.hold import RunTable`.
- `src/substrate/topologies/session/__init__.py:669` function-local `from ..runs import hold as _hold` (per sprint 508 BLACKBOARD this was removed — confirm by grep; if present, repoint `from .runs import hold as _hold`).
- Any OTHER `src/substrate/topologies/session/*.py` file that imports `..runs.*` becomes `.runs.*`.
- `src/substrate/app.py` and `src/substrate/cli.py` — live-grep them. Likely `from .topologies.runs import ...` becomes `from .topologies.session.runs import ...`. Report what you repoint.
- Tests: `tests/test_hold_table_registry_447.py:20`, `tests/test_review_331.py:17-18,230`, `tests/test_tools_on_the_pattern_339.py:12-14`, `tests/test_callers_hold_330.py:21`, `tests/test_tool_args_skill_and_runs_435.py:22-26`, `tests/test_build_332.py:19-20`, `tests/support/tools_pre_seam_435.py:15-16,23`. Every `substrate.topologies.runs.X` / `from substrate.topologies.runs import …` becomes `substrate.topologies.session.runs.X` / `from substrate.topologies.session.runs import …`. Live-grep for additional test consumers the list omits.

**Update `pyproject.toml`'s intra-topologies layers contract.** The current contract has four layers `applications, runs, session, tool_loop`. After this move, `runs` is empty as a top-level `substrate.topologies.*` package. Change the `layers` list to the three layers `applications, session, tool_loop` (remove `runs`). Update the four `ignore_imports` entries:
- Keep `substrate.topologies.tool_loop.substrate_tools -> substrate.topologies.session.registry` (unchanged).
- Keep `substrate.topologies.tool_loop.substrate_tools -> substrate.topologies.bundled` (unchanged).
- Change `substrate.topologies.session.config -> substrate.topologies.runs.hold` to `substrate.topologies.session.config -> substrate.topologies.session.runs.hold`. But wait: `session.config → session.runs.hold` is an intra-package import (session reaching its own sub-package), which the contract does NOT forbid. Instead of adjusting the ignore, REMOVE this entry (and the next): the two TYPE_CHECKING `RunTable` imports became intra-package by this move, so no exception is needed. After removal the `ignore_imports` list has exactly 2 entries: the SessionStatus function-local and the bundled function-local.

The updated contract block in `pyproject.toml`:
```toml
[[tool.importlinter.contracts]]
name = "topologies: session > tool_loop (applications on top)"
type = "layers"
containers = ["substrate.topologies"]
layers = [
  "applications",
  "session",
  "tool_loop",
]
exhaustive = false
ignore_imports = [
  "substrate.topologies.tool_loop.substrate_tools -> substrate.topologies.session.registry",
  "substrate.topologies.tool_loop.substrate_tools -> substrate.topologies.bundled",
]
```

The name string changes to reflect the new layer list. Update the preceding comment block in the same file accordingly.

**Append one line to `process/WORKING_AGREEMENT.md`'s Hand-author log** naming this card as a hard-rule-6 atomic exception. Match the format of the existing entry.

**DO NOT TOUCH:**
- `session/run.py` (sprint 506) — stays at its current location, separate from `session/runs/`.
- `tests/substrate_ui_boundary_names.py` and `tests/test_substrate_ui_boundary_contract.py` — no boundary entry references `substrate.topologies.runs` directly (confirm by grep); boundary pin count stays 103.

## Invariant

After your changes:
- `test -d src/substrate/topologies/session/runs && test -f src/substrate/topologies/session/runs/__init__.py && test -f src/substrate/topologies/session/runs/build.py && test -f src/substrate/topologies/session/runs/hold.py && test -f src/substrate/topologies/session/runs/review.py`.
- `test ! -e src/substrate/topologies/runs`.
- `grep -rnE 'from \.\.?runs\.|from substrate\.topologies\.runs\b|from substrate\.topologies import.*runs\b' src/ tests/ scripts/` returns nothing (the full old-path pattern is gone).
- `lint-imports` passes with `Contracts: 3 kept, 0 broken.`, and its output lists the new contract name `"topologies: session > tool_loop (applications on top)"`.
- Every record on disk byte-identical.

## Command exit codes (all 0, set `PYTHONPATH="$PWD/src"`)

- `python -m pytest tests/test_hold_table_registry_447.py tests/test_review_331.py tests/test_tools_on_the_pattern_339.py tests/test_callers_hold_330.py tests/test_tool_args_skill_and_runs_435.py tests/test_build_332.py tests/test_run_session_329.py tests/test_golden_master_18_360.py -q` — 0 failures.
- `python -m pytest -m "not realmodel" -q` — 0 failures.
- `substrate conformance --no-perf` — 15/0/1/1.
- `python -m mypy` — 0 errors.
- `lint-imports` — 3 kept, 0 broken.
- `ruff check .` and `ruff format --check .` — clean.

## Done

The full `runs/` package lives at `topologies/session/runs/`; every importer reaches it there; the layers contract names three layers (`applications, session, tool_loop`) with two documented `ignore_imports`; gates green.

## Notes to the builder

- Commit exactly once with message `session: move runs/ package into session/runs/ and squeeze the layers contract (sprint 516, Contents of topologies/)`. No attribution footer. Do NOT push.
- Your `idle_notification` is a HARD return: commit before returning; run every gate to exit 0 before returning; never report "running in background" and yield.
- Live-grep is authoritative over the Scope list. If a consumer appears the card didn't name, repoint it and record it in your supervisor report.
- If `lint-imports` flags a broken contract after your edit, STOP and name the broken edge — do not weaken the contract.

## Supervisor report shape

One paragraph: commit SHA; the invariant greps (empty for the old path; new contract name appears in `lint-imports` output); the gate tally; any file touched that the card didn't list, with the reason.
