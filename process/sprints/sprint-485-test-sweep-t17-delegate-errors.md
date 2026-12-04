# Sprint 485 — test sweep T17: delegate + errors test files → declarations (stage 11, wave B)

```yaml
---
id: 485
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [468]
plan: stage-11 test-sweep breakdown, tranche T17
---
```

## scope

Convert three small test files to `Topology` values, so none names `TopologyBuilder`/`b.*`: `tests/test_delegate_via_standing_session.py` (2 calls), `tests/test_delegate_session_child_333.py` (2), `tests/test_errors_name_the_value_297.py` (2). All plain. Mapping proven in 468 (`8dfab020`). Behaviour-preserving (tests pass with unchanged assertions), not byte-identity.

Mapping: `b.producer_kind(...)` → `Producer(body, (E,))` (kind from body name; pin `name=` via `StrEnum` only where asserted); `b.initial` → `Initial(producer_obj, …)`; `b.trigger(...)` → `Trigger(on=E, when=…, start=producer_obj, input=…, name=id, policy=…)` over the typed `Ctx`; `b.termination` → `Topology(termination=…)`; lifecycle-kind subscriber → `Topology(external=(ThatKind,))`. Assemble `Topology(...)`. The delegate tests embed/run a child session — if they compose the `session` topology (already a declaration) plus a small harness Producer, carry that over; `session_topology` is unchanged.

## prerequisites
- 468 (core mapping).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); `process/planning/2026-12-03-refactor-stage11-builder-removal/BREAKDOWN-2026-12-03-stage11-test-sweep.md`; `src/substrate/declaration.py` (`Topology`/`Producer`/`Initial`/`Trigger`/`Ctx`, `Embedded` if a delegate test embeds a child); the three test files IN FULL; `tests/test_runtime.py` + `tests/test_composition.py` (Embedded, committed `0a12f3c4`) as models.

## signal contract
### Emits
No new tag; same signals asserted (delegate via standing session; session child; error naming the value).
### Invariants
- None of the three files names `TopologyBuilder`/`b.*`; each builds a `Topology`. Every test passes with unchanged assertions.

## artifact contract
### Files modified
- `tests/test_delegate_via_standing_session.py`, `tests/test_delegate_session_child_333.py`, `tests/test_errors_name_the_value_297.py`
### Content assertions
- `grep -n 'TopologyBuilder\|b\.producer_kind\|b\.trigger(\|b\.view(\|b\.route(\|b\.initial(' <the three files>` returns nothing.
### Command exit codes
- `.venv/bin/python -m pytest <the three files> -q` 0, same tests passing.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- Each test keeps its current assertions (the delegate child run; the error message naming the offending value); per-file `pytest` shows the same tests passing; assert-line diff vs HEAD is line shifts only.

## done criteria
The three files build `Topology` values, name no `TopologyBuilder`, pass unchanged; suite + mypy + lint green.

## notes
Behaviour-preserving. If a delegate test embeds a child substrate, use the `Embedded` form (as `test_composition` did). If a test compares to a committed fixture, pin the body `__qualname__` (card 472) and FLAG. STOP and report if the declaration cannot express something. Touch only these three files. Parallel workers edit other test files — grade each card on its own files.

## self-review checklist
- [ ] The three files build `Topology`; grep clean.
- [ ] Every test passes, assertions unchanged (assert-line diff = line shifts only).
- [ ] Suite + mypy + lint green.
```
