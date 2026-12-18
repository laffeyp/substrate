# Sprint 104 — `tests/record/test_runs_on_a_record.py` and `tests/record/test_sidecar.py` import from the new places

```yaml
---
id: 104
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the import in `tests/record/test_runs_on_a_record.py` that names `substrate._support.kinds`, and the import in `tests/record/test_sidecar.py` that names `substrate.producer.definition`, so each names the module that holds the thing when pass 1 ends: `substrate.event` and `substrate.producer`. The property to check: neither file contains `substrate._support` or `producer.definition`, and both still collect and pass the same thirteen tests.

## prerequisites

- 002 (`RUN_FINALISED`, `RUN_STARTED`, `RunStatus` in `substrate.event`)
- 051 (`Producer` in `substrate.producer`)
- 074 (`tests/support/pause_resume.py`, which `test_runs_on_a_record.py` imports, is already retargeted; this card needs nothing from it)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/test_runs_on_a_record.py` (173 lines)
- `tests/record/test_sidecar.py` (101 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the two import lines below change; each file keeps its line count (173 and 101).
- No test is removed, skipped or renamed: `test_runs_on_a_record.py` keeps its nine test functions, `test_sidecar.py` its four.
- In `test_runs_on_a_record.py`, line 11, `from substrate.runtime.external_event import append_at_rest`, stays: `append_at_rest` is defined there ("Chunk 1c corrections", 4). Lines 13–19 stay.
- In `test_sidecar.py`, lines 15–20 and 22–23 stay.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_runs_on_a_record.py`
- `tests/record/test_sidecar.py`

### Steps

1. In `tests/record/test_runs_on_a_record.py`, change line 12.

   Old:

```python
from substrate._support.kinds import RUN_FINALISED, RUN_STARTED, RunStatus
```

   New:

```python
from substrate.event import RUN_FINALISED, RUN_STARTED, RunStatus
```

2. In `tests/record/test_sidecar.py`, change line 21.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.definition' tests/record/test_runs_on_a_record.py tests/record/test_sidecar.py"` returns 0.
- `grep -c '^from substrate.event import RUN_FINALISED, RUN_STARTED, RunStatus$' tests/record/test_runs_on_a_record.py` prints `1`.
- `grep -c '^from substrate.runtime.external_event import append_at_rest$' tests/record/test_runs_on_a_record.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/record/test_sidecar.py` prints `1`.
- `test "$(wc -l < tests/record/test_runs_on_a_record.py)" -eq 173 && test "$(wc -l < tests/record/test_sidecar.py)" -eq 101` returns 0.
- `grep -cE '^(async )?def test_' tests/record/test_runs_on_a_record.py` prints `9`; the same for `tests/record/test_sidecar.py` prints `4`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_runs_on_a_record.py tests/record/test_sidecar.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_runs_on_a_record.py tests/record/test_sidecar.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_runs_on_a_record.py tests/record/test_sidecar.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_runs_on_a_record.py tests/record/test_sidecar.py -q` reports `13 passed`.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither test file names `substrate._support` or `producer.definition`, both pass their thirteen tests, and every command above returns 0.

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
