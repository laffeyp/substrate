---
id: 420
status: pending
phase: 1
pass_kind: docs
---

# Sprint 420 — finish the cell-runner tests

## scope

Finish `research/tests/assay/test_run_suite_with_salvage.py` and `research/tests/swebench/test_confirmatory_runner_exception_scope.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/assay/test_run_suite_with_salvage.py`
- `research/tests/swebench/test_confirmatory_runner_exception_scope.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test, import or assertion changes.
- Both files stay in their folder.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/test_run_suite_with_salvage.py`
- `research/tests/swebench/test_confirmatory_runner_exception_scope.py`

### Edits

**`research/tests/assay/test_run_suite_with_salvage.py`**, lines 3–20. Old:

```
"""Sprint 199 (roadmap v2 S7a): the generic per-cell orchestrator `run_suite_with_salvage`.

The confirmatory SWE-bench runner has grown to 1045 lines because every generic piece — cell
concurrency, salvage short-circuit, per-cell wall-clock, typed exception classification,
row-write serialization — was written inline. Sprint 199 lifts that into `assay/run.py` so
Sprint 199b (roadmap v2 S7b) can rewrite the runner around it in ~350 lines.

Tests pin the extracted contract:
- Every triple runs; outcomes carry (arm, case, trial, source, root, ...).
- A cell whose record already sits under `salvage_dir` regrades WITHOUT calling the topology
  (source="salvage", usage=_ZERO, elapsed=0).
- A cell that raises past the classifier's halt gate stops the sweep with the original traceback.
- A cell that raises with halt=False becomes an ERROR outcome and the sweep continues.
- Per-cell `PerCellBudget.time_s` trips `asyncio.wait_for` — the timeout raises TimeoutError
  the classifier maps to (`timed_out`, halt=False), so the sweep continues past the flake.
- `on_outcome` fires exactly once per completed cell (RUN + SALVAGE + ERROR).
- `skip(arm, case, trial)` bypasses a triple entirely; skipped triples are not in the returned list.
"""
```

New:

```
"""Tests run_suite_with_salvage: salvage, error classes, budgets, hook, skip and concurrency."""
```

**`research/tests/swebench/test_confirmatory_runner_exception_scope.py`**, lines 3–26. Old:

```
"""Regression pin for Sprint 169 (F2 fold), updated Sprint 199b: the cell-execution
catch stays narrowed to `Exception`, never widened back to `BaseException`.

Sprint 199b moved the catch site out of the confirmatory runner and into
`assay.run.run_suite_with_salvage` — the extracted generic per-cell orchestrator that
`research/scripts/assay_swebench_confirmatory.py` now consumes. The invariant is unchanged
(WORKING_AGREEMENT.md § "SWE-bench external substrates"); the pin follows the code
to its new file.

`BaseException` catches `KeyboardInterrupt`, `SystemExit`, and
`asyncio.CancelledError`; even though `_classify_cell_error` routes each to a
halt-and-re-raise via the unclassified-fallback, catching `BaseException` at the
loop boundary is a foot-gun any future extension to the fallback substring matches
could silently corrupt into a NO_VERDICT row instead of an unwind.

Three pins:
1. Source scan on `assay/run.py`: `run_suite_with_salvage` catches `except Exception`
   at the RUN and SALVAGE branches, never `except BaseException`.
2. Source scan on the runner: no `except BaseException as` anywhere (the invariant
   also constrains any new catch a runner might add for prep / preflight / batch grade).
3. Classifier contract: `classify_cell_error(KeyboardInterrupt())` returns halt=True,
   so a KeyboardInterrupt reaching the classifier propagates rather than becoming a
   data row.
"""
```

New:

```
"""Tests that the cell runners catch Exception, never BaseException, and halt on interrupts."""
```

### Content assertions

- `grep -qxF '"""Tests run_suite_with_salvage: salvage, error classes, budgets, hook, skip and concurrency."""' research/tests/assay/test_run_suite_with_salvage.py`
- `grep -qxF '"""Tests that the cell runners catch Exception, never BaseException, and halt on interrupts."""' research/tests/swebench/test_confirmatory_runner_exception_scope.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" research/tests/assay/test_run_suite_with_salvage.py research/tests/swebench/test_confirmatory_runner_exception_scope.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/test_run_suite_with_salvage.py research/tests/swebench/test_confirmatory_runner_exception_scope.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/test_run_suite_with_salvage.py research/tests/swebench/test_confirmatory_runner_exception_scope.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/tests/assay/test_run_suite_with_salvage.py research/tests/swebench/test_confirmatory_runner_exception_scope.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_run_suite_with_salvage.py research/tests/swebench/test_confirmatory_runner_exception_scope.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
