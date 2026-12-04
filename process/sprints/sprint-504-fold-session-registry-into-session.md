# Sprint 504 — fold session_registry into session/ (stage 12, cycle break step 2)

```yaml
---
id: 504
status: closed
phase: substrate-refactor-record (sequence stage 12 — module organization, cycle break)
pass_kind: architecture
depends_on: [503]
plan: SEQUENCE :247; design r4:542 (application support moves into the layer that uses it); BLACKBOARD 2026-12-03 cycle-break order step 2
cross_repo: substrate + substrate-ui (one boundary line)
---
```

## scope

After card 503, `session_registry.py` imports no `tool_loop`/`runs` module (only `session.*` and stdlib — confirmed). It is session infrastructure, so it folds INTO `session/` (r4:542). This is the prerequisite for moving `delegate` into `session/` (next card): once `session_registry` is intra-`session`, `delegate` can import it without a cross-package `session→session_registry→session` cycle.

**Move (use `git mv`):**
- `src/substrate/topologies/session_registry.py` → `src/substrate/topologies/session/registry.py`.

**Fix its own imports** (it now sits inside `session/`): `from substrate.topologies.session.mcp_channel import McpChannels` and the `from .session.X import …` / `from substrate.topologies.session.X` lines become same-package (`from .mcp_channel import …`, `from .vocabulary import …`, `from . import UserMessage`, etc.). Read the file IN FULL and convert every `session.`-reaching import to an intra-package one.

**Repoint importers** — substrate side (~49 files mention it; the real importers fewer): `from ..session_registry import …` (from `topologies/tool_loop/`, `topologies/runs/`, etc.) → `from ..session.registry import …`; `from substrate.topologies.session_registry import …` → `from substrate.topologies.session.registry import …`; `substrate.topologies.session_registry` → `substrate.topologies.session.registry`. A monkeypatch target string in tests changes the same way.

**substrate-ui** — ONLY `substrate_boundary.py` (`:54` `from substrate.topologies import … session_registry`, `:103` `from substrate.topologies.session_registry import (…)`): change the path to `session.registry`. The ~206 other substrate-ui mentions are the signal-version JSON records under `web/vm/signals/` (DATA — a vocab string, NOT imports: DO NOT TOUCH) and tests using the NAME through the boundary (unaffected).

Load order: `session/__init__.py` does NOT import `session_registry` (verified — the one mention at `:471` is a docstring path), so folding `registry.py` into the package creates no circular module-load; `registry.py` loads after `__init__` when a caller imports `session.registry`, and the `session/__init__` symbols it needs (`UserMessage`, etc.) are defined by then. If a circular LOAD appears, STOP and report the exact import.

Byte-identical: pure relocation. The golden master MUST stay byte-identical, no record regenerated.

## prerequisites
- 503 (session_registry imports no runs/tool_loop; cause 4 done).

## context_files
Read each IN FULL:
- `../sdd-kit-3/AGENTS.md` (only).
- `process/planning/2026-12-03-refactor-stage12-module-org/BREAKDOWN-2026-12-03-stage12-cycle-break.md`.
- `src/substrate/topologies/session_registry.py` IN FULL (its session-reaching imports to convert).
- `src/substrate/topologies/session/__init__.py` (confirm it does not import the registry; the symbols the registry imports from it).
- `../substrate-ui/substrate_boundary.py` (`:54`, `:103`).

## signal contract
### Emits
No new tag. Every committed record byte-identical.
### Invariants
- `session_registry.py` is gone from `topologies/`; `topologies/session/registry.py` holds it; nothing imports it at the old path.
- Its session imports are intra-package; `lint-imports` passes (2 kept, 0 broken) in both repos.
- Every record byte-identical.

## artifact contract
### Files modified
- `git mv` the module into `session/registry.py`; its own imports; the substrate importers; `../substrate-ui/substrate_boundary.py`.
### Content assertions
- `test -f src/substrate/topologies/session/registry.py && test ! -e src/substrate/topologies/session_registry.py`.
- `grep -rnE 'topologies\.session_registry|from \.\.session_registry|from \.session_registry' src/substrate` finds nothing (all point at `session.registry`).
- `grep -nE 'session\.registry' ../substrate-ui/substrate_boundary.py` finds the two repointed imports.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` 0, byte-identical, no record regenerated.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `.venv/bin/substrate conformance --no-perf` 0 failed.
- substrate-ui: `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` 0.
- `mypy` clean; `lint-imports` 2 kept 0 broken; the substrate-ui import-boundary test passes; `ruff check`/`ruff format --check` clean.

## observation contract
- The golden master is byte-identical (pure relocation). A substrate-ui session run through the daemon still registers, ends, and cleans up; conformance passes.

## done criteria
`session_registry` lives at `topologies/session/registry.py`; its session imports are intra-package; every importer (substrate + the one substrate-ui boundary line) points at the new path; the old module is gone; the golden master, conformance, both suites, mypy, ruff and both import contracts green.

## notes
Pure relocation. The signal-version JSON under `web/vm/signals/` mention the string `session_registry` as vocab DATA — NEVER edit them. Do NOT move `delegate` here (next card). Do NOT fold any other topologies module. If a circular module-load appears when `registry.py` sits in the package, STOP and report the import (it would mean `session/__init__` reaches the registry at load, which the grounding says it does not).

## self-review checklist
- [ ] `session/registry.py` present, old `session_registry.py` gone; its session imports intra-package.
- [ ] substrate importers + the one substrate-ui boundary line repointed; the signal JSON untouched.
- [ ] Golden master byte-identical (no regen); conformance + both suites + mypy + both import contracts + ruff green.
```
