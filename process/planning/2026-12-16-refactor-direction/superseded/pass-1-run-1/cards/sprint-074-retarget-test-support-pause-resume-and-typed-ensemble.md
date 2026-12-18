# Sprint 074 — `tests/support/pause_resume.py` and `tests/support/typed_ensemble.py` import from the part packages

```yaml
---
id: 074
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the one import in `tests/support/pause_resume.py` and the three in `tests/support/typed_ensemble.py` that name an inner module of the `producer`, `predicate` and `view` packages, so each names the package itself. The property to check: neither file contains `producer.definition`, `predicate.definition` or `view.standard`.

## prerequisites

- 047 (`kind_buffer` in `substrate.view`), 048 (`completed` in `substrate.predicate`), 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/support/pause_resume.py` (69 lines)
- `tests/support/typed_ensemble.py` (84 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: one in `pause_resume.py`, three in `typed_ensemble.py`.
- No test is removed, skipped or renamed; neither file holds a test function.
- The two assignments to `__qualname__` in `pause_resume.py` (lines 42–43) stay as they are.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/support/pause_resume.py`
- `tests/support/typed_ensemble.py`

### Steps

1. In `tests/support/pause_resume.py`, change line 7.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

2. In `tests/support/typed_ensemble.py`, change lines 11, 14 and 15. Lines 12 and 13 stay.

   Old line 11, new line 11:

```python
from substrate.producer.definition import Producer
```
```python
from substrate.producer import Producer
```

   Old lines 14–15, new lines 14–15:

```python
from substrate.predicate.definition import completed
from substrate.view.standard import kind_buffer
```
```python
from substrate.predicate import completed
from substrate.view import kind_buffer
```

### Content assertions

- `sh -c "! grep -qE '(producer|predicate)\.definition|view\.standard' tests/support/pause_resume.py tests/support/typed_ensemble.py"` returns 0.
- `grep -c '^from substrate.producer import Producer$' tests/support/pause_resume.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/support/typed_ensemble.py` prints `1`.
- `grep -c '^from substrate.predicate import completed$' tests/support/typed_ensemble.py` prints `1`.
- `grep -c '^from substrate.view import kind_buffer$' tests/support/typed_ensemble.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, tests.support.pause_resume as p, tests.support.typed_ensemble as t; assert p.Producer is substrate.Producer is t.Producer and t.completed is substrate.completed and t.kind_buffer is substrate.kind_buffer"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/support/pause_resume.py tests/support/typed_ensemble.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/support/pause_resume.py tests/support/typed_ensemble.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_resume.py tests/kernel/test_record_runs.py tests/kernel/test_hold_resumed_run_start.py tests/kernel/test_run_finalised_is_terminal.py tests/kernel/test_typed_topology.py tests/record/test_runs_on_a_record.py tests/command_line/test_damaged_record.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- No record changes by design; neither helper is among the twelve run records. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither helper names an inner module of `producer`, `predicate` or `view`, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk. Both are helpers that tests import; the tests in the command list are ones whose source names `pause_resume` or `typed_ensemble` (`grep -rln` over `tests`, run at `888e2f70`).
- `tests/kernel/test_typed_topology.py` imports `tests/support/typed_ensemble.py` and is in the command list for that reason. Its own imports move in sprint 092 and its layout assertions in sprint 121; this card changes neither.
- `mypy` checks `src/substrate` only (`pyproject.toml`, `[tool.mypy] files`), so these two files are covered by `ruff` and by the tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
