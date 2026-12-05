# Sprint 529 — move the four leaf service files to top-level `substrate/session/` — Layout B step 3 wave 1

```yaml
---
id: 529
status: pending
phase: session topology/service split (Layout B); second batch of files into the top-level session service package
pass_kind: architecture
depends_on: [528]
plan: >
  Layout B paper
  (`process/planning/2026-12-05-session-split-and-refactor-process-research/PAPER-2026-12-05-session-topology-service-split-r1.md`
  §Module organization step 3) lists ten service-side files that move to `substrate/session/`.
  Four of them have no intra-service callers and nothing they import from siblings — true
  Mikado leaves:
    - `workspace.py`      (r4:555 "a git utility")
    - `application_registry.py` (r4:560 "TOML parser moved in sprint 518")
    - `pair_coding_composite.py` (r4:560 "the session opener")
    - `templates/` (r4:555 implied by "templates" in the `session/` contents list r4:933)
  Moving these four first lands a chunk with zero intra-service edges to rewrite and leaves
  `naming` and `mcp_channel` for the next card (they are imported by `bundles.py` and
  `registry.py`, which stay topology-side one more card).
cross_repo: substrate + substrate-ui (`substrate_boundary.py:59,60` imports
  `pair_coding_application` from pair_coding_composite and `load_manifests, spec_to_wire`
  from application_registry; both lines repoint)
hard_rule_6_exception: >
  YES — one atomic batch of four Mikado leaves with no intra-package dependencies. 10
  substrate external importers + 3 boundary-pin tuples + 2 substrate-ui boundary lines
  repoint. Same precedent as cards 495, 500, 519, 522, 527, 528.
---
```

## Context the builder reads first

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. `process/WORKING_AGREEMENT.md`.
4. `process/planning/2026-12-05-session-split-and-refactor-process-research/PAPER-2026-12-05-session-topology-service-split-r1.md` §Module organization.
5. `process/BLACKBOARD.md`'s 2026-12-05 entries and the sprint 527 + 528 built entries.

## Scope

Move four leaf files/directories from `src/substrate/topologies/session/` to `src/substrate/session/`. Repoint 10 external substrate importers and 2 substrate-ui boundary lines. Update `substrate/session/__init__.py` to re-export the public names each carries. Nothing else in Layout B's chain changes.

### Moves (`git mv` — hard rule 12)

```
git mv src/substrate/topologies/session/workspace.py              src/substrate/session/workspace.py
git mv src/substrate/topologies/session/application_registry.py   src/substrate/session/application_registry.py
git mv src/substrate/topologies/session/pair_coding_composite.py  src/substrate/session/pair_coding_composite.py
git mv src/substrate/topologies/session/templates                 src/substrate/session/templates
```

The `templates/` directory contains: `__init__.py`, `config.toml`, `interpolate.py`, and a `bundles/` subdirectory with `.tmpl.md` files. All move together.

### Import rewrites in the four moved files

The four files were at `src/substrate/topologies/session/*.py` (two dots up to reach substrate). At their new location, one dot reaches substrate. Relative-depth rewrites:

| Current pattern | After |
|---|---|
| `from ... import api` (3 dots, was topologies/session/*.py → substrate root) | `from substrate import api` (absolute) |
| `from ...kernel.X` (3 dots) | `from substrate.kernel.X import ...` |
| `from ...models.X` (3 dots) | `from substrate.models.X import ...` |
| `from ..X` (2 dots, was reaching topologies/) | Depends: if X is topology-side, `from substrate.topologies.X import ...`; if X is service-side (now a sibling), `from .X import ...` |

Read each moved file top-to-bottom; apply the rewrites against its new location. For `templates/interpolate.py`, confirm it imports only `re` and `typing` (observed in the grep); no rewrite needed.

### `src/substrate/session/__init__.py` update

The current `substrate/session/__init__.py` (from sprint 528) re-exports delegate's four names. Add re-exports for each moved file's public names. Read each moved file for its `__all__` (or its public names if `__all__` is absent) and add them to `substrate/session/__init__.py`'s `__all__`. Preserve the SPDX header + copyright + docstring from sprint 528; expand the docstring's list of contents.

The names substrate-ui's boundary reaches (must be exposed at the package root):

- `pair_coding_application` from pair_coding_composite.py
- `load_manifests`, `spec_to_wire` from application_registry.py

Other public names in the four files (read and enumerate them; add every one).

### Repoint external substrate importers

**workspace (6 importers):**

- `tests/session/test_review_331.py:27`
- `tests/session/test_hold_table_registry_447.py:26`
- `tests/session/test_callers_hold_330.py:26`
- `tests/session/test_run_session_329.py:20`
- `tests/session/test_build_332.py:27`
- `tests/session/test_workspace_315.py:14`

Rewrite: `from substrate.topologies.session.workspace import X` → `from substrate.session.workspace import X`.

**application_registry (3 substrate importers + substrate-ui boundary line):**

Live-grep substrate: `grep -rnE 'from +substrate\.topologies\.session\.application_registry|from +substrate\.topologies\.session +import +application_registry|from +[.]{1,5}session\.application_registry' src/ tests/ scripts/` returns the three lines.

Rewrite: `substrate.topologies.session.application_registry` → `substrate.session.application_registry`.

**templates (3 substrate importers):**

Live-grep substrate: `grep -rnE 'from +substrate\.topologies\.session\.templates|from +substrate\.topologies\.session +import +templates|from +[.]{1,5}session\.templates' src/ tests/ scripts/` returns the three lines.

Rewrite: `substrate.topologies.session.templates` → `substrate.session.templates`.

**pair_coding_composite (0 substrate importers + substrate-ui boundary line only):**

Nothing in `src/` or `tests/` or `scripts/` imports pair_coding_composite by path today (the Worker should re-verify with a live grep). The substrate-ui boundary line repoints.

### `tests/substrate_ui_boundary_names.py` update

The boundary-pin file lists `(module_path, name)` tuples. Tuples currently naming `substrate.topologies.session.pair_coding_composite` or `substrate.topologies.session.application_registry` repoint to `substrate.session.pair_coding_composite` and `substrate.session.application_registry` (or `substrate.session` package root if the names are in `__all__` there). Read the file first; match its existing style for path form. Path count may change; name count unchanged. Update any literal count assertion in `tests/test_substrate_ui_boundary_contract.py`.

### substrate-ui — `substrate_boundary.py` repoints

Two lines at `substrate_boundary.py:59,60`:

```python
from substrate.topologies.session.pair_coding_composite import pair_coding_application
from substrate.topologies.session.application_registry import load_manifests, spec_to_wire
```

Become:

```python
from substrate.session.pair_coding_composite import pair_coding_application
from substrate.session.application_registry import load_manifests, spec_to_wire
```

Live-grep substrate-ui's Python for any other occurrence and repoint:

```
grep -rnE 'from +substrate\.topologies\.session\.(workspace|application_registry|pair_coding_composite|templates)' ../substrate-ui/
```

### `pyproject.toml` — no change

`substrate.session` is already a layer post-528. The intra-topologies contract is unchanged. The main contract's `ignore_imports` is unchanged (the `substrate.api -> substrate.topologies.session.bundles` entry is unrelated — bundles stays topology-side for now).

### Hand-author log entry

Append one line to `process/WORKING_AGREEMENT.md`'s Hand-author log naming sprint 529 as a hard-rule-6 exception, grounds: four Mikado leaves in one atomic batch; each file has zero intra-service edges, and the batch shares its Worker context across the moves.

### DO NOT TOUCH

- `substrate-ui/build/python/lib/python3.14/site-packages/substrate/*` — installed snapshot.
- Any `web/vm/signals/*.json` — vocabulary data.
- Any `tests/golden/*/` — binary record fixtures.
- Anything in `topologies/session/` other than the four movers — registry, delegate (already moved), bundles, naming, mcp_channel, structs, vocabulary, views, turn, record, ci, config, prompts, roles, skills, model_class, context_slice, context_windows, environment, handoff, interrupt_fragment_producer, language_*, session_prompt_producer, transcript, run.py, runs/, bundles/ all stay.
- The lazy `substrate.api -> substrate.topologies.session.bundles` ignore — unrelated.
- `naming.py` and `mcp_channel.py` — have intra-service callers (bundles → naming; registry → mcp_channel); these move with their callers in the next card.

## Invariant

After the Worker's changes:

- `test -f src/substrate/session/workspace.py && test -f src/substrate/session/application_registry.py && test -f src/substrate/session/pair_coding_composite.py && test -d src/substrate/session/templates && test -f src/substrate/session/templates/interpolate.py`.
- `test ! -e src/substrate/topologies/session/workspace.py && test ! -e src/substrate/topologies/session/application_registry.py && test ! -e src/substrate/topologies/session/pair_coding_composite.py && test ! -d src/substrate/topologies/session/templates`.
- `grep -rnE 'from +substrate\.topologies\.session\.(workspace|application_registry|pair_coding_composite|templates)|from +substrate\.topologies\.session +import +(workspace|application_registry|pair_coding_composite|templates)' src/ tests/ scripts/` returns NOTHING.
- `grep -rnE 'substrate\.topologies\.session\.(workspace|application_registry|pair_coding_composite|templates)' ../substrate-ui/substrate_boundary.py ../substrate-ui/tests/ 2>/dev/null | grep -v __pycache__` returns NOTHING for code; stale comments outside import lines are OK.
- `python -c "from substrate.session import pair_coding_application, load_manifests, spec_to_wire; from substrate.session.workspace import ensure_repository, make_worktree; from substrate.session.templates.interpolate import interpolate_template if hasattr(__import__('substrate.session.templates.interpolate', fromlist=['interpolate_template']), 'interpolate_template') else None; print('leaves at top-level session: ok')"` exits 0. (The Worker reads the templates module for its real public function name and writes the correct one in the check.)
- `lint-imports` prints 3 kept, 0 broken.
- `tests/test_substrate_ui_boundary_contract.py` passes.
- Every file on disk under `tests/golden/*/` byte-identical.

## Command exit codes (all 0, `PYTHONPATH="$PWD/src"`)

Substrate side (run from `worktrees/sprint-529-leaf-service-files/substrate`):

- Import probe above (exit 0).
- `python -m pytest tests/session/ tests/tool_loop/ tests/test_substrate_ui_boundary_contract.py tests/record/test_golden_master_18_360.py -q --timeout=300`.
- `python -m pytest -m "not realmodel" -q --timeout=300` — 0 failures.
- `substrate conformance --no-perf` — 15 passed, 0 failed, 1 deferred, 1 skipped.
- `python -m mypy` — 0 errors.
- `lint-imports` — 3 kept, 0 broken.
- `ruff check .` and `ruff format --check .`.
- `scripts/ci_local.sh 3.14` returns 0.

Substrate-ui side (run from `worktrees/sprint-529-leaf-service-files/substrate-ui`, using `../substrate/.venv/bin/python`):

- `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q --timeout=300`.
- `ruff check .` and `ruff format --check .`.
- `npm run build`, `npm run test:unit`, `npm run test:py` per RUNBOOK commands 1-7.

## Done

Four leaf service files live at `substrate.session.*`. The top-level service package holds delegate (from sprint 528) + the four leaves + the `__init__.py` re-exports. Every importer in both repos reaches the new path. Both repos' suites green. Records byte-identical.

## Notes

- Commit substrate first with message `session: move workspace, application_registry, pair_coding_composite, templates to top-level substrate/session/ (sprint 529, Layout B step 3 wave 1)`.
- Commit substrate-ui second with message `substrate: four leaf service files moved to substrate/session/ (substrate-ui follow-on for sprint 529)`.
- No attribution footer on either commit. Do NOT push; the Supervisor pushes on grade.
- Your `idle_notification` is a HARD return. Commit each repo before returning; every gate exit 0 before returning; never report "running in background" and yield.
- If `lint-imports` flags a broken contract, STOP and name the broken edge. Do not weaken the contract to pass.
- `tests/fixtures/language/substrate-text-1.json` is now tracked in Git (fixed at main `48479a5e`); no manual copy into the worktree needed. Still run `uv sync --extra dev` if `.venv` is absent and `npm ci` if `node_modules` is absent before the pre-commit hook needs them.

## Supervisor report shape

One paragraph: both commit SHAs; the `leaves at top-level session: ok` one-liner; the invariant greps (each: "empty"); the test tallies for both repos; any file touched beyond the card's list with its reason; any file whose intra-import classification turned out ambiguous.
