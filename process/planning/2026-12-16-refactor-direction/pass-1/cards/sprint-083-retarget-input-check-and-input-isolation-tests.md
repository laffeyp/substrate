# Sprint 083 — `tests/kernel/test_input_check.py` and `tests/kernel/test_input_isolation.py` import from the new places

```yaml
---
id: 083
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the one import in `tests/kernel/test_input_check.py` that names `substrate._support.errors`, and the four in `tests/kernel/test_input_isolation.py` that name `substrate.view.standard`, `substrate.producer.definition`, `substrate.view.definition` or `substrate._support.names`, so each names the module that holds the thing when pass 1 ends: `substrate.exceptions`, `substrate.view`, `substrate.producer`, `substrate.names`. The property to check: neither file contains `substrate._support`, `producer.definition`, `view.definition` or `view.standard`, and both still collect and pass the same 22 tests.

## prerequisites

- 001 (`InputTypeError` in `substrate.exceptions`), 004 (`ViewName` in `substrate.names`)
- 046 (`View`), 047 (`KindBuffer` in `substrate.view`), 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_input_check.py` (63 lines)
- `tests/kernel/test_input_isolation.py` (151 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change; each file keeps its line count (63 and 151).
- No test is removed, skipped or renamed: `test_input_check.py` keeps its two parametrized test functions (eleven and seven cases), `test_input_isolation.py` its four test functions.
- In `test_input_check.py`, lines 16 (`substrate.record.inputs`) and 17 (`substrate.event`) stay. In `test_input_isolation.py`, lines 18–22 and 24 stay.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_input_check.py`
- `tests/kernel/test_input_isolation.py`

### Steps

1. In `tests/kernel/test_input_check.py`, change line 15.

   Old:

```python
from substrate._support.errors import InputTypeError
```

   New:

```python
from substrate.exceptions import InputTypeError
```

2. In `tests/kernel/test_input_isolation.py`, change line 17.

   Old:

```python
from substrate.view.standard import KindBuffer
```

   New:

```python
from substrate.view import KindBuffer
```

3. In the same file, change line 23.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

4. In the same file, change lines 25–26.

   Old:

```python
from substrate.view.definition import View
from substrate._support.names import ViewName
```

   New:

```python
from substrate.view import View
from substrate.names import ViewName
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.definition|view\.definition|view\.standard' tests/kernel/test_input_check.py tests/kernel/test_input_isolation.py"` returns 0.
- `grep -c '^from substrate.exceptions import InputTypeError$' tests/kernel/test_input_check.py` prints `1`.
- `grep -c '^from substrate.view import KindBuffer$' tests/kernel/test_input_isolation.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_input_isolation.py` prints `1`.
- `grep -c '^from substrate.view import View$' tests/kernel/test_input_isolation.py` prints `1`.
- `grep -c '^from substrate.names import ViewName$' tests/kernel/test_input_isolation.py` prints `1`.
- `test "$(wc -l < tests/kernel/test_input_check.py)" -eq 63 && test "$(wc -l < tests/kernel/test_input_isolation.py)" -eq 151` returns 0.
- `grep -cE '^(async )?def test_' tests/kernel/test_input_check.py` prints `2`; the same for `tests/kernel/test_input_isolation.py` prints `4`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_input_check.py tests/kernel/test_input_isolation.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_input_check.py tests/kernel/test_input_isolation.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_input_check.py tests/kernel/test_input_isolation.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_input_check.py tests/kernel/test_input_isolation.py -q` reports `22 passed`: eighteen cases and four tests.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither test file names `substrate._support` or an inner module of `producer/` or `view/`, both pass their 22 tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- `test_input_isolation.py` keeps its two separate `from substrate.view import ...` lines (17 and 25), one statement per changed line ("Chunk 1c corrections", 6).
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
