# Sprint 499 — move constants.py and errors.py into the kernel (stage 12, Mikado leaf 1)

```yaml
---
id: 499
status: pending
phase: substrate-refactor-record (sequence stage 12 — module organization)
pass_kind: architecture
depends_on: [495]
plan: SEQUENCE :247 ("errors.py and constants.py move into the kernel"); BREAKDOWN-2026-12-03-stage12-module-organization.md (Mikado leaf 1)
---
```

## scope

Stage 12's first Mikado move — the two leaf root modules into the kernel. Both import only stdlib (`constants.py` imports `from enum import StrEnum` and nothing else; `errors.py` imports no substrate module), so moving them into `kernel/` is a pure import-path change with no cycle: the kernel is the lowest layer, and a module that imports only stdlib sits at the bottom of it.

- Move `src/substrate/constants.py` → `src/substrate/kernel/constants.py` (`git mv`).
- Move `src/substrate/errors.py` → `src/substrate/kernel/errors.py` (`git mv`).
- Update EVERY importer's path. `constants.py` has ~25 importers, `errors.py` ~24 (`grep -rln 'constants import\|errors import\|substrate.constants\|substrate.errors' src/substrate scripts tests`). A file importing both is edited once. Inside the kernel the import becomes `from .constants import …` / `from .errors import …`; above the kernel it becomes `from .kernel.constants import …` (depth per the importer).
- If `api.py`/`app.py` re-export any name from `constants`/`errors`, change only the re-export's SOURCE path; the public name stays.
- If the import-linter config (`pyproject.toml` / `.importlinter` / `setup.cfg`) names `substrate.constants` or `substrate.errors` as a layer/module, update it to the kernel path. The 2 kept contracts must still pass.

FIRST verify each module is a true leaf (read both IN FULL; confirm neither imports a substrate module that would make the kernel import upward). If either imports a non-kernel substrate module, STOP and report — the move is not a leaf and needs a prerequisite.

Byte-identical: this is pure relocation — no symbol renamed, no behaviour changed. Every record is unchanged; the golden master MUST stay byte-identical, no record regenerated.

## prerequisites
- 495 (builder gone; module shapes final).

## context_files
Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md` — stage 12 (`:243-251`).
- `process/planning/2026-12-03-refactor-stage12-module-org/BREAKDOWN-2026-12-03-stage12-module-organization.md` — the Mikado order; this is leaf 1.
- `src/substrate/constants.py` and `src/substrate/errors.py` IN FULL.
- The import-linter config (`pyproject.toml` `[tool.importlinter]` or `.importlinter`).

## signal contract
### Emits
No new tag. Every committed record byte-identical.
### Invariants
- `constants.py` and `errors.py` live under `src/substrate/kernel/`; no module imports them from the old root path.
- The 2 import-linter contracts pass; no new layering violation.
- Every record byte-identical.

## artifact contract
### Files modified
- `git mv` of the two modules into `kernel/`; every importer across `src/substrate`, `scripts`, `tests`; the import-linter config if it names them; `api.py`/`app.py` re-export source paths if any.
### Content assertions
- `test -f src/substrate/kernel/constants.py && test -f src/substrate/kernel/errors.py` and `test ! -e src/substrate/constants.py && test ! -e src/substrate/errors.py`.
- `grep -rn 'from \.\.\?constants import\|from substrate\.constants import\|from \.\.\?errors import\|from substrate\.errors import' src/substrate` finds no path still pointing at the OLD root location (all point into the kernel).
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` 0, byte-identical, no record regenerated.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `.venv/bin/substrate conformance --no-perf` 0 failed.
- substrate-ui: `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` 0.
- `mypy` clean; `lint-imports` 2 kept, 0 broken; `ruff check`/`ruff format --check` clean.

## observation contract
- The golden master is byte-identical (no record regenerated) — the proof that relocating the two modules changed no behaviour. `conformance --no-perf` passes; a `substrate run` of a bundled topology still finalises.

## done criteria
`constants.py` and `errors.py` live in the kernel; every importer points at the kernel path; the old root files are gone; the import contracts pass in both repos; the golden master, conformance and both suites + mypy + ruff green.

## notes
Pure relocation (Mikado leaf). Use `git mv` so the history follows. If `lint-imports` reports a NEW violation, the move exposed an upward import that was hidden — STOP and report it as the prerequisite. Do NOT move `encoding.py` or `record/` here (later leaves). Do NOT touch `api.py`/`app.py` beyond re-export source paths. Byte-identity is absolute: no record may move.

## self-review checklist
- [ ] Both modules verified leaf (stdlib-only) before the move; now under `kernel/`; old root paths gone.
- [ ] Every importer (src + scripts + tests) points at the kernel path; import-linter config updated if it named them.
- [ ] Golden master byte-identical (no regen); conformance + both suites + mypy + lint-imports (2 kept) + ruff green.
```
