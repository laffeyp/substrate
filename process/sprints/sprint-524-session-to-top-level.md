# Sprint 524 — lift `topologies/session/` to top-level `substrate/session/` (stage 12, r4 target layout)

```yaml
---
id: 524
status: pending
phase: substrate-refactor-record (sequence stage 12 — module organization, r4 target layout)
pass_kind: architecture
depends_on: [523]
plan: SEQUENCE :247 ("Non-topologies leave `topologies/`"); design r4 §"Standard implementation" package layout places `session/` at top-level peer to `topologies/`; design r4 §"Contents of topologies/" ("session is not a topology")
cross_repo: substrate + substrate-ui (46 boundary pin tuples + 3 boundary import lines + possibly server.py attribute reads)
hard_rule_6_exception: YES — one atomic package lift; 250+ importers across both repos repoint at once; pyproject.toml main and intra-topologies contracts update together. Same precedent as cards 495, 500, 512, 513, 516, 519, 520, 521, 522.
---
```

## Context the builder reads first

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. `process/WORKING_AGREEMENT.md`.

## Scope

Design r4 §"Standard implementation" package layout places `session/` at the top level of `substrate/`, peer to `topologies/`, `kernel/`, `cli/`, etc. Today `session/` lives under `topologies/session/`. This card lifts it.

**Move (`git mv`):**
- `git mv src/substrate/topologies/session src/substrate/session`.

**Convert the moved package's own imports.** Every `from ...<name>` that crossed up through `topologies/` now crosses up one less level:
- `from ...api` → `from ..api` (was 3 levels up to substrate root; now 2).
- `from ...kernel.X` → `from ..kernel.X`.
- `from ...declaration` → `from ..declaration`.
- `from ..tool_loop.X` → `from ..topologies.tool_loop.X` (crosses to topologies peer).
- `from ..` (relative to topologies) → `from .` or absolute, depending on target.
- Live-grep after the move: `grep -rnE 'from \.{2,5}' src/substrate/session/` — every multi-dot import's depth gets recomputed against the new location.

**Repoint external importers** — 250+ sites:
- `substrate.topologies.session.X` → `substrate.session.X` everywhere.
- `from substrate.topologies.session import X` → `from substrate.session import X`.
- Relative-form importers (inside `src/substrate/`): `from .topologies.session.X` → `from .session.X`.
- Live-grep both repos and repoint every match.

**Update `pyproject.toml`:**

1. Main `layers` contract: add `substrate.session` as a new layer. Place it in the layer that includes `substrate.topologies` and `substrate.reference`:
   - Current line `"substrate.topologies | substrate.reference"` → `"substrate.session | substrate.topologies | substrate.reference"`. (session is peer to topologies — same layer; `|` means independent siblings.)
2. Main `cli` forbidden_modules: add `"substrate.session"` to the list.
3. Main `ignore_imports`: `"substrate.api -> substrate.topologies.session.bundles"` → `"substrate.api -> substrate.session.bundles"`.
4. Intra-topologies `layers` contract: remove `session` from the layer list. It becomes:
   ```toml
   layers = [
     "applications",
     "tool_loop",
   ]
   ```
   The contract name changes to `"topologies: tool_loop (applications on top)"`.
5. Intra-topologies `ignore_imports`: the two `substrate_tools -> session.registry` and `-> bundled` entries change:
   - `substrate.topologies.tool_loop.substrate_tools -> substrate.topologies.session.registry` → `substrate.topologies.tool_loop.substrate_tools -> substrate.session.registry`.
   - `substrate.topologies.tool_loop.substrate_tools -> substrate.topologies.bundled` STAYS (bundled is still under topologies).
   - `substrate.api -> substrate.topologies.session.bundles` → `substrate.api -> substrate.session.bundles` (same as main contract).

**Update `tests/substrate_ui_boundary_names.py`:**
- Every tuple `("substrate.topologies.session.X", "Y")` → `("substrate.session.X", "Y")`. 46 lines.
- The one tuple `("substrate.topologies.session", "X")` → `("substrate.session", "X")` for each session re-export.
- `tests/test_substrate_ui_boundary_contract.py`'s count assertions: name count stays 103 (names don't change); path count changes. Count `substrate.topologies.session.X` paths before, replace with `substrate.session.X` — the path set is one-for-one identical. The path count stays 31.

**substrate-ui — `../substrate-ui/substrate_boundary.py`:**
- Live-grep every `substrate.topologies.session.X` and repoint to `substrate.session.X`. Multiple lines.

**DO NOT TOUCH:**
- `topologies/` other than its `session` subdirectory — `applications/`, `_shared/`, `tool_loop/`, etc. stay.
- `substrate-ui/build/python/lib/python3.14/site-packages/substrate/*` — installed snapshot.
- `web/vm/signals/*.json` on substrate-ui — vocabulary data, not imports.
- Any record fixture under `tests/golden/*/` — binary data.

**Append one line to `process/WORKING_AGREEMENT.md`'s Hand-author log.**

## Invariant

After your changes:
- `test -d src/substrate/session && test ! -e src/substrate/topologies/session`.
- `grep -rnE 'substrate\.topologies\.session|from \.\.?\.topologies\.session' src/ tests/ scripts/ ../substrate-ui/substrate_boundary.py` returns nothing.
- `lint-imports` passes with 3 kept, 0 broken. The intra-topologies contract has 2 layers (`applications`, `tool_loop`) and renames itself accordingly. The main contract names `substrate.session` as a layer.
- `tests/test_substrate_ui_boundary_contract.py` passes with 103/31 unchanged.
- Every record on disk byte-identical.

## Command exit codes (all 0, `PYTHONPATH="$PWD/src"`)

Substrate side:
- `python -c "import substrate.session; print(dir(substrate.session)[:5])"` prints a non-empty list (sanity check the package imports).
- `python -m pytest tests/session/ tests/test_substrate_ui_boundary_contract.py tests/record/test_golden_master_18_360.py -q`.
- `python -m pytest -m "not realmodel" -q`.
- `substrate conformance --no-perf`.
- `python -m mypy`.
- `lint-imports` — 3 kept, 0 broken.
- `ruff check .` and `ruff format --check .`.

Substrate-ui side (paired worktree):
- `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q`.

## Done

`session` lives at `substrate/session/`; every importer in both repos reaches it there; the main layers contract names `substrate.session`; the intra-topologies contract has 2 layers; the boundary pin set's 46 tuples point at the new path; both repos' suites green.

## Notes

- Commit substrate first with `session: lift the session package to top-level substrate/session/ (sprint 524, r4 target layout)`. Commit substrate-ui second with `substrate: session lifted to top-level (substrate-ui follow-on for sprint 524)`. No attribution footer. Do NOT push.
- Your `idle_notification` is a HARD return. Commit each repo before returning; every gate exit 0 before returning; never report "running in background" and yield.
- If `lint-imports` flags a broken contract, STOP and name the broken edge.
- The lazy `__getattr__` in `substrate.api` already points at `substrate.topologies.session.bundles`; update it to `substrate.session.bundles`.

## Supervisor report shape

One paragraph: both commit SHAs; the invariant greps; boundary contract 103/31 unchanged; `substrate.session` layer present in `lint-imports` output; the gate tally for both repos; any file touched beyond the card's list with its reason.
