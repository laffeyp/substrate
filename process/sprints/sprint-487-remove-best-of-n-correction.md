# Sprint 487 — remove best_of_n_correction (stage 11, wave B, removal R1)

```yaml
---
id: 487
status: pending
phase: substrate-refactor-record (sequence stage 11 — builder removal)
pass_kind: architecture
depends_on: [469]
plan: stage-11 wave B removal; design r4:189 (Remove Dead Code)
---
```

## scope

`best_of_n_correction(b, ...)` (`topologies/best_of_n/__init__.py:91`) is a builder FUNCTION whose last live callers were converted to its declaration twin `best_of_n_fragment` in card 469. It is now referenced only by its own definition, a comment (`:269`), and its guard test `tests/test_best_of_n_verified_declared_380.py::test_best_of_n_correction_builder_is_unchanged` (`:70-74`, which asserts `callable(best_of_n_correction)`). Remove the dead code (design r4:189, Remove Dead Code).

- Delete `best_of_n_correction` (the function and its `__all__` entry) from `topologies/best_of_n/__init__.py`. Fix or drop the `:269` comment that names it. Keep `best_of_n_fragment` and everything the committed `best_of_n_verified` record uses.
- Delete the `test_best_of_n_correction_builder_is_unchanged` test from `tests/test_best_of_n_verified_declared_380.py`. Leave the rest of that file (the fragment/declaration checks) intact; confirm the file then names no `TopologyBuilder`/`best_of_n_correction` (drop any now-unused import).

Byte-identical: `best_of_n_correction` backs NO committed record (the `best_of_n_verified` record uses `best_of_n_fragment` via `best_of_n_verified_topology`). The golden master is unaffected.

## prerequisites
- 469 (the three callers converted to `best_of_n_fragment`).

## context_files
Read in full: `../sdd-kit-3/AGENTS.md` (only); `src/substrate/topologies/best_of_n/__init__.py` IN FULL (`best_of_n_correction`, `best_of_n_fragment`, `__all__`, the `:269` comment); `tests/test_best_of_n_verified_declared_380.py` IN FULL; and `grep -rn 'best_of_n_correction' src/substrate tests` to confirm nothing else references it.

## signal contract
### Emits
No new tag. Every committed record is byte-identical.
### Invariants
- `best_of_n_correction` is gone (function + `__all__` entry); `best_of_n_fragment` and the `best_of_n_verified` record are unchanged.
- `tests/test_best_of_n_verified_declared_380.py` names no `TopologyBuilder`/`best_of_n_correction`; its other tests pass unchanged.

## artifact contract
### Files modified
- `src/substrate/topologies/best_of_n/__init__.py`, `tests/test_best_of_n_verified_declared_380.py`
### Content assertions
- `grep -rn 'best_of_n_correction' src/substrate tests` returns only historical comments/docstrings, no live def/`__all__`/import/call/test.
### Command exit codes
- `.venv/bin/python -m pytest tests/test_best_of_n_verified_declared_380.py tests/test_golden_master_18_360.py -q` 0, golden master byte-identical, no record regenerated.
- `.venv/bin/python -m pytest -m "not realmodel" -q` 0 failures.
- `mypy` clean; `lint-imports` 2 kept; `ruff` clean.

## observation contract
- `best_of_n_verified` still runs and records byte-identically (golden master); the remaining tests in `test_best_of_n_verified_declared_380.py` pass with unchanged assertions (assert-line diff on that file = only the removed guard test).

## done criteria
`best_of_n_correction` and its guard test are removed; `best_of_n_fragment` and the record are untouched; the golden master and suites green. One builder reference fewer toward the done-when.

## notes
If removing `best_of_n_correction` breaks any reference other than its guard test, STOP and report (469 should have cleared the callers). Do NOT touch the `TopologyBuilder` class, the adapter, `best_of_n_fragment`, or any other test file. This is a bounded dead-code removal.

## self-review checklist
- [ ] `best_of_n_correction` (function + `__all__`) removed; `:269` comment fixed/dropped; `best_of_n_fragment` kept.
- [ ] The guard test removed; `test_best_of_n_verified_declared_380.py` names no builder; its other tests pass.
- [ ] Golden master byte-identical; suite + mypy + lint green.
```
