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

- Pass 6 src built through deletion of `src/substrate/runtime/` (cards 001–024), so nothing re-exports `substrate.runtime.execution`.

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

Files (17). Not on this card: `test_append_at_rest.py` (044), `test_inject_event.py` (045), `test_external_event.py` (046) — those cards replace the whole file, including this import.

- `tests/runtime/test_budget_wall_seconds.py`
- `tests/runtime/test_cancel_before_start.py`
- `tests/runtime/test_cancel_others.py`
- `tests/runtime/test_cancel_producer.py`
- `tests/runtime/test_errors_name_the_value.py`
- `tests/runtime/test_failure_frames.py`
- `tests/runtime/test_hold_resumed_run_start.py`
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

- `sh -c '! git grep -n "substrate.runtime.execution" -- tests/runtime/test_budget_wall_seconds.py tests/runtime/test_cancel_before_start.py tests/runtime/test_cancel_others.py tests/runtime/test_cancel_producer.py tests/runtime/test_errors_name_the_value.py tests/runtime/test_failure_frames.py tests/runtime/test_hold_resumed_run_start.py tests/runtime/test_input_isolation.py tests/runtime/test_liveness.py tests/runtime/test_producer_timeout_error.py tests/runtime/test_resume.py tests/runtime/test_robustness_failures.py tests/runtime/test_robustness_ingestion.py tests/runtime/test_robustness_storage_and_cooldown.py tests/runtime/test_run_finalised_is_terminal.py tests/runtime/test_runtime.py tests/runtime/test_runtime_liveness.py'` exits 0 (no matches). `git grep` exits 1 when it finds nothing; `!` flips that to 0. The three files 044–046 own still name that path until those cards.

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/test_budget_wall_seconds.py tests/runtime/test_cancel_before_start.py tests/runtime/test_cancel_others.py tests/runtime/test_cancel_producer.py tests/runtime/test_errors_name_the_value.py tests/runtime/test_failure_frames.py tests/runtime/test_hold_resumed_run_start.py tests/runtime/test_input_isolation.py tests/runtime/test_liveness.py tests/runtime/test_producer_timeout_error.py tests/runtime/test_resume.py tests/runtime/test_robustness_failures.py tests/runtime/test_robustness_ingestion.py tests/runtime/test_robustness_storage_and_cooldown.py tests/runtime/test_run_finalised_is_terminal.py tests/runtime/test_runtime.py tests/runtime/test_runtime_liveness.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check` on those same paths returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_budget_wall_seconds.py tests/runtime/test_cancel_before_start.py tests/runtime/test_cancel_others.py tests/runtime/test_cancel_producer.py tests/runtime/test_errors_name_the_value.py tests/runtime/test_failure_frames.py tests/runtime/test_input_isolation.py tests/runtime/test_liveness.py tests/runtime/test_producer_timeout_error.py tests/runtime/test_robustness_failures.py tests/runtime/test_robustness_ingestion.py tests/runtime/test_robustness_storage_and_cooldown.py tests/runtime/test_runtime.py tests/runtime/test_runtime_liveness.py` returns 0

Do not pytest `test_hold_resumed_run_start.py`, `test_resume.py`, or `test_run_finalised_is_terminal.py` on this card: they still call `resume_event=`, `inject_event`, or `append_at_rest` until 047–049.

## observation contract

None; pytest is the check.

## rules

- 12: uses the public `Runtime` home fixed in the plan (`topology/runtime.py`).
- 21: tests still call the same public `Runtime` methods.

## done criteria

None of the 17 files this card lists names `substrate.runtime.execution`.

## notes

Later cards retarget other deprecated paths and replace `resume_event` / `append_at_rest`; this card is import-only. Coverage R3: 044–046 rewrite the three files dropped from this list, including the `Runtime` import.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] One concept; one repeated import change across the listed files (checklist C3).