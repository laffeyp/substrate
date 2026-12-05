# Sprint 528 — move `delegate` out of `topologies/session/` into top-level `substrate/session/` — Layout B step 2

```yaml
---
id: 528
status: pending
phase: session topology/service split (Layout B); first file into the top-level session service package
pass_kind: architecture
depends_on: [527]
plan: >
  Layout B paper at
  `process/planning/2026-12-05-session-split-and-refactor-process-research/PAPER-2026-12-05-session-topology-service-split-r1.md`
  §Module organization step 2: "Delegate-to-service move. `delegate.py` moves from
  `topologies/session/delegate.py` to the new `substrate/session/delegate.py` (the new
  top-level package first appears here)." `RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md:575`
  names the cure: "`tool_loop/delegate.py` imports `session_registry` and
  `session.vocabulary`, because the delegate tool starts a child session. Cure: `delegate` is
  a session operation; it moves to `session/`." Layout B places that `session/` at top-level,
  not under `topologies/`, because the service package sits above the topologies layer.
  BLACKBOARD user entry 2026-12-05 records the Architect's choice of Layout B.
cross_repo: substrate + substrate-ui (1 boundary line in `substrate_boundary.py:113`)
hard_rule_6_exception: >
  YES — one atomic move, one new file, 11 substrate importer repoints + 1 substrate-ui
  boundary repoint + the `substrate.session` layer addition. Same precedent as cards 495, 500,
  519, 522, 527. Delegate establishes the new top-level service package; subsequent cards
  land the rest of the service there.
---
```

## Context the builder reads first

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. `process/WORKING_AGREEMENT.md`.
4. `process/planning/2026-12-05-session-split-and-refactor-process-research/PAPER-2026-12-05-session-topology-service-split-r1.md` §Module organization + §Standard implementation.
5. `process/BLACKBOARD.md`'s 2026-12-05 entries and the sprint 527 built entry.

## Scope

Move `src/substrate/topologies/session/delegate.py` to `src/substrate/session/delegate.py`. The new `src/substrate/session/` package is created for the first time. Repoint 11 substrate importers and 1 substrate-ui boundary line. Add `substrate.session` to the main `layers` contract above `substrate.topologies`. Nothing else in Layout B's chain changes.

### Move (`git mv` — hard rule 12)

```
git mv src/substrate/topologies/session/delegate.py src/substrate/session/delegate.py
```

### New file `src/substrate/session/__init__.py`

Create. SPDX header + Copyright line. Docstring: "The session SERVICE — top-level package that drives runs of the session topology. r4:932-933 under Layout B places the service here, above `substrate.topologies` in the layer order, so a service file imports topology-side types downward. The session TOPOLOGY stays under `substrate/topologies/session/`. Today this package holds `delegate.py` only; subsequent sprints in the Layout B chain move registry, bundles, naming, templates, workspace, mcp_channel, application_registry, pair_coding_composite, and runs/ into here."

Then re-export delegate's public names so callers can read `from substrate.session import make_delegate, DelegateArgs, SESSION_ENDED_MID_DELEGATE, prefix_context_slice`:

```python
from .delegate import (
    DelegateArgs,
    SESSION_ENDED_MID_DELEGATE,
    make_delegate,
    prefix_context_slice,
)

__all__ = [
    "DelegateArgs",
    "SESSION_ENDED_MID_DELEGATE",
    "make_delegate",
    "prefix_context_slice",
]
```

### `src/substrate/session/delegate.py` import rewrites after the move

Its current imports (the file was at `substrate/topologies/session/delegate.py`, two levels down from substrate root; now at `substrate/session/delegate.py`, one level down):

| Current | After |
|---|---|
| `from ... import api` | `from substrate import api` (absolute — crosses to substrate root; two different depths pre/post move make the absolute form clearer) |
| `from ...kernel.errors import describe_error` | `from substrate.kernel.errors import describe_error` |
| `from substrate.tools import TOOL_NAME_DELEGATE, Tool, ToolContext` | unchanged (already absolute post-527) |
| `from .context_slice import extract_context_slice` | `from substrate.topologies.session.context_slice import extract_context_slice` (context_slice stays topology-side) |
| `from .registry import SessionEndedMidTurn, SessionManifest, SessionRegistry` | `from substrate.topologies.session.registry import SessionEndedMidTurn, SessionManifest, SessionRegistry` (registry moves later; still topology-side as of this card) |
| `from .vocabulary import DELEGATE_SLASH_SOURCE, turn_replies` | `from substrate.topologies.session.vocabulary import DELEGATE_SLASH_SOURCE, turn_replies` (vocabulary stays topology-side) |

Read the moved file top-to-bottom; apply the five rewrites above; leave every other import alone. Function-local imports inside the file get the same treatment.

### Repoint substrate importers of `substrate.topologies.session.delegate`

Eleven lines across `src/`, `tests/`, `scripts/`:

- `tests/tool_loop/test_realmodel_tool_spawn.py:38`
- `tests/tool_loop/test_tool_args_delegate_434.py:21,22`
- `tests/session/test_delegate_via_standing_session.py:38`
- `tests/session/test_delegate_per_call_context.py:22`
- `tests/session/test_delegate_reaches_an_ended_or_vanished_session.py:22`
- `tests/session/test_tools_on_the_pattern_339.py:17`
- `tests/session/test_delegate_per_call_child_session_name.py:19`
- `tests/session/test_delegate_schema_six_fields.py:31`
- `tests/session/test_delegate_session_child_333.py:20`
- `tests/session/test_realmodel_delegate_standing.py:53`
- `scripts/run_tool_agent.py:30`

Rewrites:

| Pattern | Rewrite |
|---|---|
| `from substrate.topologies.session.delegate import X` | `from substrate.session.delegate import X` |
| `from substrate.topologies.session import delegate as <alias>` | `from substrate.session import delegate as <alias>` |
| `from substrate.topologies.session import delegate` | `from substrate.session import delegate` |

Live-grep passes after the Worker's edits (each returns zero):

```
grep -rnE 'from +substrate\.topologies\.session\.delegate|from +substrate\.topologies\.session +import +delegate' src/ tests/ scripts/
grep -rnE 'from +[.]{1,5}session\.delegate' src/
```

(The second grep covers any relative-form import inside `src/` that reaches `topologies.session.delegate`; none should exist today but the pass is cheap.)

Live-grep any source file in `src/` that holds `substrate.topologies.session.delegate` as a string literal and update if the literal is a module path used for runtime import or path construction. Record fixtures and vocabulary data stay unchanged.

### `pyproject.toml` main layers contract update

Add `substrate.session` as a NEW layer ABOVE `substrate.topologies | substrate.reference`. Place it below `substrate.assay | substrate.conformance` and above the topologies layer. The contract becomes:

```toml
layers = [
  "substrate.cli",
  "substrate.app",
  "substrate.assay | substrate.conformance",
  "substrate.session",                                 # NEW — Layout B service package
  "substrate.topologies | substrate.reference",
  "substrate.tools",
  "substrate._daemon | substrate.models",
  "substrate.api",
  "substrate.projections | substrate.testing",
  "substrate.composition | substrate.termination | substrate.views",
  "substrate.kernel | substrate.home",
  "substrate.protocols",
  "substrate.types | substrate.language",
]
```

The main contract's `ignore_imports` stays unchanged (one entry: `substrate.api -> substrate.topologies.session.bundles`).

The intra-topologies contract stays unchanged (same two documented exceptions).

### `tests/substrate_ui_boundary_names.py` update

The boundary-pin file lists `(module_path, name)` tuples substrate-ui imports. The current `substrate_boundary.py:113-121` imports `make_delegate`, `SESSION_ENDED_MID_DELEGATE`, `DelegateArgs`, and `prefix_context_slice` from `substrate.topologies.session.delegate`. Update the four tuples to use `substrate.session.delegate` (or `substrate.session` if preferring the package root). Read the file first; match the file's own style for path form. Path count may change by ±1; name count is identical. Update any literal count assertion in `tests/test_substrate_ui_boundary_contract.py`.

### substrate-ui — `substrate_boundary.py` repoint

One block, lines 113-121:

```python
from substrate.topologies.session.delegate import (
    SESSION_ENDED_MID_DELEGATE,
    make_delegate,
    DelegateArgs,
    prefix_context_slice,
)
```

Becomes:

```python
from substrate.session.delegate import (
    SESSION_ENDED_MID_DELEGATE,
    make_delegate,
    DelegateArgs,
    prefix_context_slice,
)
```

Live-grep substrate-ui's Python for any other occurrence of `topologies.session.delegate` and repoint.

### Hand-author log entry

Append one line to `process/WORKING_AGREEMENT.md`'s Hand-author log naming sprint 528 as a hard-rule-6 exception, grounds: one atomic service-package creation + first file placement + 12 importer repoints + layer-contract addition. Partial state (file moved without contract) would allow an upward edge from topologies → session.

### DO NOT TOUCH

- `substrate-ui/build/python/lib/python3.14/site-packages/substrate/*` — installed snapshot.
- Any `web/vm/signals/*.json` — vocabulary data.
- Any `tests/golden/*/` fixture — binary data; records byte-identical.
- `substrate/tools/` — fully settled post-527.
- Any other file in `topologies/session/` except delegate.py — the rest moves in later Layout B cards.
- The intra-topologies contract — unrelated to this card.

## Invariant

After the Worker's changes:

- `test -f src/substrate/session/__init__.py && test -f src/substrate/session/delegate.py`.
- `test ! -e src/substrate/topologies/session/delegate.py`.
- `grep -rnE 'from +substrate\.topologies\.session\.delegate|from +substrate\.topologies\.session +import +delegate' src/ tests/ scripts/` returns NOTHING.
- `grep -nE 'topologies\.session\.delegate|topologies\.session +import +delegate' ../substrate-ui/substrate_boundary.py` returns NOTHING.
- `python -c "from substrate.session import make_delegate, DelegateArgs, SESSION_ENDED_MID_DELEGATE, prefix_context_slice; from substrate.session.delegate import make_delegate as md2; assert md2 is make_delegate; print('delegate at top-level session: ok')"` prints `delegate at top-level session: ok` and exits 0.
- `lint-imports` prints 3 kept, 0 broken, with `substrate.session` named as a layer in the main contract above `substrate.topologies | substrate.reference`.
- `tests/test_substrate_ui_boundary_contract.py` passes.
- Every file on disk under `tests/golden/*/` byte-identical to its pre-move state.

## Command exit codes (all 0, `PYTHONPATH="$PWD/src"`)

Substrate side (run from `worktrees/sprint-528-delegate-to-service/substrate`):

- `python -c "from substrate.session import make_delegate, DelegateArgs; from substrate.session.delegate import make_delegate as md2; assert md2 is make_delegate; print('ok')"`.
- `python -m pytest tests/session/ tests/tool_loop/ tests/test_substrate_ui_boundary_contract.py tests/record/test_golden_master_18_360.py -q`.
- `python -m pytest -m "not realmodel" -q` — 0 failures.
- `substrate conformance --no-perf` — 15 passed, 0 failed, 1 deferred, 1 skipped.
- `python -m mypy` — 0 errors.
- `lint-imports` — 3 kept, 0 broken.
- `ruff check .` and `ruff format --check .`.
- `scripts/ci_local.sh 3.14` returns 0.

Substrate-ui side (run from `worktrees/sprint-528-delegate-to-service/substrate-ui`, using `../substrate/.venv/bin/python`):

- `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q`.
- `ruff check .` and `ruff format --check .`.
- `npm run build`, `npm run test:unit`, `npm run test:py` per RUNBOOK commands 1-7.

## Done

`delegate.py` lives at `substrate.session.delegate`. The top-level `substrate/session/` package exists with one file and an `__init__.py` that re-exports delegate's public names. Every importer in both repos reaches the new path. The main contract names `substrate.session` as a layer above `substrate.topologies`. Both repos' suites green. Records byte-identical.

## Notes

- Commit substrate first with message `delegate: move to top-level substrate/session/ (sprint 528, Layout B step 2)`.
- Commit substrate-ui second with message `substrate: delegate moved to substrate/session/ (substrate-ui follow-on for sprint 528)`.
- No attribution footer on either commit. Do NOT push; the Supervisor pushes on grade.
- Your `idle_notification` is a HARD return. Commit each repo before returning; every gate exit 0 before returning; never report "running in background" and yield.
- If `lint-imports` flags a broken contract, STOP and name the broken edge in your report. Do not weaken the contract to pass.
- The `substrate/session/__init__.py` is a new file; Git will see it as created. `delegate.py` moves under `git mv`; Git tracks the rename.
- Watch for the pre-commit hook: `.venv` and `node_modules` may be absent in the worktree. If `node_modules` is missing for substrate-ui's hook, run `npm ci` in the worktree before committing.

## Supervisor report shape

One paragraph: both commit SHAs; the `delegate at top-level session: ok` one-liner; the four invariant greps (each: "empty"); the test tallies for both repos; `substrate.session` layer visible in `lint-imports` output or in the committed `pyproject.toml` diff; the boundary contract's path count after; any file touched beyond the card's list with its reason.
