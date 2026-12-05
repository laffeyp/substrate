# Sprint 521 — tests mirror the package (stage 12, SEQUENCE :247 final item)

```yaml
---
id: 521
status: pending
phase: substrate-refactor-record (sequence stage 12 — module organization, Tests mirror the package)
pass_kind: architecture
depends_on: [520]
plan: SEQUENCE :247 ("Tests move to mirror the package"); design r4 §"Test layout" (`tests/kernel/`, `tests/session/`, `tests/topologies/`, `tests/support/`)
cross_repo: substrate only
hard_rule_6_exception: YES — one atomic card moves 306 test files into a tree that mirrors `src/substrate/`. One concept (mirror the package), one commit, logged.
---
```

## Context the builder reads first

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. `process/WORKING_AGREEMENT.md`.

## Scope

`tests/` currently holds 306 `test_*.py` files flat at the top level plus `tests/support/` with helpers, `tests/fixtures/`, `tests/golden/`, `tests/substrate_ui_boundary_names.py`, `tests/conftest.py`, and a handful of underscore-prefixed non-test modules (`_characterization_361.py`, `_typed_topology_negatives_365.py`). Design r4 §Test layout and SEQUENCE :247 require the tree to mirror `src/substrate/`.

**Target layout** (create the dirs; none has `__init__.py` unless noted):

```
tests/
  conftest.py            (stays put)
  support/               (stays put — already a package)
  fixtures/              (stays put)
  golden/                (stays put)
  substrate_ui_boundary_names.py  (stays put — the contract test reads it)
  test_substrate_ui_boundary_contract.py  (stays put — pairs with substrate_ui_boundary_names.py)
  kernel/
  session/
  tool_loop/
  topologies/
  adapters/
  conformance/
  language/
  assay/
  cli/
  record/                (new; Record and serialization tests)
  projections/
  app/                   (tests of substrate.app facade)
  api/                   (tests of substrate.api facade)
```

**Classify every `test_*.py` file in `tests/`** by reading its first 60 lines (imports + module docstring) and placing it under the subdir that mirrors what it tests. Rules:

- A test that imports from `substrate.kernel.*` or tests Bus / Runtime / policies / triggers / topology registration → `tests/kernel/`.
- A test that imports from `substrate.topologies.session.*` → `tests/session/`.
- A test that imports from `substrate.topologies.tool_loop.*` → `tests/tool_loop/`.
- A test that imports from `substrate.topologies.*` (a specific topology package other than session/tool_loop) → `tests/topologies/` (keep the flat form inside that dir; do NOT create one subdir per topology family unless more than 3 tests target the same family — then make a subdir for that family).
- A test that imports from `substrate.adapters.*` → `tests/adapters/`.
- A test that imports from `substrate.conformance.*` or runs the conformance checks → `tests/conformance/`.
- A test that imports from `substrate.language.*` → `tests/language/`.
- A test that imports from `substrate.assay.*` → `tests/assay/`.
- A test that imports from `substrate.cli.*` or asserts CLI behaviour → `tests/cli/`.
- A test that imports from `substrate.projections.*` → `tests/projections/`.
- A test that imports from `substrate.api` only → `tests/api/`.
- A test that imports from `substrate.app` only → `tests/app/`.
- A test that imports Record / record-serialization / log framing → `tests/record/`.
- A test whose imports span multiple of the above → place it under the module it most tests (first non-test import often tells you). If genuinely ambiguous, use `tests/` top-level; do not force a bad classification.

**Move each file with `git mv`**. 306 moves. Preserve the filename (including sprint-number suffix `_NNN.py`) — git history follows via `git log --follow`. Do NOT rename files. Do NOT edit any file's content.

**Exception files** (stay at `tests/` top level, not moved):
- `conftest.py`.
- `substrate_ui_boundary_names.py` and `test_substrate_ui_boundary_contract.py` — pair that reads itself.
- `_characterization_361.py` and `_typed_topology_negatives_365.py` — non-test helper modules (no `test_` prefix).

**DO NOT TOUCH:**
- Any test's content. Not one line. If a test does `from tests.support.X import Y`, that import continues to resolve because pytest's rootdir machinery handles `tests/` without `__init__.py` (same as today). Confirm by running `-q` collection on the targeted-tests subset BEFORE committing.
- `pyproject.toml`'s `[tool.pytest.ini_options]` `testpaths = ["tests"]` — pytest collects recursively; no config change needed.
- `tests/support/`, `tests/fixtures/`, `tests/golden/` — these packages/dirs stay put.
- `.pre-commit-config.yaml` or CI workflow files — no path references to `tests/test_*.py` directly that would break on subdir move (confirm by grep; if any script hardcodes a path, STOP and report).

**Append one line to `process/WORKING_AGREEMENT.md`'s Hand-author log** naming this card as a hard-rule-6 atomic exception.

## Invariant

After your changes:
- `ls tests/*.py` shows ONLY `substrate_ui_boundary_names.py`, `test_substrate_ui_boundary_contract.py`, `_characterization_361.py`, `_typed_topology_negatives_365.py`, `conftest.py`. Every other former top-level test file has moved.
- `find tests -maxdepth 3 -name 'test_*.py' | wc -l` returns a count matching the previous top-level count (302 after subtracting the 4 exception files kept at the top).
- `.venv/bin/python -m pytest -m "not realmodel" --collect-only -q 2>&1 | tail -3` reports the same total test count as before your changes (verify by running collect BEFORE the first move, record the number, re-run after moves — they MUST match).
- `lint-imports` passes with 3 kept, 0 broken.
- Every record on disk byte-identical.

## Command exit codes (all 0, `PYTHONPATH="$PWD/src"`)

- `python -m pytest -m "not realmodel" --collect-only -q | tail -1` — count matches baseline.
- `python -m pytest tests/test_substrate_ui_boundary_contract.py -q` — the one test that reads `tests/substrate_ui_boundary_names.py` still passes.
- `python -m pytest tests/golden/../test_golden_master_18_360.py -q` (or wherever you put it) — golden master passes.
- `python -m pytest -m "not realmodel" -q` — full suite 0 failures.
- `substrate conformance --no-perf` — 15/0/1/1.
- `python -m mypy` — 0 errors.
- `lint-imports` — 3 kept, 0 broken.
- `ruff check .` and `ruff format --check .` — clean.

## Done

Every top-level `test_*.py` except the four exceptions lives under a subdir that mirrors `src/substrate/`; the test count is preserved; pytest discovers and runs every test; all gates green.

## Notes

- Commit exactly once with message `tests: mirror the package layout (sprint 521, stage 12 final mechanical move)`. No attribution footer. Do NOT push.
- Your `idle_notification` is a HARD return. Commit before returning; every gate exit 0 before returning; never report "running in background" and yield.
- If the collect count changes between baseline and post-move runs, STOP and report the difference. A test that moves into a dir pytest can't discover is a silent regression.
- If a test fails after the move that was passing before, read the first failure in full. Check if it was reading a relative file path (`open("golden/some.record")`) — such tests may need their path updated. If so, update the path and record the file in your supervisor report.

## Supervisor report shape

One paragraph: commit SHA; the pre-move and post-move collect counts (must match); the invariant greps; the gate tally; any test file whose content you had to touch (a path string, say) with the exact reason.
