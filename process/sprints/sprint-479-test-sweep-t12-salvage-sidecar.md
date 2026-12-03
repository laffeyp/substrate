# Sprint 479 — test sweep T12: test_run_suite_with_salvage.py + test_sidecar.py → declarations (stage 11, wave B)

```yaml
---
id: 479
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [468]
plan: stage-11 test-sweep breakdown, tranche T12
---
```

## scope

Convert `tests/test_run_suite_with_salvage.py` (12 builder calls) and `tests/test_sidecar.py` (4) to `Topology` values. Mapping proven in 468 (`8dfab020`). Neither file may name `TopologyBuilder`/`b.*`. Behaviour-preserving (tests pass with unchanged assertions), not byte-identity — UNLESS a test compares to a committed fixture/record (the sidecar/assay paths read records; WATCH for it).

Mapping (468's): `b.producer_kind(...)` → `Producer(body, (E,))` (kind from body name; pin `name=` via `StrEnum` only where asserted); `b.initial` → `Initial(producer_obj, …)`; `b.trigger(...)` → `Trigger(on=E, when=…, start=producer_obj, input=…, name=id, policy=…)` over the typed `Ctx`; `b.view` → `View(...)`; `b.termination` → `Topology(termination=…)`; a lifecycle-kind subscriber needs `Topology(external=(ThatKind,))`. Assemble `Topology(...)`; the assay suite/salvage path runs the topology as before.

## prerequisites
- 468 (core mapping).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); `process/planning/2026-12-03-refactor-stage11-builder-removal/BREAKDOWN-2026-12-03-stage11-test-sweep.md`; `src/substrate/declaration.py` (`Topology`/`Producer`/`Initial`/`Trigger`/`View`/`Ctx`); `tests/test_run_suite_with_salvage.py`, `tests/test_sidecar.py` IN FULL; `tests/test_runtime.py` as the model; `tests/test_resume.py` (the qualname-pin) if a fixture comparison appears.

## signal contract
### Emits
No new tag; same signals asserted (suite salvage of a failed run; sidecar read/write).
### Invariants
- Neither file names `TopologyBuilder`/`b.*`; each builds a `Topology`. Every test passes with unchanged assertions.

## artifact contract
### Files modified
- `tests/test_run_suite_with_salvage.py`, `tests/test_sidecar.py`
### Content assertions
- `grep -n 'TopologyBuilder\|b\.producer_kind\|b\.trigger(\|b\.view(\|b\.route(\|b\.initial(' tests/test_run_suite_with_salvage.py tests/test_sidecar.py` returns nothing.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_run_suite_with_salvage.py tests/test_sidecar.py -q` 0, same tests passing.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` 0.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- Each test keeps its current assertions (the salvage of a torn/failed run in a suite; the sidecar index read/write); per-file `pytest` shows the same tests passing; assert-line diff vs HEAD is line shifts only.

## done criteria
Both files build `Topology` values, name no `TopologyBuilder`, pass unchanged; suite + golden master + mypy + lint green.

## notes
Behaviour-preserving. If a test compares to a committed fixture or asserts a recorded `fingerprint.qualname`, pin the body `__qualname__` (card 472) and FLAG. Touch only these two files. Parallel workers edit other test files in the same tree — grade each card on its own files.

## self-review checklist
- [ ] Both files build `Topology`; grep clean.
- [ ] Every test passes, assertions unchanged (assert-line diff = line shifts only); any fixture pinned byte-identical.
- [ ] Suite + golden master + mypy + lint green.
```
