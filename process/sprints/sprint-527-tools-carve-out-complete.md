# Sprint 527 — carve `substrate/tools/` out of `topologies/tool_loop/` (complete) — r4:572 cure #1, Layout B's first mechanical step

```yaml
---
id: 527
status: pending
phase: session topology/service split (Layout B); r4 cycle cure #1 (tool identity moves into tools/)
pass_kind: architecture
depends_on: [522, 523]
supersedes: 525
plan: >
  `RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md:572-574` names the cure: "Tool
  identity moves into `tools/`, which knows nothing of sessions, and `session` imports it one
  way." r4:931 places `tools/` at the top level ("Tool[Args], ToolContext, the tool suite, one
  Struct per tool"). SEQUENCE:247 names "Non-topologies leave `topologies/`" in stage 12.
  Layout B paper at
  `process/planning/2026-12-05-session-split-and-refactor-process-research/PAPER-2026-12-05-session-topology-service-split-r1.md`
  §Module organization names this move as step 1 of Layout B's Mikado chain. BLACKBOARD user
  entry 2026-12-05 records the Architect's choice of Layout B.
cross_repo: substrate + substrate-ui (`substrate_boundary.py:112,127` imports Tool, full_suite,
  TaskTable, TaskStatus from `tool_loop.tools` / `tool_loop.background`; those two lines repoint
  to `substrate.tools` / `substrate.tools.background`)
hard_rule_6_exception: >
  YES — one atomic carve-out. Two files move via `git mv`; ~95 `tool_loop.tools` importers plus
  12 `tool_loop.background` importers in substrate repoint; the main layers contract gains
  `substrate.tools` as a new layer. Same precedent as cards 495, 500, 519, 522. The alternative
  (Strangler Fig shim + per-importer migration chain) would land ~30 small cards over days; the
  atomic carve-out's cost is one Worker dispatch and one gate run, and the Worker has the full
  context the chain-of-small-cards form sheds across dispatches.
pre-landed artifacts:
  - `1ce5fc01` created `src/substrate/tools/__init__.py` as an expand-phase shim pointing UP to
    `substrate.topologies.tool_loop.tools` and `.background`. This card REPLACES that shim's
    content: after the card, `substrate/tools/__init__.py` re-exports from `.tools` and
    `.background` (intra-package, downward), and the upward edges disappear.
  - `9e0782dc` migrated `src/substrate/topologies/session/vocabulary.py` to import three
    tool-name constants from `substrate.tools` (not from `..tool_loop.tools`). That migration
    keeps working after this card — `substrate.tools.TOOL_NAME_BUILD/DELEGATE/REVIEW` continue
    to resolve, now from the real `substrate/tools/tools.py` instead of through the shim.
---
```

## Context the builder reads first

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. `process/WORKING_AGREEMENT.md`.
4. `process/planning/2026-12-05-session-split-and-refactor-process-research/PAPER-2026-12-05-session-topology-service-split-r1.md` §Module organization + §Standard implementation.
5. `process/planning/2026-12-05-session-split-and-refactor-process-research/EVIDENCE-2026-12-05-layout-b-throwaway-pass.md` — the empirical pass result that unblocked this card.
6. `process/BLACKBOARD.md`'s 2026-12-05 entries (user decision + agent-resolved dual classification).

## Scope

Carve `substrate.tools` and `substrate.tools.background` out of `substrate.topologies.tool_loop.tools` and `substrate.topologies.tool_loop.background`. Physically move the definitions. Repoint every importer in substrate and in substrate-ui. Add `substrate.tools` to the main layers contract. Nothing else in Layout B's chain changes.

### Moves (`git mv` — hard rule 12)

```
git mv src/substrate/topologies/tool_loop/tools.py      src/substrate/tools/tools.py
git mv src/substrate/topologies/tool_loop/background.py src/substrate/tools/background.py
```

### `src/substrate/tools/__init__.py` after the moves

Replace the current expand-phase shim with a clean re-export from the co-package `.tools` and `.background` submodules. SPDX header stays. Docstring describes the final shape: "The tool abstraction a tool-using topology uses. Tool, ToolContext, per-tool arg Structs, the suite functions, the tool-name constants (from .tools) and the background-task table (from .background). r4:931 places this at substrate's top level; every topology that uses tools imports from here." Imports read `from .tools import ...` and `from .background import ...`. The `__all__` list stays as it is today (verified by greps before and after the Worker's edit).

### `src/substrate/tools/tools.py` after the move

Its imports were written against `substrate/topologies/tool_loop/tools.py`. At its new location `substrate/tools/tools.py`, the relative-import depths change:

- `from ... import api` (3 up: tool_loop → topologies → substrate) → `from .. import api` (2 up: tools → substrate).
- `from ...kernel.errors import ...` → `from ..kernel.errors import ...`.
- `from ...kernel.X` or any other `...X` imports (3 up) → `from ..X` (2 up).
- Live-grep the moved file for `from \.{2,5}` and recompute every one against the new location.
- If `tools.py` function-local imports anything from `substrate.topologies.*` (e.g. session-reaching symbols inside a helper), make the import module-level absolute: `from substrate.topologies.X import Y`. NOT allowed: a module-level import from `tools.py` to `substrate.topologies.*` — that would be an upward layer edge. Any such line discovered goes function-local or the symbol it needs is refactored out.

### `src/substrate/tools/background.py` after the move

Same depth adjustment — `from ...X` → `from ..X`. Live-grep after the move.

### `src/substrate/topologies/tool_loop/__init__.py` update

The current `topologies/tool_loop/__init__.py` re-exports Tool, ToolContext, TaskTable, etc. from `.tools` and `.background`. After the move those two files are gone from `tool_loop/`. Replace the re-export with:

```python
from substrate.tools import Tool, ToolContext, full_suite, ...  # and every name the old re-export carried
from substrate.tools.background import TaskTable, TaskStatus, ...  # ditto
```

Read the current `tool_loop/__init__.py` to see exactly which names it re-exports; preserve every one. `__all__` stays identical.

This keeps the back-compat surface `from substrate.topologies.tool_loop import Tool` working for the duration of the rest of Layout B's chain. The chain's later cards remove the re-export when every caller has moved. For this card it stays.

### Repoint every direct importer in substrate

Current counts (greps on substrate main `705a4d55`):
- 95 lines in substrate import `from .tool_loop.tools` / `from ...tool_loop.tools` / `from substrate.topologies.tool_loop.tools` (the one at `session/vocabulary.py:31` already uses `from ...tools`).
- 12 lines in substrate import `from .tool_loop.background` / `from substrate.topologies.tool_loop.background`.

Rewrites:

| Pattern | Rewrite |
|---|---|
| `from substrate.topologies.tool_loop.tools import X` | `from substrate.tools import X` (prefer package root for public names in `__all__`; use `.tools` submodule only for names not in `__all__`). |
| `from substrate.topologies.tool_loop.background import X` | `from substrate.tools.background import X`. |
| `from ..tool_loop.tools import X` (inside `src/substrate/topologies/*/`) | `from ...tools import X` (3 dots: up to substrate, then into tools). |
| `from ...tool_loop.tools import X` (inside `src/substrate/topologies/*/subpkg/`) | `from ....tools import X` (4 dots) OR absolute `from substrate.tools import X`. Prefer absolute inside deep subpackages. |
| Function-local `from ..tool_loop.tools import X` or `from substrate.topologies.tool_loop.tools import X` | Same rewrites; function-local-ness is preserved. |

Live-grep passes to verify (each returns zero after the Worker's edits):

```
grep -rnE 'from +[.]{1,5}tool_loop\.tools|from +substrate\.topologies\.tool_loop\.tools' src/ tests/ scripts/
grep -rnE 'from +[.]{1,5}tool_loop\.background|from +substrate\.topologies\.tool_loop\.background' src/ tests/ scripts/
```

Exceptions: the two lines inside `topologies/tool_loop/__init__.py` itself reach the NEW path `substrate.tools` / `substrate.tools.background` (see above). The greps above look for OLD paths; after the move those grep lines return empty.

### `pyproject.toml` main layers contract update

Add `substrate.tools` as a NEW layer BELOW `substrate.topologies` and ABOVE `substrate._daemon | substrate.models`. The contract becomes:

```toml
layers = [
  "substrate.cli",
  "substrate.app",
  "substrate.assay | substrate.conformance",
  "substrate.topologies | substrate.reference",
  "substrate.tools",                                   # NEW
  "substrate._daemon | substrate.models",
  "substrate.api",
  "substrate.projections | substrate.testing",
  "substrate.composition | substrate.termination | substrate.views",
  "substrate.kernel | substrate.home",
  "substrate.protocols",
  "substrate.types | substrate.language",
]
```

The `ignore_imports` list of the MAIN contract stays unchanged (the `substrate.api -> substrate.topologies.session.bundles` entry is unrelated to this card).

### `pyproject.toml` intra-topologies contract — NO change

The intra-topologies contract has two documented exceptions (`substrate_tools -> session.registry` and `substrate_tools -> topologies.bundled`). Both stay as-is. This card does not touch them.

### `tests/substrate_ui_boundary_names.py` update

The boundary-pin file lists `(module_path, name)` tuples substrate-ui imports. Any entry whose module is `substrate.topologies.tool_loop.tools` or `substrate.topologies.tool_loop.background` repoints to `substrate.tools` or `substrate.tools.background`. Read the file, enumerate matching tuples, rewrite each. Path count may change by ±1 or ±2; name count stays identical. Update `tests/test_substrate_ui_boundary_contract.py`'s path-count assertion if it is a literal.

### substrate-ui — `substrate_boundary.py` repoints

Two lines in `substrate_boundary.py`:

| Current | After |
|---|---|
| `substrate_boundary.py:112`: `from substrate.topologies.tool_loop.background import TaskStatus, TaskTable` | `from substrate.tools.background import TaskStatus, TaskTable` |
| `substrate_boundary.py:127`: `from substrate.topologies.tool_loop.tools import Tool, full_suite` | `from substrate.tools import Tool, full_suite` |

Live-grep across substrate-ui's Python (incl. tests) for any other occurrence of `tool_loop.tools` or `tool_loop.background` and repoint. Python held in TS strings (`harness/shakeout/*.ts`) + `scripts/fetch-python-runtime.sh` — grep and repoint if present.

### DO NOT TOUCH

- `substrate-ui/build/python/lib/python3.14/site-packages/substrate/*` — installed snapshot.
- Any `web/vm/signals/*.json` — vocabulary data.
- `tests/golden/*/events-*.jsonl` or any record fixture — binary data; this is a pure path refactor.
- The `substrate.api` lazy `__getattr__` for bundles — unrelated.
- The intra-topologies contract's two documented `ignore_imports` entries — unrelated.
- Anything in `topologies/tool_loop/` other than `__init__.py`'s re-export edit: `agency.py`, `kinds.py`, `substrate_tools.py`, `records/`, etc. all stay.

### Hand-author log entry

Append one line to `process/WORKING_AGREEMENT.md`'s Hand-author log naming sprint 527 as a hard-rule-6 exception, grounds: one coherent carve-out, 107+ importer repoints across both repos, atomic because partial state would create upward layer edges and churn the contract.

## Invariant

After the Worker's changes:

- `test -f src/substrate/tools/tools.py && test -f src/substrate/tools/background.py && test -f src/substrate/tools/__init__.py`.
- `test ! -e src/substrate/topologies/tool_loop/tools.py && test ! -e src/substrate/topologies/tool_loop/background.py`.
- `grep -rnE 'from +[.]{1,5}tool_loop\.tools|from +substrate\.topologies\.tool_loop\.tools' src/ tests/ scripts/` returns NOTHING.
- `grep -rnE 'from +[.]{1,5}tool_loop\.background|from +substrate\.topologies\.tool_loop\.background' src/ tests/ scripts/` returns NOTHING.
- `grep -nE 'tool_loop\.tools|tool_loop\.background' ../substrate-ui/substrate_boundary.py` returns NOTHING.
- `python -c "from substrate.tools import Tool, ToolContext, full_suite, TOOL_NAME_DELEGATE, CALCULATOR; from substrate.tools.background import TaskTable, TaskStatus; from substrate.topologies.tool_loop import Tool as BackCompatTool; assert BackCompatTool is Tool; print('tools carve-out: ok')"` prints `tools carve-out: ok` and exit 0.
- `lint-imports` prints 3 kept, 0 broken, with `substrate.tools` named as a layer in the main contract.
- `tests/test_substrate_ui_boundary_contract.py` passes with updated path count (name count unchanged).
- Every file on disk under `tests/golden/*/` byte-identical to its pre-move state.

## Command exit codes (all 0, `PYTHONPATH="$PWD/src"`)

Substrate side (run from `worktrees/sprint-527-tools-carve-out/substrate`):

- `python -c "from substrate.tools import Tool, ToolContext; from substrate.tools.background import TaskTable; from substrate.topologies.tool_loop import Tool as BT; assert BT is Tool; print('ok')"`.
- `python -m pytest tests/tool_loop/ tests/test_substrate_ui_boundary_contract.py tests/record/test_golden_master_18_360.py tests/session/test_parked_session_resumes_under_converted_session.py -q`.
- `python -m pytest -m "not realmodel" -q` — 0 failures.
- `substrate conformance --no-perf` — 15 passed, 0 failed, 1 deferred, 1 skipped.
- `python -m mypy` — 0 errors.
- `lint-imports` — 3 kept, 0 broken.
- `ruff check .` and `ruff format --check .`.
- `scripts/ci_local.sh 3.14` returns 0 (the project's gate wrapper).

Substrate-ui side (run from `worktrees/sprint-527-tools-carve-out/substrate-ui`, using `../substrate/.venv/bin/python` per the project's cross-repo convention):

- `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q`.
- `ruff check .` and `ruff format --check .`.
- `npm run build` + `npm run test:unit` + `npm run test:py` per `RUNBOOK` commands 1-7 (skip 8-16, the packaged-app harnesses — the harness sprint runs them at Layout B's chain close).

## Done

`Tool`, `ToolContext`, the per-tool arg Structs (ReadFile/Glob/Grep/...), the default implementations, the suite functions (`full_suite`, `suite_describe`, `ollama_tools`, `parse_tool_call`, `CALCULATOR`), the tool-name constants (`TOOL_NAME_*`, `TOOL_NAMES`), and `TaskTable`/`TaskStatus`/`Task` live at `substrate.tools` and `substrate.tools.background`. Every importer in both repos reaches the new path. The main contract names `substrate.tools` as a layer below `substrate.topologies`. Both repos' suites green. Records byte-identical.

## Notes

- Commit substrate first with message `tools: carve Tool/ToolContext/TaskTable out of tool_loop into substrate/tools/ (sprint 527, r4:572 cure #1)`.
- Commit substrate-ui second with message `substrate: tools carved out of tool_loop (substrate-ui follow-on for sprint 527)`.
- No attribution footer on either commit. Do NOT push; the Supervisor pushes on grade.
- Your `idle_notification` is a HARD return. Commit each repo before returning. Every gate exit 0 before returning. Never report "running in background" and yield.
- If `lint-imports` flags a broken contract, STOP and name the broken edge in your report. Do not weaken the contract to pass.
- If a `git mv` dirties the working tree in a way `git status` reports as both a deletion and a creation (Git's rename-detection threshold), run `git status --find-renames=50%` to confirm Git sees it as a rename; commit anyway (Git's log preserves the rename).

## Supervisor report shape

One paragraph: both commit SHAs; `tools carve-out: ok` one-liner; the four invariant greps (each: "empty"); the test tally for both repos; `substrate.tools` layer visible in `lint-imports` output or in the committed `pyproject.toml` diff; the boundary contract's new path count; any file touched beyond the card's scope with its reason.
