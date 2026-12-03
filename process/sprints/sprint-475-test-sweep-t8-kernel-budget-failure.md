# Sprint 475 — test sweep T8: test_kernel_budget_wall_seconds.py + test_kernel_failure_frames_367.py → declarations (stage 11, wave B)

```yaml
---
id: 475
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [468, 471]
plan: stage-11 test-sweep breakdown, tranche T8
---
```

## scope

Convert `tests/test_kernel_budget_wall_seconds.py` (8 builder calls, no hard pieces) and `tests/test_kernel_failure_frames_367.py` (7 calls, 1 `b.view(`) to `Topology` values. Mapping proven in 468 (`8dfab020`) + 471 (`0a12f3c4`, View). Neither file may name `TopologyBuilder`/`b.*`. Back NO committed record — behaviour-preserving (tests pass unchanged), not byte-identity.

Mapping (468's + `View`): `b.producer_kind(...)` → `Producer(body, (E,))` (kind from body name; pin `name=` by `StrEnum` only where asserted); `b.initial` → `Initial(producer_obj, …)`; `b.trigger(...)` → `Trigger(on=E, when=…, start=producer_obj, input=…, name=id, policy=…)`; `Producer(..., budget=Budget(...))` for the budget test; `b.view` → `View(...)`; `b.termination` → `Topology(termination=…)`; a lifecycle-kind subscriber needs `Topology(external=(ThatKind,))`. Assemble `Topology(...)`; `Runtime(...).run(topology)` unchanged.

## prerequisites
- 468 (core), 471 (View), 470 (budget via `Producer(budget=…)`).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); `process/planning/2026-12-03-refactor-stage11-builder-removal/BREAKDOWN-2026-12-03-stage11-test-sweep.md`; `src/substrate/declaration.py` (`Topology`/`Producer`/`Budget`/`Trigger`/`View`/`Ctx`); `tests/test_kernel_budget_wall_seconds.py`, `tests/test_kernel_failure_frames_367.py` IN FULL; `tests/test_cancel_producer.py` (converted, uses `Budget`) + `tests/test_runtime.py` as models.

## signal contract
### Emits
No new tag; same signals asserted (budget/wall-seconds limits, failure frames).
### Invariants
- Neither file names `TopologyBuilder`/`b.*`; each builds a `Topology`. Every test passes with unchanged assertions.

## artifact contract
### Files modified
- `tests/test_kernel_budget_wall_seconds.py`, `tests/test_kernel_failure_frames_367.py`
### Content assertions
- `grep -n 'TopologyBuilder\|b\.producer_kind\|b\.trigger(\|b\.view(\|b\.route(\|b\.initial(' tests/test_kernel_budget_wall_seconds.py tests/test_kernel_failure_frames_367.py` returns nothing.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_kernel_budget_wall_seconds.py tests/test_kernel_failure_frames_367.py -q` 0, same tests passing.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- Each test keeps its current assertions (the wall-seconds budget limit; the failure-frame shapes); per-file `pytest` shows the same tests passing; assert-line diff vs HEAD is line shifts only.

## done criteria
Both files build `Topology` values, name no `TopologyBuilder`, pass unchanged; suite + mypy + lint green.

## notes
Behaviour-preserving. The budget test keeps its `Budget(...)` via `Producer(..., budget=…)`. Wall-seconds tests are timing-based by design — keep them unchanged in substance. If any test compares to a committed fixture, pin the body `__qualname__` (cards 465/472) and FLAG. Touch only these two files.

## self-review checklist
- [ ] Both files build `Topology`; grep clean.
- [ ] Every test passes, assertions unchanged (assert-line diff = line shifts only).
- [ ] Suite + mypy + lint green.
```
