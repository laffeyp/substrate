# Sprint 525 — carve `substrate/tools/` out of `topologies/tool_loop/` (stage 12, r4 target layout)

```yaml
---
id: 525
status: deferred (will re-plan after sprint 526 fixes sprint 524's session-topology misclassification; this card's path references to `substrate.session.*` need rewriting against the post-526 layout)
phase: substrate-refactor-record (sequence stage 12 — module organization, r4 target layout)
pass_kind: architecture
depends_on: [524]
plan: SEQUENCE :247 ("Non-topologies leave `topologies/`"); design r4 §"Standard implementation" package layout places `tools/` at top-level ("Tool[Args], ToolContext, the tool suite, one Struct per tool"); current state has Tool + ToolContext + arg Structs + default implementations in `topologies/tool_loop/tools.py` and TaskTable in `topologies/tool_loop/background.py`
cross_repo: substrate + substrate-ui (substrate_boundary.py imports Tool / TaskTable; boundary_names pins the tuples)
hard_rule_6_exception: YES — atomic package carve-out, two files move, ~66+ importers repoint, main layers contract gains `substrate.tools` layer.
---
```

## Context the builder reads first

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. `process/WORKING_AGREEMENT.md`.

## Scope

Create a top-level `substrate/tools/` package holding the Tool abstraction (the generic `Tool`, `ToolContext`, per-tool arg Structs, and the default tool implementations) + the background-task table. The tool-loop Topology and its wire Structs (`ToolCall`, `ToolResult`, `FinalAnswer`, `ToolProgress`), the agency scorer, and the session-reaching `substrate_tools.py` stay under `topologies/tool_loop/`.

**Moves (`git mv`):**
- `git mv src/substrate/topologies/tool_loop/tools.py src/substrate/tools/tools.py`. (Create the `src/substrate/tools/` directory; add `__init__.py` that re-exports from `tools.py` so the current import surface `from substrate.tools import Tool, ToolContext, …` resolves.)
- `git mv src/substrate/topologies/tool_loop/background.py src/substrate/tools/background.py`.

**`src/substrate/tools/__init__.py`** (new file) carries the SPDX header plus:

```python
"""The tool abstraction a tool-using topology uses: Tool, ToolContext, per-tool arg Structs, the
default implementations (read_file, grep, glob, bash, edit_file, …), the suite builders, and the
background-task table. Design r4 §"Standard implementation" places this at the top level of
`substrate/` because any topology — the tool_loop, a session, an application — uses the same
abstraction. tool_loop stays under `topologies/` and holds the LOOP TOPOLOGY plus its wire
Structs (ToolCall, ToolResult, FinalAnswer, ToolProgress)."""

from .tools import (  # the full public re-export; copy its __all__ list verbatim
    # read tools.py's __all__ and list every name here in the same order
)
from .background import (
    # read background.py's __all__ (TaskTable, TaskStatus, background_notice? — read the file)
)

__all__ = [
    # list concatenating both modules' names, deduplicated
]
```

Read both moved files in full and populate `__all__` honestly. If background.py defines helpers that the suite builders in tools.py need, keep the cross-import inside the package.

**Convert the moved files' own imports.** Each file was at `src/substrate/topologies/tool_loop/*.py` and is now at `src/substrate/tools/*.py`. Depth adjustments:
- `from ... import api` (3 up from tool_loop/, hit substrate root) → `from .. import api` (2 up from tools/, hit substrate root).
- `from ...kernel.X` → `from ..kernel.X`.
- `from ...declaration` → `from ..declaration`.
- `from .. import kinds` (relative to tool_loop) → `from ..topologies.tool_loop import kinds` (crossing to the retained tool_loop).
- If `tools.py` imported any session or session.vocabulary name, it crosses to `..session.X` (session at top level now, 2 up from tools).

Read each moved file top-to-bottom and recompute every multi-dot import against the new location.

**Repoint external importers** — ~66 for tool_loop.tools, however many for tool_loop.background:

- `from substrate.topologies.tool_loop.tools import X` → `from substrate.tools import X` (prefer the package root for public names; use the submodule only where the name is not re-exported).
- `from substrate.topologies.tool_loop.background import X` → `from substrate.tools.background import X`.
- Relative-form: `from ..tool_loop.tools import X` (from inside `topologies/*/`) → `from ...tools import X`.
- Relative-form from session: `from ..tool_loop.tools import X` → `from ..tools import X` (session at top level, up to substrate).
- Live-grep both repos:
  - `grep -rnE 'from .{1,5}tool_loop\.tools|from substrate\.topologies\.tool_loop\.tools|from substrate\.topologies\.tool_loop import.*tools\b' src/ tests/ scripts/ ../substrate-ui/`
  - Same for `background`.

**`topologies/tool_loop/__init__.py`** — this was the shim exporting Tool and TaskTable too. Live-grep and repoint it:
- `from .tools import …` → `from ...tools import …` (reach up to substrate root then into tools; or simpler: `from substrate.tools import …`).
- `from .background import …` → same pattern.
- The tool_loop package's own `__all__` preserves every name it re-exported, so callers using `from substrate.topologies.tool_loop import Tool` continue to work.

**Update `pyproject.toml`:**

- Main `layers` contract: add `substrate.tools` as a layer between the current `substrate.api` and the `substrate.projections | substrate.testing` line — OR peer with `substrate.topologies`. Reasonable placement: `substrate.tools` BELOW `substrate.topologies` (both session and tool_loop depend on tools; tools depends on neither). Put it in its own line: after `substrate.topologies | substrate.reference`, add `"substrate.tools"`.
- Main `cli` forbidden_modules: add `"substrate.tools"`.
- Intra-topologies contract: the lazy api → session.bundles ignore stays. The substrate_tools → session.registry ignore stays (substrate_tools stays in tool_loop). The substrate_tools → topologies.bundled ignore stays. No new ignores needed from this card.

**Update `tests/substrate_ui_boundary_names.py`:**
- Every `("substrate.topologies.tool_loop.tools", "Y")` → `("substrate.tools", "Y")` (prefer the package root).
- Every `("substrate.topologies.tool_loop.background", "Y")` → `("substrate.tools.background", "Y")`.
- Path count: `substrate.topologies.tool_loop.tools` goes away, `substrate.tools` appears. `substrate.topologies.tool_loop.background` goes, `substrate.tools.background` appears. Net path count stays 31. Name count stays 103.

**substrate-ui — `../substrate-ui/substrate_boundary.py`:**
- Live-grep for `substrate.topologies.tool_loop.tools` and `substrate.topologies.tool_loop.background` and repoint.

**DO NOT TOUCH:**
- `topologies/tool_loop/__init__.py`'s Struct definitions (ToolCall, ToolResult, FinalAnswer, ToolProgress) — these are wire vocabulary of the loop topology; stay put.
- `topologies/tool_loop/substrate_tools.py` — depends on session state; stays as a session-bound tool implementation under the topology.
- `topologies/tool_loop/agency.py`, `topologies/tool_loop/kinds.py` — stay.
- The `substrate.api` lazy `__getattr__` for bundles — unrelated.

**Append one line to `process/WORKING_AGREEMENT.md`'s Hand-author log.**

## Invariant

After your changes:
- `test -d src/substrate/tools && test -f src/substrate/tools/__init__.py && test -f src/substrate/tools/tools.py && test -f src/substrate/tools/background.py`.
- `test ! -e src/substrate/topologies/tool_loop/tools.py && test ! -e src/substrate/topologies/tool_loop/background.py`.
- `grep -rnE 'tool_loop\.tools|tool_loop\.background' src/ tests/ scripts/ ../substrate-ui/substrate_boundary.py` returns nothing (the one `tool_loop.__init__` re-export line is inside the package and does not match these patterns because it uses relative dots).
- `python -c "from substrate.tools import Tool, ToolContext; from substrate.tools.background import TaskTable; print('tools ok')"` prints `tools ok`.
- `lint-imports` passes with 3 kept, 0 broken. The main contract includes a `substrate.tools` layer.
- `tests/test_substrate_ui_boundary_contract.py` passes with 103/31 unchanged.
- Every record on disk byte-identical.

## Command exit codes (all 0, `PYTHONPATH="$PWD/src"`)

Substrate side:
- `python -c "from substrate.tools import Tool, ToolContext; from substrate.tools.background import TaskTable; print('tools ok')"`.
- `python -m pytest tests/tool_loop/ tests/test_substrate_ui_boundary_contract.py tests/record/test_golden_master_18_360.py -q`.
- `python -m pytest -m "not realmodel" -q`.
- `substrate conformance --no-perf`.
- `python -m mypy`.
- `lint-imports` — 3 kept, 0 broken.
- `ruff check .` and `ruff format --check .`.

Substrate-ui side (paired worktree):
- `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q`.

## Done

`Tool`, `ToolContext`, the arg Structs, the default implementations, and `TaskTable` live at `substrate.tools`; the loop topology stays at `topologies.tool_loop`; every importer in both repos reaches the new path; all three import contracts kept; both suites green.

## Notes

- Commit substrate first with `tools: carve Tool/ToolContext/TaskTable out of tool_loop into substrate/tools/ (sprint 525, r4 target layout)`. Commit substrate-ui second with `substrate: tools package carved out of tool_loop (substrate-ui follow-on for sprint 525)`. No attribution footer. Do NOT push.
- Your `idle_notification` is a HARD return. Commit each repo before returning; every gate exit 0 before returning; never report "running in background" and yield.
- If `lint-imports` flags a broken contract, STOP and name the broken edge.

## Supervisor report shape

One paragraph: both commit SHAs; invariant greps; `tools ok` one-liner; the gate tally for both repos; `substrate.tools` layer visible in `lint-imports` KEPT line (if it prints layer names) or in `pyproject.toml`; any file beyond the card's list.
