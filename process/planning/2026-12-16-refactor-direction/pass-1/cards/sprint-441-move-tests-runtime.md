# Sprint 441 — the runtime's tests move to `tests/runtime/`

---
id: 441
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move the 24 files the form gives to `tests/runtime/` out of `tests/kernel/`, and change the four imports the move breaks. The checkable property: pytest collects 144 tests from these files before the move and 144 from `tests/runtime` after it, and they pass.

## prerequisites

- cards 001–435

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Tests (rule 10)"
- `tests/kernel/test_robustness_failures.py`, `tests/kernel/test_robustness_ingestion.py`, `tests/kernel/test_robustness_storage_and_cooldown.py`, `tests/record/test_damage_inside_a_record.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no test is removed, skipped or weakened
- no line changes except the four imports below

## artifact contract

### Files created

- none

### Files modified

- 24 files move from `tests/kernel/` to `tests/runtime/`
- `tests/record/test_damage_inside_a_record.py`

### Edits

**1.** Before the move, this returns 0:

```sh
sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/kernel/test_append_at_rest.py tests/kernel/test_budget.py tests/kernel/test_budget_wall_seconds.py tests/kernel/test_cancel_before_start.py tests/kernel/test_cancel_others.py tests/kernel/test_cancel_producer.py tests/kernel/test_errors_name_the_value.py tests/kernel/test_external_event.py tests/kernel/test_failure_frames.py tests/kernel/test_hold_resumed_run_start.py tests/kernel/test_inject_event.py tests/kernel/test_input_isolation.py tests/kernel/test_lifecycle_structs.py tests/kernel/test_liveness.py tests/kernel/test_producer_timeout_error.py tests/kernel/test_resume.py tests/kernel/test_robustness_failures.py tests/kernel/test_robustness_ingestion.py tests/kernel/test_robustness_storage_and_cooldown.py tests/kernel/test_run_finalised_is_terminal.py tests/kernel/test_runtime.py tests/kernel/test_runtime_liveness.py tests/kernel/test_subscription_index.py | grep -c "::")" = 144'
```

**2.** Move:

```sh
mkdir -p tests/runtime
git mv tests/kernel/robustness_topologies.py tests/kernel/test_append_at_rest.py tests/kernel/test_budget.py tests/kernel/test_budget_wall_seconds.py tests/kernel/test_cancel_before_start.py tests/kernel/test_cancel_others.py tests/kernel/test_cancel_producer.py tests/kernel/test_errors_name_the_value.py tests/kernel/test_external_event.py tests/kernel/test_failure_frames.py tests/kernel/test_hold_resumed_run_start.py tests/kernel/test_inject_event.py tests/kernel/test_input_isolation.py tests/kernel/test_lifecycle_structs.py tests/kernel/test_liveness.py tests/kernel/test_producer_timeout_error.py tests/kernel/test_resume.py tests/kernel/test_robustness_failures.py tests/kernel/test_robustness_ingestion.py tests/kernel/test_robustness_storage_and_cooldown.py tests/kernel/test_run_finalised_is_terminal.py tests/kernel/test_runtime.py tests/kernel/test_runtime_liveness.py tests/kernel/test_subscription_index.py tests/runtime/
```

**3.** In `tests/runtime/test_robustness_failures.py`, `tests/runtime/test_robustness_ingestion.py` and `tests/runtime/test_robustness_storage_and_cooldown.py`, one line each (lines 14, 15 and 10 before cards 236–238), old:

```python
from tests.kernel.robustness_topologies import (
```

New:

```python
from tests.runtime.robustness_topologies import (
```

**4.** In `tests/record/test_damage_inside_a_record.py` (line 27 before card 257), old:

```python
from tests.kernel.test_append_at_rest import Note
```

New:

```python
from tests.runtime.test_append_at_rest import Note
```

### Content assertions

Each returns 0.

- `sh -c 'test "$(git ls-files tests/runtime | wc -l | tr -d " ")" = 24'`
- `sh -c '! git grep -nE "tests\.kernel" -- "*.py"'`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `sh -c 'test "$(uv run --locked --extra dev --python 3.12 pytest --collect-only -q tests/runtime | grep -c "::")" = 144'`
- `RUN ruff check tests/runtime tests/record/test_damage_inside_a_record.py`
- `RUN ruff format --check tests/runtime tests/record/test_damage_inside_a_record.py`
- `RUN ruff check --config ruff-form.toml tests/runtime tests/record/test_damage_inside_a_record.py`
- `RUN pytest tests/runtime tests/record/test_damage_inside_a_record.py`

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The runtime's tests sit in `tests/runtime/`, 144 are collected, and all pass.

## notes

More than two files move: it is one concept, and the imports would break between smaller cards. `test_failure_frames.py` and `test_resume.py` find `tests/fixtures/` from `parents[1]`, and the new folder has the same depth, so those lines stay. `test_errors_name_the_value.py` reaches the source through the `repository_root` fixture.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] One concept; a folder move may exceed two files.
