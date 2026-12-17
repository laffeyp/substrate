# Sprint 101 — `tests/record/test_read_range.py` and `tests/record/test_record_integrity.py` import from the new places

```yaml
---
id: 101
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the import in `tests/record/test_read_range.py` that names `substrate._support.errors`, and the four in `tests/record/test_record_integrity.py` that name `substrate._support.kinds`, `substrate._support.errors`, `substrate._support.limits` or `substrate.producer.definition`, so each names the module that holds the thing when pass 1 ends: `substrate.exceptions`, `substrate.event`, `substrate.limits`, `substrate.producer`. The property to check: neither file contains `substrate._support` or `producer.definition`, and both still collect and pass the same eleven tests.

## prerequisites

- 001 (`RecordGapError`, `FrameTooLargeError` in `substrate.exceptions`), 002 (`PRODUCER_COMPLETED`, `PRODUCER_STARTED`, `RUN_STARTED`, `RunStatus`, `TERMINATION_MATCHED` in `substrate.event`), 003 (`BLOB_THRESHOLD_BYTES` in `substrate.limits`)
- 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/test_read_range.py` (106 lines)
- `tests/record/test_record_integrity.py` (197 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change; each file keeps its line count (106 and 197).
- No test is removed, skipped or renamed: `test_read_range.py` keeps its four test functions, `test_record_integrity.py` its seven.
- In `test_record_integrity.py`, the five names inside the parentheses of lines 25–31 (lines 26–30) stay as they are, and so do lines 33–39, 41 and 43–45 and the function-local import at line 97. In `test_read_range.py`, lines 12 and 14–17 stay.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_read_range.py`
- `tests/record/test_record_integrity.py`

### Steps

1. In `tests/record/test_read_range.py`, change line 13.

   Old:

```python
from substrate._support.errors import RecordGapError
```

   New:

```python
from substrate.exceptions import RecordGapError
```

2. In `tests/record/test_record_integrity.py`, change line 25, the first line of a parenthesised import of five names that closes with `)` at line 31. Lines 26–31 stay.

   Old:

```python
from substrate._support.kinds import (
```

   New:

```python
from substrate.event import (
```

3. In the same file, change line 32.

   Old:

```python
from substrate._support.errors import FrameTooLargeError
```

   New:

```python
from substrate.exceptions import FrameTooLargeError
```

4. In the same file, change line 40.

   Old:

```python
from substrate._support.limits import BLOB_THRESHOLD_BYTES
```

   New:

```python
from substrate.limits import BLOB_THRESHOLD_BYTES
```

5. In the same file, change line 42.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.definition' tests/record/test_read_range.py tests/record/test_record_integrity.py"` returns 0.
- `grep -c '^from substrate.exceptions import RecordGapError$' tests/record/test_read_range.py` prints `1`.
- `sed -n '25p' tests/record/test_record_integrity.py` prints `from substrate.event import (`.
- `sed -n '31p' tests/record/test_record_integrity.py` prints `)`.
- `grep -c '^from substrate.exceptions import FrameTooLargeError$' tests/record/test_record_integrity.py` prints `1`.
- `grep -c '^from substrate.limits import BLOB_THRESHOLD_BYTES$' tests/record/test_record_integrity.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/record/test_record_integrity.py` prints `1`.
- `test "$(wc -l < tests/record/test_read_range.py)" -eq 106 && test "$(wc -l < tests/record/test_record_integrity.py)" -eq 197` returns 0.
- `grep -cE '^(async )?def test_' tests/record/test_read_range.py` prints `4`; the same for `tests/record/test_record_integrity.py` prints `7`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_read_range.py tests/record/test_record_integrity.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_read_range.py tests/record/test_record_integrity.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_read_range.py tests/record/test_record_integrity.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_read_range.py tests/record/test_record_integrity.py -q` reports `11 passed`.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither test file names `substrate._support` or `producer.definition`, both pass their eleven tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- The five names in `test_record_integrity.py`'s parenthesised import are not in sorted order (`RunStatus` before `TERMINATION_MATCHED`); `ruff` here selects no import-sorting rule ("Chunk 1c corrections", 6), and the card leaves the order as it is.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
