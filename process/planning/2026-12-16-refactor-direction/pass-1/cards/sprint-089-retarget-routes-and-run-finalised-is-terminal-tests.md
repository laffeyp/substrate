# Sprint 089 — `tests/kernel/test_routes.py` and `tests/kernel/test_run_finalised_is_terminal.py` import from the new places

```yaml
---
id: 089
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the import in `tests/kernel/test_routes.py` that names `substrate.producer.definition`, and the two in `tests/kernel/test_run_finalised_is_terminal.py` that name `substrate._support.kinds` or `substrate.producer.definition`, so each names the module that holds the thing when pass 1 ends: `substrate.producer` and `substrate.event`. The property to check: neither file contains `substrate._support` or `producer.definition`, and both still collect and pass the same six tests.

## prerequisites

- 002 (`RUN_FINALISED`, `RUN_STARTED` in `substrate.event`)
- 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_routes.py` (105 lines)
- `tests/kernel/test_run_finalised_is_terminal.py` (147 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change; each file keeps its line count (105 and 147).
- No test is removed, skipped or renamed: `test_routes.py` keeps its two test functions, `test_run_finalised_is_terminal.py` its four.
- In `test_run_finalised_is_terminal.py`, line 14, `from substrate.runtime.external_event import append_at_rest`, stays: `append_at_rest` is defined in that module ("Chunk 1c corrections", 4). Lines 13 and 16–20 stay.
- In `test_routes.py`, lines 9–15 and 17 (`from substrate.route import Route, Slot`) stay.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_routes.py`
- `tests/kernel/test_run_finalised_is_terminal.py`

### Steps

1. In `tests/kernel/test_routes.py`, change line 16.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

2. In `tests/kernel/test_run_finalised_is_terminal.py`, change line 12.

   Old:

```python
from substrate._support.kinds import RUN_FINALISED, RUN_STARTED
```

   New:

```python
from substrate.event import RUN_FINALISED, RUN_STARTED
```

3. In the same file, change line 15.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.definition' tests/kernel/test_routes.py tests/kernel/test_run_finalised_is_terminal.py"` returns 0.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_routes.py` prints `1`.
- `grep -c '^from substrate.event import RUN_FINALISED, RUN_STARTED$' tests/kernel/test_run_finalised_is_terminal.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_run_finalised_is_terminal.py` prints `1`.
- `grep -c '^from substrate.runtime.external_event import append_at_rest$' tests/kernel/test_run_finalised_is_terminal.py` prints `1`.
- `test "$(wc -l < tests/kernel/test_routes.py)" -eq 105 && test "$(wc -l < tests/kernel/test_run_finalised_is_terminal.py)" -eq 147` returns 0.
- `grep -cE '^(async )?def test_' tests/kernel/test_routes.py` prints `2`; the same for `tests/kernel/test_run_finalised_is_terminal.py` prints `4`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_routes.py tests/kernel/test_run_finalised_is_terminal.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_routes.py tests/kernel/test_run_finalised_is_terminal.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_routes.py tests/kernel/test_run_finalised_is_terminal.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_routes.py tests/kernel/test_run_finalised_is_terminal.py -q` reports `6 passed`.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither test file names `substrate._support` or `producer.definition`, both pass their six tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
