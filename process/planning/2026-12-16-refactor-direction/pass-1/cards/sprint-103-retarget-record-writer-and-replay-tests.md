# Sprint 103 — `tests/record/test_record_writer.py` and `tests/record/test_replay.py` import from the new places

```yaml
---
id: 103
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the import in `tests/record/test_record_writer.py` that names `substrate._support.errors`, and the two in `tests/record/test_replay.py` that name `substrate._support.limits` or `substrate.producer.definition`, so each names the module that holds the thing when pass 1 ends: `substrate.exceptions`, `substrate.limits`, `substrate.producer`. The property to check: neither file contains `substrate._support` or `producer.definition`, and both still collect and pass the same fifteen tests.

## prerequisites

- 001 (`RecordGapError` in `substrate.exceptions`), 003 (`BLOB_THRESHOLD_BYTES` in `substrate.limits`)
- 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/test_record_writer.py` (101 lines)
- `tests/record/test_replay.py` (171 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change; each file keeps its line count (101 and 171).
- No test is removed, skipped or renamed: `test_record_writer.py` keeps its six test functions, `test_replay.py` its nine.
- In `test_replay.py`, line 21, `from substrate.record.replay import ReplayError`, stays: `ReplayError` is a record class, defined in `record/replay.py`, and stays there until chunk 2 gives `record/` its exceptions module (deck, Settled 4). Lines 11–16, 18 and 20 stay.
- In `test_record_writer.py`, lines 10, 12 and 13 stay.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_record_writer.py`
- `tests/record/test_replay.py`

### Steps

1. In `tests/record/test_record_writer.py`, change line 11.

   Old:

```python
from substrate._support.errors import RecordGapError
```

   New:

```python
from substrate.exceptions import RecordGapError
```

2. In `tests/record/test_replay.py`, change line 17.

   Old:

```python
from substrate._support.limits import BLOB_THRESHOLD_BYTES
```

   New:

```python
from substrate.limits import BLOB_THRESHOLD_BYTES
```

3. In the same file, change line 19.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.definition' tests/record/test_record_writer.py tests/record/test_replay.py"` returns 0.
- `grep -c '^from substrate.exceptions import RecordGapError$' tests/record/test_record_writer.py` prints `1`.
- `grep -c '^from substrate.limits import BLOB_THRESHOLD_BYTES$' tests/record/test_replay.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/record/test_replay.py` prints `1`.
- `grep -c '^from substrate.record.replay import ReplayError$' tests/record/test_replay.py` prints `1`.
- `test "$(wc -l < tests/record/test_record_writer.py)" -eq 101 && test "$(wc -l < tests/record/test_replay.py)" -eq 171` returns 0.
- `grep -cE '^(async )?def test_' tests/record/test_record_writer.py` prints `6`; the same for `tests/record/test_replay.py` prints `9`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_record_writer.py tests/record/test_replay.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_record_writer.py tests/record/test_replay.py -q` reports `15 passed`.
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

Neither test file names `substrate._support` or `producer.definition`, both pass their fifteen tests, and every command above returns 0.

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
