# Sprint 102 — `tests/record/test_record_read_model.py` and `tests/record/test_record_sources_agree.py` import from the new places

```yaml
---
id: 102
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the seven imports in `tests/record/test_record_read_model.py` that name `substrate.view.standard`, `substrate._support.limits`, `substrate._support.kinds`, `substrate.producer.definition`, `substrate.view.definition`, `substrate._support.names` or `substrate._support.errors`, and the one in `tests/record/test_record_sources_agree.py` that names `substrate.view.standard`, so each names the module that holds the thing when pass 1 ends: `substrate.view`, `substrate.limits`, `substrate.event`, `substrate.producer`, `substrate.names`, `substrate.exceptions`. The property to check: neither file contains `substrate._support`, `producer.definition`, `view.definition` or `view.standard`, and both still collect and pass the same fifteen tests.

## prerequisites

- 001 (`ProducerNotFound` in `substrate.exceptions`), 002 (`LIFECYCLE_KINDS` in `substrate.event`), 003 (`BLOB_THRESHOLD_BYTES` in `substrate.limits`), 004 (`ViewName` in `substrate.names`)
- 046 (`View`), 047 (`PerKindLatest`, `KindCount` in `substrate.view`), 051 (`Producer` in `substrate.producer`)
- 075 (`tests/record/support.py`, which both files import, is already retargeted; this card needs nothing from it)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/test_record_read_model.py` (181 lines)
- `tests/record/test_record_sources_agree.py` (76 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change; each file keeps its line count (181 and 76).
- No test is removed, skipped or renamed: `test_record_read_model.py` keeps its six test functions, `test_record_sources_agree.py` its three (two parametrized over the four committed records).
- In `test_record_read_model.py`, lines 15–21, 25, 27 and 31–40 stay; `substrate.runtime.lifecycle_events` (lines 31–37) does not move. In `test_record_sources_agree.py`, lines 16–20 and 22–23 stay.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_record_read_model.py`
- `tests/record/test_record_sources_agree.py`

### Steps

1. In `tests/record/test_record_read_model.py`, change lines 22–24.

   Old:

```python
from substrate.view.standard import PerKindLatest
from substrate._support.limits import BLOB_THRESHOLD_BYTES
from substrate._support.kinds import LIFECYCLE_KINDS
```

   New:

```python
from substrate.view import PerKindLatest
from substrate.limits import BLOB_THRESHOLD_BYTES
from substrate.event import LIFECYCLE_KINDS
```

2. In the same file, change line 26.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

3. In the same file, change lines 28–30.

   Old:

```python
from substrate.view.definition import View
from substrate._support.names import ViewName
from substrate._support.errors import ProducerNotFound
```

   New:

```python
from substrate.view import View
from substrate.names import ViewName
from substrate.exceptions import ProducerNotFound
```

4. In `tests/record/test_record_sources_agree.py`, change line 21.

   Old:

```python
from substrate.view.standard import KindCount
```

   New:

```python
from substrate.view import KindCount
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.definition|view\.definition|view\.standard' tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py"` returns 0.
- `grep -c '^from substrate.view import PerKindLatest$' tests/record/test_record_read_model.py` prints `1`.
- `grep -c '^from substrate.limits import BLOB_THRESHOLD_BYTES$' tests/record/test_record_read_model.py` prints `1`.
- `grep -c '^from substrate.event import LIFECYCLE_KINDS$' tests/record/test_record_read_model.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/record/test_record_read_model.py` prints `1`.
- `grep -c '^from substrate.view import View$' tests/record/test_record_read_model.py` prints `1`.
- `grep -c '^from substrate.names import ViewName$' tests/record/test_record_read_model.py` prints `1`.
- `grep -c '^from substrate.exceptions import ProducerNotFound$' tests/record/test_record_read_model.py` prints `1`.
- `grep -c '^from substrate.view import KindCount$' tests/record/test_record_sources_agree.py` prints `1`.
- `test "$(wc -l < tests/record/test_record_read_model.py)" -eq 181 && test "$(wc -l < tests/record/test_record_sources_agree.py)" -eq 76` returns 0.
- `grep -cE '^(async )?def test_' tests/record/test_record_read_model.py` prints `6`; the same for `tests/record/test_record_sources_agree.py` prints `3`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py -q` reports `15 passed`: six, and nine cases from three functions. Both files read the committed records through `tests/record/support.py`; none changes.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither test file names `substrate._support` or an inner module of `producer/` or `view/`, both pass their fifteen tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- `test_record_read_model.py` keeps two separate `from substrate.view import ...` lines (22 and 28), one statement per changed line ("Chunk 1c corrections", 6).
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
