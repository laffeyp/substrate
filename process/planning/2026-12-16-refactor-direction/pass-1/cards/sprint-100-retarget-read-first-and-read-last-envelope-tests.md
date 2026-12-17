# Sprint 100 — `tests/record/test_read_first_envelope.py` and `tests/record/test_read_last_envelope.py` import from the new places

```yaml
---
id: 100
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the two imports in `tests/record/test_read_first_envelope.py` that name `substrate.producer.definition` or `substrate._support.kinds` (the second inside the test function), and the one in `tests/record/test_read_last_envelope.py` that names `substrate.producer.definition`, so each names the module that holds the thing when pass 1 ends: `substrate.producer` and `substrate.event`. The property to check: neither file contains `substrate._support` or `producer.definition`, and both still collect and pass the same five tests.

## prerequisites

- 002 (`RUN_STARTED` in `substrate.event`)
- 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/test_read_first_envelope.py` (38 lines)
- `tests/record/test_read_last_envelope.py` (80 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change; each file keeps its line count (38 and 80).
- No test is removed, skipped or renamed: `test_read_first_envelope.py` keeps its one test function, `test_read_last_envelope.py` its four.
- In `test_read_first_envelope.py`, the function-local `from substrate.record.record_reader import read_first_envelope, read_record` (line 31) stays. In `test_read_last_envelope.py`, lines 12–15 and 17 stay.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_read_first_envelope.py`
- `tests/record/test_read_last_envelope.py`

### Steps

1. In `tests/record/test_read_first_envelope.py`, change line 11.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

2. In the same file, change line 30, inside `test_read_first_envelope_reads_only_the_first_frame`. It is indented four spaces.

   Old:

```python
    from substrate._support.kinds import RUN_STARTED
```

   New:

```python
    from substrate.event import RUN_STARTED
```

3. In `tests/record/test_read_last_envelope.py`, change line 16.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.definition' tests/record/test_read_first_envelope.py tests/record/test_read_last_envelope.py"` returns 0.
- `grep -c '^from substrate.producer import Producer$' tests/record/test_read_first_envelope.py` prints `1`.
- `grep -c '^    from substrate.event import RUN_STARTED$' tests/record/test_read_first_envelope.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/record/test_read_last_envelope.py` prints `1`.
- `test "$(wc -l < tests/record/test_read_first_envelope.py)" -eq 38 && test "$(wc -l < tests/record/test_read_last_envelope.py)" -eq 80` returns 0.
- `grep -cE '^(async )?def test_' tests/record/test_read_first_envelope.py` prints `1`; the same for `tests/record/test_read_last_envelope.py` prints `4`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_read_first_envelope.py tests/record/test_read_last_envelope.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_read_first_envelope.py tests/record/test_read_last_envelope.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_read_first_envelope.py tests/record/test_read_last_envelope.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_read_first_envelope.py tests/record/test_read_last_envelope.py -q` reports `5 passed`.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither test file names `substrate._support` or `producer.definition`, both pass their five tests, and every command above returns 0.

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
