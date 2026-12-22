---
id: 041
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 041 — runtime tests import Runtime from topology

## scope

Every file under `tests/runtime/` that still says `from substrate.runtime.execution import Runtime` imports `Runtime` from `substrate.topology.runtime` instead. Behavior of the tests is unchanged.

## prerequisites

- Pass 6 src built through deletion of `src/substrate/runtime/` (cards 001–040), so nothing re-exports `substrate.runtime.execution`.

## context_files

- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/standards/python-form.md`, rules 10 and 12
- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/sdd-kit-3/AGENTS.md`
- `src/substrate/topology/runtime.py`
- Each file listed under **Files modified**

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test body changes in this card; only the `Runtime` import line in each listed file.

## artifact contract

### Files created

- none

### Files modified

Replace in each file the line:

```python
from substrate.runtime.execution import Runtime
```

with:

```python
from substrate.topology.runtime import Runtime
```

Files (20):

- `tests/runtime/test_append_at_rest.py`
- `tests/runtime/test_budget_wall_seconds.py`
- `tests/runtime/test_cancel_before_start.py`
- `tests/runtime/test_cancel_others.py`
- `tests/runtime/test_cancel_producer.py`
- `tests/runtime/test_errors_name_the_value.py`
- `tests/runtime/test_external_event.py`
- `tests/runtime/test_failure_frames.py`
- `tests/runtime/test_hold_resumed_run_start.py`
- `tests/runtime/test_inject_event.py`
- `tests/runtime/test_input_isolation.py`
- `tests/runtime/test_liveness.py`
- `tests/runtime/test_producer_timeout_error.py`
- `tests/runtime/test_resume.py`
- `tests/runtime/test_robustness_failures.py`
- `tests/runtime/test_robustness_ingestion.py`
- `tests/runtime/test_robustness_storage_and_cooldown.py`
- `tests/runtime/test_run_finalised_is_terminal.py`
- `tests/runtime/test_runtime.py`
- `tests/runtime/test_runtime_liveness.py`

### Content assertions

- `sh -c '! git grep -n "substrate.runtime.execution" -- tests/runtime/'` exits 1 (no matches).

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/test_append_at_rest.py tests/runtime/test_budget_wall_seconds.py tests/runtime/test_cancel_before_start.py tests/runtime/test_cancel_others.py tests/runtime/test_cancel_producer.py tests/runtime/test_errors_name_the_value.py tests/runtime/test_external_event.py tests/runtime/test_failure_frames.py tests/runtime/test_hold_resumed_run_start.py tests/runtime/test_inject_event.py tests/runtime/test_input_isolation.py tests/runtime/test_liveness.py tests/runtime/test_producer_timeout_error.py tests/runtime/test_resume.py tests/runtime/test_robustness_failures.py tests/runtime/test_robustness_ingestion.py tests/runtime/test_robustness_storage_and_cooldown.py tests/runtime/test_run_finalised_is_terminal.py tests/runtime/test_runtime.py tests/runtime/test_runtime_liveness.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check` on those same paths returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/` returns 0

## observation contract

None; pytest is the check.

## rules

- 12: uses the public `Runtime` home fixed in the plan (`topology/runtime.py`).
- 21: tests still call the same public `Runtime` methods.

## done criteria

No file under `tests/runtime/` names `substrate.runtime.execution`.

## notes

Later cards retarget other deprecated paths and replace `resume_event` / `append_at_rest`; this card is import-only.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] One concept; one repeated import change across the listed files (checklist C3).