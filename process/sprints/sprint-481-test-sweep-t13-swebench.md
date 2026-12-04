# Sprint 481 — test sweep T13: four swebench test files → declarations (stage 11, wave B)

```yaml
---
id: 481
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [468, 471]
plan: stage-11 test-sweep breakdown, tranche T13
---
```

## scope

Convert the inline builder topologies in four small swebench test files to `Topology` values, so none names `TopologyBuilder`/`b.*`: `tests/test_swebench_repro_base_validate.py` (5 calls, 1 `b.view(`), `tests/test_swebench_reproduction.py` (4), `tests/test_swebench_localize.py` (2), `tests/test_swebench_localize_elements.py` (2). One concept across four same-shape files. Mapping proven in 468 (`8dfab020`) + 471 (`0a12f3c4`, View). Behaviour-preserving (tests pass with unchanged assertions), not byte-identity — unless a test compares to a committed fixture (WATCH: swebench reads checkouts/records).

Mapping (the breakdown's): `b.producer_kind(...)` → `Producer(body, (E,))` (kind from body name; pin `name=` via `StrEnum` only where asserted); `b.initial` → `Initial(producer_obj, …)`; `b.trigger(...)` → `Trigger(on=E, when=…, start=producer_obj, input=…, name=id, policy=…)` over the typed `Ctx`; `b.view` → `View(...)`; `b.termination` → `Topology(termination=…)`; lifecycle-kind subscriber → `Topology(external=(ThatKind,))`. Assemble `Topology(...)`; the run/assay invocation is unchanged.

## prerequisites
- 468 (core mapping), 471 (View).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); `process/planning/2026-12-03-refactor-stage11-builder-removal/BREAKDOWN-2026-12-03-stage11-test-sweep.md`; `src/substrate/declaration.py` (`Topology`/`Producer`/`Initial`/`Trigger`/`View`/`Ctx`); the four test files IN FULL; `tests/test_runtime.py` as the model; `tests/test_resume.py` (the qualname-pin, `f60392da`) if a fixture comparison appears.

## signal contract
### Emits
No new tag; same signals/assay results asserted.
### Invariants
- None of the four files names `TopologyBuilder`/`b.*`; each builds a `Topology`. Every test passes with unchanged assertions.

## artifact contract
### Files modified
- `tests/test_swebench_repro_base_validate.py`, `tests/test_swebench_reproduction.py`, `tests/test_swebench_localize.py`, `tests/test_swebench_localize_elements.py`
### Content assertions
- `grep -n 'TopologyBuilder\|b\.producer_kind\|b\.trigger(\|b\.view(\|b\.route(\|b\.initial(' <the four files>` returns nothing.
### Command exit codes
- `.venv/bin/python -m pytest <the four files> -q` 0, same tests passing.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` 0.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- Each test keeps its current assertions (the reproduction base-validate / localize behaviour); per-file `pytest` shows the same tests passing; assert-line diff vs HEAD is line shifts only.

## done criteria
The four files build `Topology` values, name no `TopologyBuilder`, pass unchanged; suite + golden master + mypy + lint green.

## notes
Behaviour-preserving. If any test compares to a committed fixture or asserts a recorded `fingerprint.qualname`, pin the body `__qualname__` (card 472) and FLAG. STOP and report if the declaration cannot express something. Touch only these four files. Parallel workers edit other test files — grade each card on its own files.

## self-review checklist
- [ ] The four files build `Topology`; grep clean.
- [ ] Every test passes, assertions unchanged (assert-line diff = line shifts only); any fixture pinned byte-identical.
- [ ] Suite + golden master + mypy + lint green.
```
