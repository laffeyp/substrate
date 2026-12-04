# Sprint 501 — views.py and composition.py move out of the kernel (stage 12, move-out 1)

```yaml
---
id: 501
status: pending
phase: substrate-refactor-record (sequence stage 12 — module organization)
pass_kind: architecture
depends_on: [500]
plan: SEQUENCE :247 ("standard Views … composition … move out"); design r4:520 ("views.py … composition.py … move out to substrate.views … substrate.composition"), r4:542 (the standard-modules layer above the kernel)
---
```

## scope

Design r4:520: `views.py` and `composition.py` "use only public interfaces. They move out to `substrate.views` … and `substrate.composition`." They are standard-library recipes, not kernel primitives, so they sit in a NEW layer ABOVE the kernel (r4:542 — `kernel/`, then the standard modules `views`, `termination`, `joins`, `composition`, …). This is move-out 1 of the stage-12 chain; it establishes that layer. Both are clean whole-file moves (grounded: nothing inside the kernel imports either; each imports only kernel/below-kernel modules, so each sits above the kernel).

**Move (use `git mv`):**
- `src/substrate/kernel/views.py` → `src/substrate/views.py`
- `src/substrate/kernel/composition.py` → `src/substrate/composition.py`

**Fix each moved module's own imports** (they were kernel-internal; now the modules sit at `src/substrate/`):
- `views.py`: `from .constants import …` → `from .kernel.constants import …`; `from ..types import …` → `from .types import …`.
- `composition.py`: `from .constants import …`/`.errors`/`.record.live`/`.runtime`/`.topology` → `from .kernel.constants import …` etc. (each kernel-relative import gains the `.kernel` prefix).

**Repoint importers** to `substrate.views` / `substrate.composition`:
- `kernel.views` importers (3): `api.py`, `topologies/session/__init__.py`, `conformance/conformance.py`.
- `kernel.composition` importers (5): `declaration.py`, `api.py`, `reference/r3_codesynth.py`, `conformance/conformance.py`, `tests/test_composition.py`.
- `api.py` and `conformance.py` import both — edit once each.

**Add the standard-modules layer** to the `[tool.importlinter]` `layers` list (`pyproject.toml`), a new line BETWEEN `substrate.bundles | substrate.projections | substrate.testing` and `substrate.kernel | substrate.naming | substrate.home`:
```
  "substrate.bundles | substrate.projections | substrate.testing",
  "substrate.composition | substrate.views",
  "substrate.kernel | substrate.naming | substrate.home",
```
(Later move-out cards extend this `|` line with `termination`, `joins`, etc.) `composition` and `views` are mutually independent (neither imports the other) so they share the `|` layer.

Byte-identical: pure relocation, no symbol renamed. Every record unchanged; the golden master MUST stay byte-identical, no record regenerated.

## prerequisites
- 500 (kernel merge; `record`/`constants`/`errors` already in the kernel, so `composition`'s `.kernel.record.live` etc. resolve).

## context_files
Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/substrate-boundary-and-runbook-2026-11-09/SEQUENCE-2026-11-09-substrate-refactor.md` — stage 12 (`:243-251`).
- `process/planning/substrate-boundary-and-runbook-2026-11-09/RESEARCH-2026-11-09-substrate-design-and-boundary-r4.md` lines 518-546 (the move-out + the layer tree).
- `src/substrate/kernel/views.py` and `src/substrate/kernel/composition.py` IN FULL.
- `pyproject.toml` `[tool.importlinter]` (the `layers` contract).

## signal contract
### Emits
No new tag. Every committed record byte-identical.
### Invariants
- `views.py` and `composition.py` live at `src/substrate/` (not under `kernel/`); nothing imports them from the old `kernel.` path.
- A `substrate.composition | substrate.views` layer sits above the kernel; `lint-imports` passes (2 kept, 0 broken).
- Every record byte-identical.

## artifact contract
### Files modified
- `git mv` of the 2 modules; their own imports fixed; the 6 distinct importers; `pyproject.toml` `layers`.
### Content assertions
- `test -f src/substrate/views.py && test -f src/substrate/composition.py && test ! -e src/substrate/kernel/views.py && test ! -e src/substrate/kernel/composition.py`.
- `grep -rnE 'kernel\.views|kernel\.composition|from \.\.kernel\.(views|composition)' src/substrate` finds nothing.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` 0, byte-identical, no record regenerated.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `.venv/bin/substrate conformance --no-perf` 0 failed.
- substrate-ui: `../substrate/.venv/bin/python -m pytest tests/ -m "not realmodel" -q` 0.
- `mypy` clean; `lint-imports` 2 kept, 0 broken; `ruff check`/`ruff format --check` clean.

## observation contract
- The golden master is byte-identical (no record regenerated) — the proof the two recipe modules relocated with no behaviour change. `conformance --no-perf` passes (it imports both `views` and `composition`); a `substrate run` of a bundled topology still finalises.

## done criteria
`views.py` and `composition.py` live at `src/substrate/`; the 6 importers point at the new path; the old kernel files are gone; the `substrate.composition | substrate.views` layer is in the contract and `lint-imports` passes; the golden master, conformance and both suites + mypy + ruff green.

## notes
Pure relocation (Mikado move-out 1). Establishes the standard-modules layer; later cards move `termination` recipes (a SPLIT of `policies.py`), the Predicate combinators, `log/attach`, and the `topology.py` name registry into it. If `lint-imports` reports an unpredicted edge, STOP and report it. Do NOT split `policies.py` here (that is the termination card). Do NOT touch `api.py` beyond the two import repoints (its removal is Architect-gated, later).

## self-review checklist
- [ ] Both modules at `src/substrate/`; old kernel files gone; their own imports fixed (`.kernel.` prefix).
- [ ] 6 importers repointed; `substrate.composition | substrate.views` layer added above kernel.
- [ ] Golden master byte-identical (no regen); conformance + both suites + mypy + lint-imports (2 kept, 0 broken) + ruff green.
```
