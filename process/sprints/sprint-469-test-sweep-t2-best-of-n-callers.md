# Sprint 469 — test sweep T2: the three best_of_n_correction callers → best_of_n_fragment (stage 11, wave B)

```yaml
---
id: 469
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [468]
plan: stage-11 test-sweep breakdown, tranche T2
---
```

## scope

Convert the three test files that still call the builder function `best_of_n_correction(b, …)` — `tests/test_best_of_n.py:59`, `tests/test_joins_449.py:80`, `tests/test_swebench_repair.py:54`/`:96` — to compose its declaration twin `best_of_n_fragment` into a `Topology`. One concept across three files of the same shape (each is `Runtime(...).run(lambda b: best_of_n_correction(b, **kw))`). Converting all three removes the last callers of `best_of_n_correction`, which a later card then deletes.

`best_of_n_fragment(...) -> Fragment` (`best_of_n/__init__.py:304`); `best_of_n_verified.py:163` composes it into a `Topology` (`frag = best_of_n_fragment(...)` then a `Topology(...)` adding initials/termination) — copy that composition. For each caller: replace `lambda b: best_of_n_correction(b, **kw)` with a `Topology` built from `best_of_n_fragment(**kw)` plus the initials and termination the test needs, then `Runtime(...).run(topology)`. The `**kw` the test passed maps to the fragment's parameters (the twin takes the same arguments — `best_of_n/__init__.py:323` notes `draft_input_extra` is the declaration twin of the builder kwarg of the same name).

These tests back NO committed record, so the conversion is behaviour-preserving — each test passes with its CURRENT assertions, not byte-identity.

## prerequisites

- 468 (the builder→declaration mapping proven; `best_of_n_fragment` is the live twin).

## context_files

Read each in full:
- `../sdd-kit-3/AGENTS.md`. Do NOT read the rest of the kit.
- `process/planning/2026-12-03-refactor-stage11-builder-removal/BREAKDOWN-2026-12-03-stage11-test-sweep.md`.
- `src/substrate/topologies/best_of_n/__init__.py` IN FULL — `best_of_n_correction`, `best_of_n_fragment`, their parameters.
- `src/substrate/topologies/applications/best_of_n_verified.py` (`:163`, the fragment→`Topology` composition model).
- `src/substrate/declaration.py` — `Topology`, `Fragment`, `as_fragment`, `Initial`, how a `Fragment` is completed into a `Topology`.
- `tests/test_best_of_n.py`, `tests/test_joins_449.py`, `tests/test_swebench_repair.py` IN FULL.

## signal contract

### Emits
No new tag. The tests assert the same runtime signals.

### Invariants
- None of the three files calls `best_of_n_correction` or `TopologyBuilder`; each builds a `Topology` from `best_of_n_fragment`.
- `best_of_n_correction` itself stays (a later card removes it once these callers are gone); `best_of_n_fragment` is unchanged.
- Every test passes with its current assertions.

## artifact contract

### Files modified
- `tests/test_best_of_n.py`, `tests/test_joins_449.py`, `tests/test_swebench_repair.py`

### Content assertions
- `grep -rn 'best_of_n_correction\|TopologyBuilder\|b\.producer_kind' tests/test_best_of_n.py tests/test_joins_449.py tests/test_swebench_repair.py` returns nothing.
- Each file builds a `Topology` from `best_of_n_fragment(...)` and runs it.

### Command exit codes
- `.venv/bin/python -m pytest tests/test_best_of_n.py tests/test_joins_449.py tests/test_swebench_repair.py -q` 0, same tests passing.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract

- Each test keeps its current assertions (the best-of-N drafting/judging/selection behaviour, the join in `test_joins_449.py`, the swebench repair path). A per-file `pytest` shows the same tests passing.
- The assert lines are unchanged in content (an assert-line diff against HEAD shows only line shifts), so no test is weakened.

## done criteria

The three files build `Topology` values from `best_of_n_fragment`, call neither `best_of_n_correction` nor `TopologyBuilder`, and pass with their current assertions; the suite, mypy and lint green. `best_of_n_correction` now has no caller, ready for removal in a later card.

## notes

Behaviour-preserving, not byte-identical. `best_of_n_fragment` already carries the drafting/judging loop; the per-test work is composing it into a `Topology` with the right initials/termination and feeding the test's `**kw` to the fragment's parameters — copy `best_of_n_verified.py`'s composition. Do NOT remove `best_of_n_correction` (a later card does, once these callers are gone), and do NOT touch any other file. If a test's `**kw` has no `best_of_n_fragment` parameter equivalent, STOP and report — a finding about the twin's coverage.

## self-review checklist

- [ ] The three files build `Topology` from `best_of_n_fragment`; the grep for `best_of_n_correction`/`TopologyBuilder`/`b.producer_kind` is clean.
- [ ] Every test passes with unchanged assertions (assert-line diff = line shifts only).
- [ ] `best_of_n_correction` left in place for its removal card; suite + mypy + lint green.
```
