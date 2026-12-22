---
id: 042
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 042 — runtime tests import central Topology and Producer modules

## scope

Every test under `tests/runtime/` that still imports `Initial` / `Topology` from `substrate.topology.definition` or `Producer` from `substrate.producer.definition` imports them from `substrate.topology.topology` and `substrate.producer.producer` instead.

## prerequisites

- 041

## context_files

- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/standards/python-form.md`, rules 4 and 12
- `src/substrate/topology/topology.py`, `src/substrate/producer/producer.py`
- Each file under **Files modified**

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Test bodies unchanged; only import lines.

## artifact contract

### Files created

- none

### Files modified

In each file below, apply every replacement that applies (some files need both).

Replace:

```python
from substrate.topology.definition import Initial, Topology
```

with:

```python
from substrate.topology.topology import Initial, Topology
```

Replace:

```python
from substrate.producer.definition import Producer
```

with:

```python
from substrate.producer.producer import Producer
```

Files (11). Not on this card: `test_append_at_rest.py` (044), `test_inject_event.py` (045), `test_external_event.py` (046) — those cards replace the whole file, including these imports.

- `tests/runtime/test_budget_wall_seconds.py` (topology)
- `tests/runtime/test_cancel_before_start.py` (both)
- `tests/runtime/test_cancel_others.py` (both)
- `tests/runtime/test_cancel_producer.py` (topology only — `Producer` already from `producer.producer`)
- `tests/runtime/test_errors_name_the_value.py` (both)
- `tests/runtime/test_liveness.py` (both)
- `tests/runtime/test_producer_timeout_error.py` (topology)
- `tests/runtime/test_resume.py` (both)
- `tests/runtime/test_robustness_failures.py` (topology)
- `tests/runtime/test_run_finalised_is_terminal.py` (both)
- `tests/runtime/test_runtime.py` (both)

### Content assertions

- `sh -c '! git grep -nE "topology\\.definition|producer\\.definition" -- tests/runtime/test_budget_wall_seconds.py tests/runtime/test_cancel_before_start.py tests/runtime/test_cancel_others.py tests/runtime/test_cancel_producer.py tests/runtime/test_errors_name_the_value.py tests/runtime/test_liveness.py tests/runtime/test_producer_timeout_error.py tests/runtime/test_resume.py tests/runtime/test_robustness_failures.py tests/runtime/test_run_finalised_is_terminal.py tests/runtime/test_runtime.py'` exits 0. `git grep` exits 1 when it finds nothing; `!` flips that to 0. The three files 044–046 own still name those paths until those cards.

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check` on every file in **Files modified** returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check` on those files returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_budget_wall_seconds.py tests/runtime/test_cancel_before_start.py tests/runtime/test_cancel_others.py tests/runtime/test_cancel_producer.py tests/runtime/test_errors_name_the_value.py tests/runtime/test_liveness.py tests/runtime/test_producer_timeout_error.py tests/runtime/test_robustness_failures.py tests/runtime/test_runtime.py` returns 0

Do not pytest `test_resume.py` or `test_run_finalised_is_terminal.py` on this card: they still call `resume_event=` / `append_at_rest` until 048–049.

## observation contract

None.

## rules

- 12: uses the central modules named in `FORM-substrate.md`.

## done criteria

No `tests/runtime/` file this card lists names `topology.definition` or `producer.definition`.

## notes

Coverage R3: 044–046 rewrite the three files dropped from this list, including these imports.

## self-review checklist

- [x] Scope is bounded.
- [x] Gradable assertions and commands.
- [x] One repeated retarget (C3).