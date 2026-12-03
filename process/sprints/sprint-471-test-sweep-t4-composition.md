# Sprint 471 — test sweep T4: test_composition.py → declarations (Embedded path) (stage 11, wave B)

```yaml
---
id: 471
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [468]
plan: stage-11 test-sweep breakdown, tranche T4
---
```

## scope

Convert `tests/test_composition.py` (the largest inline-builder test, ~32 builder calls) to `Topology` values. It is the sweep's Embedded case: 10 `embedded=` producer_kind calls and 2 `b.view(` calls. Converting it proves the Embedded/View declaration path for the later tranches, the way card 468 (committed `8dfab020`) proved the Route/slot path. These topologies back NO committed record — behaviour-preserving (tests pass with unchanged assertions), not byte-identity.

Mapping (the breakdown's, plus the Embedded/View forms):
- `b.producer_kind(kind, schemas=[E], embedded=sub)` → the declaration's `Embedded` producer form (`declaration.py`'s `Embedded`/`EmbeddedSubstrate`/`Embedded.of`); copy a bundled topology that composes an embedded substrate as the model.
- `b.view(name, view)` → `View(...)` (the declaration's `View`).
- `b.producer_kind`/`b.initial`/`b.trigger` otherwise as in 468; `b.baseline(**kw)` → `Topology(baseline=kw)`.
- Assemble `Topology(producers=…, views=…, triggers=…, initial=…, …)`; `Runtime(...).run(topology)` unchanged. Pin an asserted id/kind via a `StrEnum`; derive the rest.

## prerequisites
- 468 (core mapping proven).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); `process/planning/2026-12-03-refactor-stage11-builder-removal/BREAKDOWN-2026-12-03-stage11-test-sweep.md`; `src/substrate/declaration.py` (`Topology`, `Producer`, `Embedded`, `EmbeddedSubstrate`, `Embedded.of`, `View`, `Initial`, `Trigger`, `Ctx`); `src/substrate/kernel/composition.py` (`EmbeddedSubstrate`); `tests/test_composition.py` IN FULL; a bundled topology that uses an embedded substrate as the worked model (grep `topologies/` for `Embedded`); `tests/test_routes.py` (converted in 468) as the base model.

## signal contract
### Emits
No new tag; the tests assert the same signals.
### Invariants
- `test_composition.py` names no `TopologyBuilder`/`b.*`; each topology is a `Topology`, each embedded producer an `Embedded`, each view a `View`.
- Every test passes with unchanged assertions.

## artifact contract
### Files modified
- `tests/test_composition.py`
### Content assertions
- `grep -n 'TopologyBuilder\|b\.producer_kind\|b\.trigger(\|b\.view(\|b\.route(\|b\.initial(\|b\.baseline(' tests/test_composition.py` returns nothing.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_composition.py -q` 0, same tests passing.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- Each test keeps its current assertions (the composition/embedded-substrate behaviour); a per-file `pytest` shows the same tests passing; the assert-line diff vs HEAD is line shifts only.

## done criteria
`test_composition.py` builds `Topology` values with `Embedded` producers and `View`s, names no `TopologyBuilder`, and passes unchanged; suite, mypy, lint green. The Embedded/View path is proven for later tranches.

## notes
Behaviour-preserving, not byte-identical. The Embedded form is the subtlety — read `declaration.py`'s `Embedded`/`EmbeddedSubstrate` and copy a bundled model; the embedded substrate's export map and inner producers must compose as they did through `b.producer_kind(embedded=…)`. If the declaration cannot express an embedded composition a test needs, STOP and report. Touch only this file.

## self-review checklist
- [ ] `test_composition.py` builds `Topology` with `Embedded`/`View`; grep clean.
- [ ] Every test passes, assertions unchanged (assert-line diff = line shifts only).
- [ ] Suite + mypy + lint green.
```
