# Sprint 478 — test sweep T11: test_input_isolation_267.py + test_runtime_liveness_251.py → declarations (stage 11, wave B)

```yaml
---
id: 478
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [468, 471]
plan: stage-11 test-sweep breakdown, tranche T11
---
```

## scope

Convert `tests/test_input_isolation_267.py` (13 builder calls, 1 `b.view(`) and `tests/test_runtime_liveness_251.py` (7 calls, plain) to `Topology` values. Mapping proven in 468 (`8dfab020`) + 471 (`0a12f3c4`, View). Neither file may name `TopologyBuilder`/`b.*`. Behaviour-preserving (tests pass with unchanged assertions), not byte-identity.

Mapping (468's + `View`): `b.producer_kind(...)` → `Producer(body, (E,))` (kind from body name; pin `name=` via `StrEnum` only where asserted); `b.initial` → `Initial(producer_obj, …)`; `b.trigger(...)` → `Trigger(on=E, when=…, start=producer_obj, input=…, name=id, policy=…)` over the typed `Ctx`; `b.view` → `View(...)`; `b.termination` → `Topology(termination=…)`; a lifecycle-kind subscriber needs `Topology(external=(ThatKind,))`. Assemble `Topology(...)`; `Runtime(...).run(topology)` unchanged.

## prerequisites
- 468 (core), 471 (View).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); `process/planning/2026-12-03-refactor-stage11-builder-removal/BREAKDOWN-2026-12-03-stage11-test-sweep.md`; `src/substrate/declaration.py` (`Topology`/`Producer`/`Initial`/`Trigger`/`View`/`Ctx`); `tests/test_input_isolation_267.py`, `tests/test_runtime_liveness_251.py` IN FULL; `tests/test_runtime.py` as the model.

## signal contract
### Emits
No new tag; same signals asserted (input isolation between firings; runtime liveness).
### Invariants
- Neither file names `TopologyBuilder`/`b.*`; each builds a `Topology`. Every test passes with unchanged assertions.

## artifact contract
### Files modified
- `tests/test_input_isolation_267.py`, `tests/test_runtime_liveness_251.py`
### Content assertions
- `grep -n 'TopologyBuilder\|b\.producer_kind\|b\.trigger(\|b\.view(\|b\.route(\|b\.initial(' tests/test_input_isolation_267.py tests/test_runtime_liveness_251.py` returns nothing.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_input_isolation_267.py tests/test_runtime_liveness_251.py -q` 0, same tests passing.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- Each test keeps its current assertions (per-firing input isolation; liveness/no-wedge); per-file `pytest` shows the same tests passing; assert-line diff vs HEAD is line shifts only.

## done criteria
Both files build `Topology` values, name no `TopologyBuilder`, pass unchanged; suite + mypy + lint green.

## notes
Behaviour-preserving. If a test compares to a committed fixture, pin the body `__qualname__` (card 472) and FLAG. Touch only these two files. Parallel workers edit other test files in the same tree — grade each card on its own files.

## self-review checklist
- [ ] Both files build `Topology`; grep clean.
- [ ] Every test passes, assertions unchanged (assert-line diff = line shifts only).
- [ ] Suite + mypy + lint green.
```
