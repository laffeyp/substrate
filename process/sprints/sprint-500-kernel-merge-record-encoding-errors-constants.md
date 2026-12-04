# Sprint 500 — atomic kernel merge: record/, encoding, errors, constants move into the kernel (stage 12)

```yaml
---
id: 500
status: pending
phase: substrate-refactor-record (sequence stage 12 — module organization)
pass_kind: architecture
depends_on: [495]
plan: SEQUENCE :247 ("record/, encoding.py, errors.py and constants.py move into the kernel"); supersedes the leaf-by-leaf plan in BREAKDOWN-2026-12-03 (card 499 finding — atomic, logged hard-rule-6 exception)
---
```

## scope

SEQUENCE `:247`: `record/`, `encoding.py`, `errors.py`, `constants.py` move INTO the kernel. Card 499 proved this cannot be done leaf-by-leaf: the `[tool.importlinter]` `layers` list (`pyproject.toml:201-214`) currently orders them BELOW `kernel`, so moving one leaf in while `kernel` sits above it makes every `record`/`encoding` importer of that leaf an UPWARD import. The four move as ONE atomic change together with the `layers` rewrite, or the tree is red between steps. This is a logged hard-rule-6 atomic exception, same shape as card 495.

**Move (use `git mv`):**
- `src/substrate/constants.py` → `src/substrate/kernel/constants.py`
- `src/substrate/errors.py` → `src/substrate/kernel/errors.py`
- `src/substrate/encoding.py` → `src/substrate/kernel/encoding.py`
- `src/substrate/record/` (all 9 modules: `__init__`, `blobstore`, `framing`, `inputs`, `live`, `locking`, `read_model`, `record`, `sidecar`) → `src/substrate/kernel/record/`

**Repoint every importer** — 81 files across `src/substrate`, `scripts`, `tests` (`grep -rlnE 'from \.\.?\.?(constants|errors|encoding) import|record( |\.|import)|substrate\.(constants|errors|encoding|record)'`). Intra-kernel importers become `from .constants import …` / `from .record.X import …`; above-kernel importers become `from .kernel.constants import …` / `from ...kernel.record.X import …` (depth per importer). Prefer a scripted rewrite (perl, not BSD `sed` — the `\b` pitfall), then fix residuals by hand. A file importing several of the four is edited once.

**Rewrite the `layers` contract** (`pyproject.toml:201-214`) to the grounded target, bottom-up (only the bottom three layers change; everything above `substrate.bundles | …` is unchanged):
```
  "substrate.bundles | substrate.projections | substrate.testing",
  "substrate.kernel | substrate.naming | substrate.home",
  "substrate.protocols",
  "substrate.types | substrate.language",
```
That is: the `substrate.record` layer line is DELETED (record is now in kernel); `encoding` and `errors` leave the `encoding|protocols|errors` layer, which becomes just `substrate.protocols`; `constants` leaves the `constants|types|language` layer, which becomes `substrate.types | substrate.language`. The merged `substrate.kernel` stays where it is in the order. Grounded (card 499 import-graph check): `protocols`/`types`/`language` import NONE of the four moving in; the merged kernel imports `..types` and `..protocols` (so both stay below it); `naming`/`home` import none of the four (so they keep their `|`-independence from the merged kernel).

**`cli` forbidden_modules cleanup:** in the `cli` contract, `substrate.constants` and `substrate.errors` become redundant (the already-listed `substrate.kernel` covers its submodules) — remove those two entries.

**api.py/app.py:** if they re-export any name from the four, change only the re-export SOURCE path; keep the public name. Do NOT remove `api.py`/`app.py` (Architect-gated, later).

Byte-identical: pure relocation, no symbol renamed, no behaviour changed. Every record unchanged; the golden master MUST stay byte-identical, no record regenerated.

## prerequisites
- 495 (module shapes final). Card 499 established the atomic requirement + the target layers list.

## context_files
Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md` — stage 12 (`:243-251`).
- `process/planning/2026-12-03-refactor-stage12-module-org/BREAKDOWN-2026-12-03-stage12-module-organization.md`.
- `pyproject.toml` `[tool.importlinter]` (the `layers` contract + the `cli` forbidden_modules contract).
- `src/substrate/constants.py`, `src/substrate/errors.py`, `src/substrate/encoding.py`, and every module in `src/substrate/record/` IN FULL (to repoint their own relative imports after the move).

## signal contract
### Emits
No new tag. Every committed record byte-identical.
### Invariants
- `constants`, `errors`, `encoding` and the `record/` package live under `src/substrate/kernel/`; nothing imports them from the old root path.
- The `layers` contract is the grounded target; `lint-imports` passes (same 2 contracts, 0 broken).
- Every record byte-identical.

## artifact contract
### Files modified
- `git mv` of the 12 files into `kernel/`; the 81 importers; `pyproject.toml` (`layers` + `cli` forbidden_modules); `api.py`/`app.py` re-export source paths if any.
### Content assertions
- `test -d src/substrate/kernel/record && test -f src/substrate/kernel/constants.py && test -f src/substrate/kernel/errors.py && test -f src/substrate/kernel/encoding.py` — all present.
- `test ! -e src/substrate/constants.py && test ! -e src/substrate/errors.py && test ! -e src/substrate/encoding.py && test ! -d src/substrate/record` — old roots gone.
- `grep -rnE 'from substrate\.(constants|errors|encoding|record)|from \.\.?(constants|errors|encoding|record) import' src/substrate` finds no path at the OLD root location.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` 0, byte-identical, no record regenerated.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `.venv/bin/substrate conformance --no-perf` 0 failed.
- substrate-ui: `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` 0.
- `mypy` clean; `lint-imports` 2 kept, 0 broken; `ruff check`/`ruff format --check` clean.

## observation contract
- The golden master is byte-identical (no record regenerated) — the proof that relocating 12 modules changed no behaviour. `conformance --no-perf` passes; a `substrate run` of a bundled topology still finalises; a session record still reads back through the moved `kernel/record/read_model`.

## done criteria
The four modules live in the kernel; every importer points at the kernel path; the old roots are gone; the `layers` contract is the grounded target and `lint-imports` passes (2 kept, 0 broken); the golden master, conformance and both suites + mypy + ruff green.

## notes
Atomic (hard-rule-6 exception, logged — 81 files, but the layers contract cannot be half-migrated; same precedent as card 495's atomic builder removal). Byte-identity is the guard: pure relocation. If `lint-imports` reports a violation the target layers list did not predict, STOP and report it — the import graph has an edge card 499's check missed. Do NOT move any module not in the four (not `protocols`/`types`/`language`/`naming`/`home`). Do NOT remove `api.py`/`app.py`. mypy + the full suite catch any mis-rewritten path loudly; lint-imports catches any wrong layer.

## self-review checklist
- [ ] 12 files under `kernel/` (3 scalars + `record/` package); old roots gone; 81 importers repointed.
- [ ] `layers` contract is the grounded target (record line deleted; protocols/types/language layers trimmed; kernel merged); `cli` forbidden_modules trimmed of the redundant two.
- [ ] Golden master byte-identical (no regen); conformance + both suites + mypy + lint-imports (2 kept, 0 broken) + ruff green.
```
