# Sprint 474 — test sweep T7: test_robustness.py → declarations (stage 11, wave B)

```yaml
---
id: 474
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [468, 471]
plan: stage-11 test-sweep breakdown, tranche T7
---
```

## scope

Convert `tests/test_robustness.py` (the largest inline-builder test, ~47 builder calls, 3 `b.view(`) to `Topology` values. The mapping is proven: producer/trigger/initial/termination in card 468 (`8dfab020`), `View` in card 471 (`0a12f3c4`). Neither `TopologyBuilder` nor `b.*` may remain. These topologies back NO committed record — behaviour-preserving (tests pass with unchanged assertions), not byte-identity.

Mapping: `b.producer_kind(kind, schemas=[E], factory=lambda: body)` → `Producer(body, (E,))` (kind derives from the body name; pin `name=` via a `StrEnum` only where a test asserts a kind/id); `b.initial` → `Initial(producer_obj, …)`; `b.trigger(...)` → `Trigger(on=E, when=…, start=producer_obj, input=…, name=id, policy=…, cooldown=…)` over the typed `Ctx`; `b.view(name, view)` → `View(...)`; `b.termination(policy)` → `Topology(termination=policy)`; a trigger/route on a lifecycle kind needs `Topology(external=(ThatKind,))`. Assemble `Topology(...)`; `Runtime(...).run(topology)` unchanged.

## prerequisites
- 468 (core mapping), 471 (View path).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); `process/planning/2026-12-03-refactor-stage11-builder-removal/BREAKDOWN-2026-12-03-stage11-test-sweep.md`; `src/substrate/declaration.py` (`Topology`/`Producer`/`Initial`/`Trigger`/`View`/`Ctx`, external); `tests/test_robustness.py` IN FULL; `tests/test_runtime.py` + `tests/test_composition.py` (converted, as models).

## signal contract
### Emits
No new tag; same signals asserted (the robustness/failure behaviours).
### Invariants
- `test_robustness.py` names no `TopologyBuilder`/`b.*`; each topology is a `Topology`. Every test passes with unchanged assertions.

## artifact contract
### Files modified
- `tests/test_robustness.py`
### Content assertions
- `grep -n 'TopologyBuilder\|b\.producer_kind\|b\.trigger(\|b\.view(\|b\.route(\|b\.initial(' tests/test_robustness.py` returns nothing.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_robustness.py -q` 0, same tests passing.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` 0 (confirms no record/fixture touched).
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- Each test keeps its current assertions; a per-file `pytest` shows the same tests passing; the assert-line diff vs HEAD is line shifts only.

## done criteria
`test_robustness.py` builds `Topology` values, names no `TopologyBuilder`, passes unchanged; suite + golden master + mypy + lint green.

## notes
Behaviour-preserving, not byte-identical. If any test compares to a committed fixture (like `test_resume` did), pin the producer body `__qualname__` to the recorded value to keep the fixture byte-identical (cards 465/472 pattern), and FLAG it. If the declaration cannot express something a test needs, STOP and report. Touch only this file.

## self-review checklist
- [ ] `test_robustness.py` builds `Topology`; grep clean.
- [ ] Every test passes, assertions unchanged (assert-line diff = line shifts only); any fixture kept byte-identical.
- [ ] Suite + golden master + mypy + lint green.
```
