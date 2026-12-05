# Sprint 519 — move `bundles`, `naming`, `templates/` into `session/` (stage 12, package-root cleanup, part 1)

```yaml
---
id: 519
status: pending
phase: substrate-refactor-record (sequence stage 12 — module organization, package root)
pass_kind: architecture
depends_on: [518]
plan: SEQUENCE :247 ("Root modules move to their layers"); design r4 §"Package root" ("`bundles`, `naming` and `templates` into `session/`")
cross_repo: substrate only (grep confirms no substrate-ui boundary pin references these three root modules)
hard_rule_6_exception: YES — three file-group moves land together with the pyproject.toml layers-contract update. The contract and the file paths cannot be half-migrated; same precedent as cards 495, 500, 512, 513, 516.
---
```

## Context the builder reads first

1. `../sdd-kit-3/AGENTS.md` IN FULL.
2. This sprint card IN FULL.
3. `process/WORKING_AGREEMENT.md`.

## Scope

Design r4 §"Package root" places `bundles`, `naming` and `templates/` inside `session/`, because the session is the sole consumer of their shape (bundle loader, name-check helper, template interpolator). Moving them out of the root removes three top-level entries from the main layers contract.

**Moves (`git mv`):**
- `git mv src/substrate/bundles.py src/substrate/topologies/session/bundles.py`.
- `git mv src/substrate/naming.py src/substrate/topologies/session/naming.py`.
- `git mv src/substrate/templates src/substrate/topologies/session/templates` (the whole directory).

**Adjust the moved files' own imports.** Read each moved file IN FULL and recompute depths. Example:
- `session/bundles.py` imports `from .naming import check_path_component` — stays intra-package (same `session/` directory).
- `session/bundles.py` imports `from .home import substrate_home` (function-local, line 67 at HEAD) — becomes `from ....home import substrate_home` (crosses up session → topologies → substrate root).
- Any `from .api import …` in the moved files crosses up two more levels.

Verify every adjusted import by reading the file end to end.

**Repoint external importers** (live-grep authoritative):

- `src/substrate/api.py:24` — `from .bundles import BundleError, BundleNotFoundError, list_bundles, load_bundle` → `from .topologies.session.bundles import BundleError, BundleNotFoundError, list_bundles, load_bundle`.
- `src/substrate/app.py:21-22` — `from .templates.interpolate import …` → `from .topologies.session.templates.interpolate import …`.
- `src/substrate/topologies/session/registry.py:874` — function-local `from substrate.bundles import load_bundle` → `from .bundles import load_bundle` (intra-package now). KEEP function-local.
- Tests touching `substrate.bundles`: `test_all_wizard_templates_232b.py:94`, `test_prompt_fragment_bundle.py:26`, `test_memory_276.py:75`, `test_model_classes_278.py:12`, `test_session_open_fragments_265.py:21`, `test_shipped_bundles_231.py:9`, `test_bundles_list.py:9`, `test_bundles_229.py:14`. Each `from substrate.bundles import …` → `from substrate.topologies.session.bundles import …`.
- Tests touching `substrate.templates`: `test_all_wizard_templates_232b.py:17,30`, `test_mad_lib_wizard_232.py:17`. Each `from substrate.templates.X import …` → `from substrate.topologies.session.templates.X import …`.
- Live-grep `grep -rnE 'from substrate\.(bundles|naming|templates)\b|from substrate import.*\b(bundles|naming|templates)\b' src/ tests/ scripts/` and repoint every match the list above misses.

**Update `pyproject.toml`'s main layers contract:**

- In the `cli forbidden_modules` list (around line 189–194): remove `"substrate.bundles"` and `"substrate.naming"`. `substrate.home` stays (home.py did not move — see r4's "`home.py` stops being needed when `bundles` moves" is NOT acted on this card; home.py stays for now).
- In the `layers` list (around line 203–214): remove `substrate.bundles` from the `"substrate.bundles | substrate.projections | substrate.testing"` line; it becomes `"substrate.projections | substrate.testing"`. Remove `substrate.naming` from the `"substrate.kernel | substrate.naming | substrate.home"` line; it becomes `"substrate.kernel | substrate.home"`. `substrate.templates` is not in the layers list; no change needed there.

**Append one line to `process/WORKING_AGREEMENT.md`'s Hand-author log** naming this card as a hard-rule-6 atomic exception. Match the format of existing entries.

**DO NOT TOUCH:**
- `src/substrate/home.py` — r4 says home.py's reason to exist goes away, but moving it needs api.py to be reshaped first. Stays in place.
- `src/substrate/_daemon.py`, `src/substrate/interpreter.py` — slated for `cli/` once `cli.py` is repackaged; not this card.
- `src/substrate/adapters/` (would become `models/` per r4) — large rename, not this card.
- The `substrate_ui_boundary_names.py` list — grep confirms no entry references `substrate.bundles`, `substrate.naming`, or `substrate.templates`.

## Invariant

After your changes:
- `test -f src/substrate/topologies/session/bundles.py && test -f src/substrate/topologies/session/naming.py && test -d src/substrate/topologies/session/templates`.
- `test ! -e src/substrate/bundles.py && test ! -e src/substrate/naming.py && test ! -e src/substrate/templates`.
- `grep -rnE 'from \.(bundles|naming|templates)\b|from substrate\.(bundles|naming|templates)\b' src/ tests/ scripts/` returns nothing. (The three names should resolve only through `substrate.topologies.session.*` now.)
- `lint-imports` passes with all three contracts kept, 0 broken. The main layers contract no longer names `substrate.bundles` or `substrate.naming`.
- Every record on disk byte-identical.

## Command exit codes (all 0, `PYTHONPATH="$PWD/src"`)

- `python -m pytest tests/test_bundles_229.py tests/test_bundles_list.py tests/test_shipped_bundles_231.py tests/test_prompt_fragment_bundle.py tests/test_memory_276.py tests/test_model_classes_278.py tests/test_session_open_fragments_265.py tests/test_all_wizard_templates_232b.py tests/test_mad_lib_wizard_232.py tests/test_golden_master_18_360.py -q`.
- `python -m pytest -m "not realmodel" -q` — 0 failures.
- `substrate conformance --no-perf` — 15/0/1/1.
- `python -m mypy` — 0 errors.
- `lint-imports` — 3 kept, 0 broken.
- `ruff check .` and `ruff format --check .`.

## Done

`bundles`, `naming`, `templates` live under `session/`; `api.py` and `app.py` re-exports reach them at the new paths; the main layers contract no longer names the moved units; hand-author log records the atomic exception; gates green.

## Notes

- Commit exactly once with message `session: move bundles.py, naming.py, templates/ into topologies/session/ (sprint 519, package-root cleanup)`. No attribution footer. Do NOT push.
- Your `idle_notification` is a HARD return. Commit before returning; every gate exit 0 before returning; never report "running in background" and yield.
- If `lint-imports` flags a broken contract, STOP and name the broken edge — do not weaken the contract.

## Supervisor report shape

One paragraph: commit SHA; the invariant greps; gates tally; any file touched beyond the card's list.
