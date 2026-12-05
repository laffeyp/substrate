# Sprint 518 — move `applications/`'s opener and TOML parser into `session/` (stage 12, Contents of topologies/, 5 of 5)

```yaml
---
id: 518
status: pending
phase: substrate-refactor-record (sequence stage 12 — module organization, Contents of topologies/)
pass_kind: architecture
depends_on: [517]
plan: SEQUENCE :247; design r4 §"Contents of `topologies/`" ("The folder stays and holds the three topologies; the opener and the parser move to `session/`")
cross_repo: substrate + substrate-ui (`substrate_boundary.py:59,60` imports both; `tests/substrate_ui_boundary_names.py:71,72,73` pins three tuples)
---
```

## Context the builder reads first

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. `process/WORKING_AGREEMENT.md`.

## Scope

Design r4 §"Contents of topologies/" names `applications/` as a folder that stays with its three topologies (`best_of_n_verified.py`, `fanout_review.py`, `research_sweep.py`) but whose **opener** (`pair_coding_composite.py`, 117 lines — opens two related sessions) and **TOML parser** (`registry.py`, 254 lines — `ApplicationSpec`, `SlotKind`, `load_manifests`, `spec_to_wire` for the `<name>.manifest.toml` files) belong in `session/`.

**Moves (`git mv`):**
- `git mv src/substrate/topologies/applications/pair_coding_composite.py src/substrate/topologies/session/pair_coding_composite.py`.
- `git mv src/substrate/topologies/applications/registry.py src/substrate/topologies/session/application_registry.py` (renamed to avoid collision with `session/registry.py` which holds the `SessionRegistry` — read `session/registry.py` to confirm the existing filename is `registry.py` for sessions, not for applications).

**Convert each moved file's own imports.** Each file previously at `topologies/applications/*.py` imported `from ..session.registry import …` or similar. After the move to `topologies/session/*.py`:
- `..session.registry` → `.registry` (intra-package).
- `..api` → `...api`.
- `..adapters` stays the same depth (both paths cross the same number of levels — verify by reading).
- Read every moved file IN FULL and recompute each import's correct depth from the new location.

**Repoint importers in substrate:**
- `tests/test_application_registry_223.py:17`, `tests/test_shipped_manifests_224.py:18`, `tests/test_substrate_tools_list_228.py:59` — each `from substrate.topologies.applications.registry import …` → `from substrate.topologies.session.application_registry import …`.
- `applications/__init__.py` — live-grep it. If it imports `pair_coding_composite` or `registry`, repoint the lines. Likely no change if it only exports the three topologies' names (`__init__.py` content: read it in full).
- `src/substrate/app.py`, `src/substrate/cli.py`, any daemon-side substrate file — live-grep for `applications.registry` and `applications.pair_coding_composite` and repoint each.

**Update `tests/substrate_ui_boundary_names.py`:**
- Line 71 `("substrate.topologies.applications.pair_coding_composite", "pair_coding_application")` → `("substrate.topologies.session.pair_coding_composite", "pair_coding_application")`.
- Line 72 `("substrate.topologies.applications.registry", "load_manifests")` → `("substrate.topologies.session.application_registry", "load_manifests")`.
- Line 73 `("substrate.topologies.applications.registry", "spec_to_wire")` → `("substrate.topologies.session.application_registry", "spec_to_wire")`.
- Path count: was 31. Let me reason — `substrate.topologies.applications.registry` had 2 entries (lines 72, 73); after the move those become `substrate.topologies.session.application_registry` (2 entries, new path). `substrate.topologies.applications.pair_coding_composite` had 1 entry (line 71); after the move becomes `substrate.topologies.session.pair_coding_composite` (new path). Two paths disappear from the list (`applications.registry`, `applications.pair_coding_composite`), two new paths appear (`session.application_registry`, `session.pair_coding_composite`). Path count stays at 31. Name count stays at 103.
- Confirm the `test_substrate_ui_boundary_contract.py` count assertions (`len(BOUNDARY_NAMES) == 103`, path count `== 31`) stay unchanged.

**substrate-ui side — `../substrate-ui/substrate_boundary.py`:**
- Line 59 `from substrate.topologies.applications.pair_coding_composite import pair_coding_application` → `from substrate.topologies.session.pair_coding_composite import pair_coding_application`.
- Line 60 `from substrate.topologies.applications.registry import load_manifests, spec_to_wire` → `from substrate.topologies.session.application_registry import load_manifests, spec_to_wire`.
- `substrate_boundary.py`'s `__all__` entries stay unchanged (the symbols' names don't change, just their source paths).

**DO NOT TOUCH:**
- `applications/best_of_n_verified.py`, `fanout_review.py`, `research_sweep.py`, `pair_coding_composite.bundle`, `.manifest.toml` files — all stay in `applications/`.
- The three topology functions' source — this card moves only the opener and the parser.
- `web/vm/signals/*.json` on substrate-ui side.
- `../substrate-ui/build/python/lib/python3.14/site-packages/substrate/*` — installed snapshot, regenerated by `fetch-python-runtime.sh`.

## Invariant

After your changes:
- `test -f src/substrate/topologies/session/pair_coding_composite.py && test -f src/substrate/topologies/session/application_registry.py`.
- `test ! -e src/substrate/topologies/applications/pair_coding_composite.py && test ! -e src/substrate/topologies/applications/registry.py`.
- `grep -rnE 'from \.\.?applications\.(registry|pair_coding_composite)|from substrate\.topologies\.applications\.(registry|pair_coding_composite)' src/ tests/ scripts/ ../substrate-ui/substrate_boundary.py` returns nothing.
- `lint-imports` passes with `Contracts: 3 kept, 0 broken.`.
- `tests/test_substrate_ui_boundary_contract.py` passes with its `== 103` and `== 31` count assertions unchanged.
- Every record on disk byte-identical.

## Command exit codes (all 0, set `PYTHONPATH="$PWD/src"` on substrate-side Python commands)

Substrate side:
- `python -m pytest tests/test_application_registry_223.py tests/test_shipped_manifests_224.py tests/test_substrate_tools_list_228.py tests/test_substrate_ui_boundary_contract.py tests/test_golden_master_18_360.py -q`.
- `python -m pytest -m "not realmodel" -q`.
- `substrate conformance --no-perf`.
- `python -m mypy`.
- `lint-imports` — 3 kept, 0 broken.
- `ruff check .` and `ruff format --check .`.

Substrate-ui side (from `../substrate-ui` worktree):
- `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` — 0 failures.

## Done

Opener + parser live in `session/`; the three topologies remain in `applications/`; every importer in both repos reaches the new paths; boundary pin list is updated with the new paths and preserves the 103/31 counts; all gates green.

## Notes

- Commit substrate first with `session: move applications opener (pair_coding_composite) and TOML parser (application_registry) into session/ (sprint 518, Contents of topologies/)`. Commit substrate-ui second with `substrate: opener + application_registry moved into session/ (substrate-ui follow-on for sprint 518)`. No attribution footer. Do NOT push.
- Your `idle_notification` is a HARD return. Commit before returning; every gate exit 0 before returning; never report "running in background" and yield.
- Rename `registry.py` → `application_registry.py` on the move (card 518's chosen name) so it does not collide with the existing `session/registry.py` (SessionRegistry). Confirm that `session/registry.py` exists before you start.

## Supervisor report shape

One paragraph: both commit SHAs; the invariant greps (empty for the old paths); `tests/test_substrate_ui_boundary_contract.py` passing with 103/31 unchanged; the gate tally; any file touched beyond the card's list, with the reason.
