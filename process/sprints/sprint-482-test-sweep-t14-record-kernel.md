# Sprint 482 — test sweep T14: four record/kernel test files → declarations (stage 11, wave B)

```yaml
---
id: 482
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [468, 471]
plan: stage-11 test-sweep breakdown, tranche T14
---
```

## scope

Convert the inline builder topologies in four record/kernel test files to `Topology` values, so none names `TopologyBuilder`/`b.*`: `tests/test_record_read_model_457.py` (5 calls, 1 `b.view(`), `tests/test_kernel_budget.py` (4), `tests/test_append_at_rest_k340.py` (4), `tests/test_read_last_envelope_310.py` (2). One concept across four same-shape files. Mapping proven in 468 (`8dfab020`) + 471 (`0a12f3c4`, View). Behaviour-preserving (tests pass with unchanged assertions), not byte-identity — these READ records on disk, so WATCH for a committed fixture or a recorded `fingerprint.qualname`.

Mapping (the breakdown's): `b.producer_kind(...)` → `Producer(body, (E,))` (kind from body name; pin `name=` via `StrEnum` only where asserted); `b.initial` → `Initial(producer_obj, …)`; `b.trigger(...)` → `Trigger(on=E, when=…, start=producer_obj, input=…, name=id, policy=…)` over the typed `Ctx`; `b.view` → `View(...)`; `b.termination` → `Topology(termination=…)`; lifecycle-kind subscriber → `Topology(external=(ThatKind,))`. Assemble `Topology(...)`; `Runtime(...).run(topology)` unchanged.

## prerequisites
- 468 (core mapping), 471 (View).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); `process/planning/2026-12-03-refactor-stage11-builder-removal/BREAKDOWN-2026-12-03-stage11-test-sweep.md`; `src/substrate/declaration.py` (`Topology`/`Producer`/`Initial`/`Trigger`/`View`/`Ctx`); the four test files IN FULL; `tests/test_runtime.py` as the model; `tests/test_resume.py` (the qualname-pin, `f60392da`) if a fixture/qualname comparison appears.

## signal contract
### Emits
No new tag; same signals/record reads asserted.
### Invariants
- None of the four files names `TopologyBuilder`/`b.*`; each builds a `Topology`. Every test passes with unchanged assertions.

## artifact contract
### Files modified
- `tests/test_record_read_model_457.py`, `tests/test_kernel_budget.py`, `tests/test_append_at_rest_k340.py`, `tests/test_read_last_envelope_310.py`
### Content assertions
- `grep -n 'TopologyBuilder\|b\.producer_kind\|b\.trigger(\|b\.view(\|b\.route(\|b\.initial(' <the four files>` returns nothing.
### Command exit codes
- `.venv/bin/python -m pytest <the four files> -q` 0, same tests passing.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `.venv/bin/python -m pytest tests/test_golden_master_18_360.py -q` 0.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- Each test keeps its current assertions (the read-model events; the at-rest/last-envelope record reads; the budget limit); per-file `pytest` shows the same tests passing; assert-line diff vs HEAD is line shifts only.

## done criteria
The four files build `Topology` values, name no `TopologyBuilder`, pass unchanged; suite + golden master + mypy + lint green.

## notes
Behaviour-preserving. These read records, so a committed fixture or a recorded `fingerprint.qualname` is likely — pin the body `__qualname__` (card 472) where one appears, keep it byte-identical, and FLAG. STOP and report if the declaration cannot express something. Touch only these four files. Parallel workers edit other test files — grade each card on its own files.

## self-review checklist
- [ ] The four files build `Topology`; grep clean.
- [ ] Every test passes, assertions unchanged (assert-line diff = line shifts only); any fixture pinned byte-identical.
- [ ] Suite + golden master + mypy + lint green.
```
