# Sprint 086 — `tests/kernel/test_producer_runs_from_declaration.py` and `tests/kernel/test_producer_timeout_error.py` import from the new places

```yaml
---
id: 086
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the two imports in `tests/kernel/test_producer_runs_from_declaration.py` that name `substrate._support.contracts` or `substrate.producer.definition`, and the two in `tests/kernel/test_producer_timeout_error.py` that name `substrate._support.kinds` or `substrate.producer.definition`, so each names the module that holds the thing when pass 1 ends: `substrate.producer` and `substrate.event`. The property to check: neither file contains `substrate._support` or `producer.definition`, and both still collect and pass the same five tests.

## prerequisites

- 002 (`PRODUCER_FAILED` in `substrate.event`)
- 007 (`ProducerFactory` beside `Producer`), 051 (both in the package `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_producer_runs_from_declaration.py` (76 lines)
- `tests/kernel/test_producer_timeout_error.py` (67 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change; each file keeps its line count (76 and 67).
- No test is removed, skipped or renamed: `test_producer_runs_from_declaration.py` keeps its three test functions, `test_producer_timeout_error.py` its two.
- In `test_producer_timeout_error.py`, line 23, `from substrate.topology.registration import Budget, Cap`, stays: `Budget` and `Cap` are defined in `topology/registration.py`, which keeps its place ("Chunk 1c corrections", 4). Lines 21–22 and 24–25 stay.
- In `test_producer_runs_from_declaration.py`, lines 15 and 17–19 stay.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_producer_runs_from_declaration.py`
- `tests/kernel/test_producer_timeout_error.py`

### Steps

1. In `tests/kernel/test_producer_runs_from_declaration.py`, change line 16.

   Old:

```python
from substrate._support.contracts import ProducerFactory
```

   New:

```python
from substrate.producer import ProducerFactory
```

2. In the same file, change line 20.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

3. In `tests/kernel/test_producer_timeout_error.py`, change line 20.

   Old:

```python
from substrate._support.kinds import PRODUCER_FAILED
```

   New:

```python
from substrate.event import PRODUCER_FAILED
```

4. In the same file, change line 26.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.definition' tests/kernel/test_producer_runs_from_declaration.py tests/kernel/test_producer_timeout_error.py"` returns 0.
- `grep -c '^from substrate.producer import ProducerFactory$' tests/kernel/test_producer_runs_from_declaration.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_producer_runs_from_declaration.py` prints `1`.
- `grep -c '^from substrate.event import PRODUCER_FAILED$' tests/kernel/test_producer_timeout_error.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_producer_timeout_error.py` prints `1`.
- `grep -c '^from substrate.topology.registration import Budget, Cap$' tests/kernel/test_producer_timeout_error.py` prints `1`.
- `test "$(wc -l < tests/kernel/test_producer_runs_from_declaration.py)" -eq 76 && test "$(wc -l < tests/kernel/test_producer_timeout_error.py)" -eq 67` returns 0.
- `grep -cE '^(async )?def test_' tests/kernel/test_producer_runs_from_declaration.py` prints `3`; the same for `tests/kernel/test_producer_timeout_error.py` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_producer_runs_from_declaration.py tests/kernel/test_producer_timeout_error.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_producer_runs_from_declaration.py tests/kernel/test_producer_timeout_error.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_producer_runs_from_declaration.py tests/kernel/test_producer_timeout_error.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_producer_runs_from_declaration.py tests/kernel/test_producer_timeout_error.py -q` reports `5 passed`.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither test file names `substrate._support` or `producer.definition`, both pass their five tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- `ProducerFactory` is importable from `substrate.producer` but is not in its `__all__` ("Chunk 1b corrections", what chunks 1c and 1d need). A test module that imports it is not checked by `mypy` (`files = ["src/substrate"]`), and `ruff` does not check re-export rules, so the import is clean under every gate.
- Lines 16 and 20 of `test_producer_runs_from_declaration.py` stay two statements, one for each changed line ("Chunk 1c corrections", 6).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
