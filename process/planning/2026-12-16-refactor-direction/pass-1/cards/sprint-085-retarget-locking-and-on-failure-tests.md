# Sprint 085 — `tests/kernel/test_locking.py` and `tests/kernel/test_on_failure.py` import from the new places

```yaml
---
id: 085
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the import in `tests/kernel/test_locking.py` that names `substrate._support.errors`, and the import in `tests/kernel/test_on_failure.py` that names `substrate.producer.failure`, so each names the module that holds the thing when pass 1 ends: `substrate.exceptions` and `substrate.producer`. The property to check: neither file contains `substrate._support` or `producer.failure`, and both still collect and pass the same seven tests.

## prerequisites

- 001 (`BusLockedError` in `substrate.exceptions`)
- 013, 015, 051 (`on_failure` defined beside `Producer` and served by the package `substrate.producer`)
- Deck order: this card runs after 053. Card 115, which removes `producer/failure.py`, names this card as a prerequisite: after it, the last importer outside the chunk of `substrate.producer.failure` is gone ("Chunk 1c corrections", what chunk 1d needs).

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_locking.py` (25 lines)
- `tests/kernel/test_on_failure.py` (70 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the two import lines below change; each file keeps its line count (25 and 70).
- No test is removed, skipped or renamed: `test_locking.py` keeps its two test functions, `test_on_failure.py` its five.
- In `test_locking.py`, line 8 (`substrate.record.locking`) stays.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_locking.py`
- `tests/kernel/test_on_failure.py`

### Steps

1. In `tests/kernel/test_locking.py`, change line 7.

   Old:

```python
from substrate._support.errors import BusLockedError
```

   New:

```python
from substrate.exceptions import BusLockedError
```

2. In `tests/kernel/test_on_failure.py`, change line 14.

   Old:

```python
from substrate.producer.failure import on_failure
```

   New:

```python
from substrate.producer import on_failure
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.failure' tests/kernel/test_locking.py tests/kernel/test_on_failure.py"` returns 0.
- `grep -c '^from substrate.exceptions import BusLockedError$' tests/kernel/test_locking.py` prints `1`.
- `grep -c '^from substrate.producer import on_failure$' tests/kernel/test_on_failure.py` prints `1`.
- `sh -c "! git grep -nE 'producer\.failure|producer import failure' -- tests research scripts"` returns 0.
- `test "$(wc -l < tests/kernel/test_locking.py)" -eq 25 && test "$(wc -l < tests/kernel/test_on_failure.py)" -eq 70` returns 0.
- `grep -cE '^def test_' tests/kernel/test_locking.py` prints `2`; the same for `tests/kernel/test_on_failure.py` prints `5`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_locking.py tests/kernel/test_on_failure.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_locking.py tests/kernel/test_on_failure.py -q` reports `7 passed`.
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

Neither test file names `substrate._support` or `producer.failure`, both pass their seven tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk. `test_on_failure.py` is the importer of `substrate.producer.failure` "Chunk 1c corrections" left to chunk 1d; search C3 of the inventory printed three lines, and cards 029 and 067 move the other two.
- `on_failure` is in `substrate.producer.__all__` from card 015 on, and in the package `__init__.py` itself from card 051 on.
- The fourth content assertion searches only `tests`, `research` and `scripts`, the trees this card's chunk owns; card 115 runs the search over `src` too.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
