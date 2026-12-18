---
id: 432
status: pending
phase: 1
pass_kind: docs
---

# Sprint 432 — finish the failed-producer and cell-timeout tests

## scope

Finish `research/tests/swebench/test_log_projection_oracle_producer_failed.py` and `research/tests/swebench/test_per_cell_timeout.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/swebench/test_log_projection_oracle_producer_failed.py`
- `research/tests/swebench/test_per_cell_timeout.py`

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

- `research/tests/swebench/test_log_projection_oracle_producer_failed.py`
- `research/tests/swebench/test_per_cell_timeout.py`

### Edits

**`research/tests/swebench/test_log_projection_oracle_producer_failed.py`**, lines 3–23. Old:

```
"""Sprint 200a (roadmap v2 S9 close): `SwebenchLogProjectionOracle` distinguishes
essential-producer failure from Draft-Exhausted at the row level.

The S9 wire-check surfaced two `tool_loop_container` cells whose `solve` producer died
of `docker rc=125` on Apple Silicon. The pre-Sprint-200a oracle returned
`Verdict.FAIL, reason=""` for both — indistinguishable from an honest "arm produced no
patch to grade" outcome. The report reads the row, so mechanism failures counted as arm
failures. Sprint 200a scans for `substrate.ProducerFailed` on `solve`/`grader` and
surfaces `Verdict.NO_VERDICT` with the reason classified via `classify_reason_string`.

Tests pin the row-level distinction:
- ProducerFailed on `solve` with docker error → NO_VERDICT, reason=docker_error.
- ProducerFailed on `grader` with git error → NO_VERDICT, reason=git_error.
- ProducerFailed on a non-essential producer (`localize` say) → NOT the trigger; the
  no-grade fallback still fires FAIL. Only `solve` and `grader` count.
- No ProducerFailed AND no GradeResult → FAIL with the no-grade detail (backward compat).
- GradeResult present takes precedence over any ProducerFailed on the record (a grader
  that fired after a slot-N solve failed still counts).
- The runner's `_classify_cell_error` routes through the same `classify_reason_string`
  helper — one source of truth.
"""
```

New:

```
"""Tests how the log-projection oracle grades failed producers and classifies their errors."""
```

**`research/tests/swebench/test_per_cell_timeout.py`**, lines 3–14. Old:

```
"""Sprint 198 (roadmap v2 S8): the confirmatory runner's per-cell wall-clock derives from
the per-repo timeout table (`assay/swebench_timeouts.json`), capped by `RUN_TIMEOUT`.

`timeout_for_instance(instance_id)` at `assay/swebench.py:107` reads the table and returns
the wall-clock deadline for one instance. Sprint 198 uses it at the runner's
`asyncio.wait_for` boundary. Pin the semantics:

- A repo present in the table gets its declared timeout.
- A repo absent from the table falls back to the default (`_DEFAULT_TIMEOUT_SECONDS`, 60 min).
- The runner caps at `RUN_TIMEOUT` — an operator setting `SWEBENCH_RUN_TIMEOUT=600` gets 600 max
  even for sympy.
"""
```

New:

```
"""Tests the per-repository timeout table and its use in the confirmatory runner."""
```

### Content assertions

- `grep -qxF '"""Tests how the log-projection oracle grades failed producers and classifies their errors."""' research/tests/swebench/test_log_projection_oracle_producer_failed.py`
- `grep -qxF '"""Tests the per-repository timeout table and its use in the confirmatory runner."""' research/tests/swebench/test_per_cell_timeout.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" research/tests/swebench/test_log_projection_oracle_producer_failed.py research/tests/swebench/test_per_cell_timeout.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/test_log_projection_oracle_producer_failed.py research/tests/swebench/test_per_cell_timeout.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/test_log_projection_oracle_producer_failed.py research/tests/swebench/test_per_cell_timeout.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/tests/swebench/test_log_projection_oracle_producer_failed.py research/tests/swebench/test_per_cell_timeout.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_log_projection_oracle_producer_failed.py research/tests/swebench/test_per_cell_timeout.py` returns 0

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
