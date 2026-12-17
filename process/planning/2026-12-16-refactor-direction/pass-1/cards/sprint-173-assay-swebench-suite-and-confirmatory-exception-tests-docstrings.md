# Sprint 173 — the SWE-bench suite and exception-scope tests open with one plain sentence

```yaml
---
id: 173
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes either file.

## scope

Replace the module docstrings of `research/tests/swebench/test_assay_swebench_suite.py` (which cites sprint 199c) and `research/tests/swebench/test_confirmatory_runner_exception_scope.py` (which cites sprints 169 and 199b and a § mark) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their eight tests.

## prerequisites

- none (deck order: after 172)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/swebench/test_assay_swebench_suite.py` (73 lines)
- `research/tests/swebench/test_confirmatory_runner_exception_scope.py` (89 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; the assertion messages in the test bodies (which still say "Sprint 169" and cite `WORKING_AGREEMENT.md`) are strings, not the docstring, and stay. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/test_assay_swebench_suite.py`
- `research/tests/swebench/test_confirmatory_runner_exception_scope.py`

### Steps

1. In `research/tests/swebench/test_assay_swebench_suite.py`, replace lines 3–10.

   Old:

```python
"""SWE-bench Adapter/Suite wiring — the non-Docker parts. `prepare_swebench_case` (git + Docker) is
env-gated and exercised live; here we prove an Arm builds a topology from a prepared payload and the
Suite assembles + validates, with no I/O.

Sprint 199c (roadmap v2 S7b close): `solver_topology_from_payload` and `swebench_solver_arm`
migrated off the heavy `swebench_solver_topology_with_test_selection` — both now build the
light `swebench_repair_topology`. The pre-Sprint-199c per-file DeprecationWarning filter is
gone; the migration removed the last live callers of the deprecated heavy topology."""
```

   New:

```python
"""Tests that the SWE-bench arms build topologies and the suite assembles, without I/O."""
```

   The file is then 66 lines; the blank line and `from substrate.topology.definition import Topology` follow unchanged.

2. In `research/tests/swebench/test_confirmatory_runner_exception_scope.py`, replace lines 3–26.

   Old:

```python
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

```python
"""Tests that the cell runners catch Exception, never BaseException, and halt on interrupts."""
```

   The file is then 66 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p research/tests/swebench/test_assay_swebench_suite.py` prints `"""Tests that the SWE-bench arms build topologies and the suite assembles, without I/O."""`.
- `sed -n 3p research/tests/swebench/test_confirmatory_runner_exception_scope.py` prints `"""Tests that the cell runners catch Exception, never BaseException, and halt on interrupts."""`.
- `test "$(wc -l < research/tests/swebench/test_assay_swebench_suite.py)" -eq 66 && test "$(wc -l < research/tests/swebench/test_confirmatory_runner_exception_scope.py)" -eq 66` returns 0.
- `sh -c "! grep -qiE 'sprint|§' research/tests/swebench/test_assay_swebench_suite.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import ast; d = ast.get_docstring(ast.parse(open('research/tests/swebench/test_confirmatory_runner_exception_scope.py').read())); assert '\n' not in d and 'Sprint' not in d"` returns 0.
- `head -1 research/tests/swebench/test_assay_swebench_suite.py research/tests/swebench/test_confirmatory_runner_exception_scope.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/test_assay_swebench_suite.py research/tests/swebench/test_confirmatory_runner_exception_scope.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/test_assay_swebench_suite.py research/tests/swebench/test_confirmatory_runner_exception_scope.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_assay_swebench_suite.py research/tests/swebench/test_confirmatory_runner_exception_scope.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: both files are under `research/tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `8 passed` (4 and 4), as at `76feb96b`. No Docker, network or model is used.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 39 and 40 of the list in `DECK-chunk-1.md` (deck Settled 9).
- The "cell runners" of the sentence are `run_suite_with_salvage` in `research/assay/run.py` and `research/scripts/assay_swebench_confirmatory.py`, the two files the tests scan.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
