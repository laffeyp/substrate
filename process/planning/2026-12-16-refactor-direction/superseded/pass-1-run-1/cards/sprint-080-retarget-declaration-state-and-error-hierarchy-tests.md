# Sprint 080 — `tests/kernel/test_declaration_state_shared.py` and `tests/kernel/test_error_hierarchy.py` import from the new places

```yaml
---
id: 080
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the one import in `tests/kernel/test_declaration_state_shared.py` that takes the module `definition` out of the `producer` package, and the two imports inside the one test of `tests/kernel/test_error_hierarchy.py` that name `substrate._support.errors` and take `RegistrationError` from `substrate.topology.registration`, so they name `substrate.producer`, `substrate.exceptions` and `substrate.topology.exceptions`. The property to check: neither file names `substrate.producer.definition`, `_support` or `topology.registration`, and both still collect and pass the same tests.

## prerequisites

- 001 (`substrate.exceptions`), 010 (`substrate.topology.exceptions`)
- 051 (`Body` and `Producer` are defined in `src/substrate/producer/__init__.py`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_declaration_state_shared.py` (66 lines)
- `tests/kernel/test_error_hierarchy.py` (30 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: one in `test_declaration_state_shared.py`, two in `test_error_hierarchy.py`.
- No test is removed, skipped or renamed: `test_declaration_state_shared.py` keeps its two test functions and `test_error_hierarchy.py` its one, with the same nine classes checked against `SubstrateError`.
- In `test_declaration_state_shared.py`, the name `_prod` stays, so lines 27–28 (`Body = _prod.Body`, `Producer = _prod.Producer`) are not touched. Line 23, `from substrate.topology import definition as _topo`, stays: `substrate.topology.definition` is a module this pass does not move (deck, Settled 2).
- In `test_error_hierarchy.py`, both imports stay inside the test function, indented four spaces; line 17, `from substrate.record.replay import ReplayError`, stays.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_declaration_state_shared.py`
- `tests/kernel/test_error_hierarchy.py`

### Steps

1. In `tests/kernel/test_declaration_state_shared.py`, change line 22.

   Old:

```python
from substrate.producer import definition as _prod
```

   New:

```python
import substrate.producer as _prod
```

2. In `tests/kernel/test_error_hierarchy.py`, change line 6, the first line of a ten-line import inside the test function. Its eight names (`BusLockedError`, `FsyncError`, `InputTypeError`, `ProducerNotFound`, `RecordIncompleteError`, `SequenceOutOfRange`, `SubstrateError`, `UnsupportedPlatformError`) and its `)` on line 15 stay. Each line below begins with four spaces.

   Old:

```python
    from substrate._support.errors import (
```

   New:

```python
    from substrate.exceptions import (
```

3. In the same file, change line 16.

   Old:

```python
    from substrate.topology.registration import RegistrationError
```

   New:

```python
    from substrate.topology.exceptions import RegistrationError
```

### Content assertions

- `sh -c "! grep -qE 'producer import definition|producer\.definition|_support|topology\.registration' tests/kernel/test_declaration_state_shared.py tests/kernel/test_error_hierarchy.py"` returns 0.
- `grep -c '^import substrate.producer as _prod$' tests/kernel/test_declaration_state_shared.py` prints `1`.
- `grep -c '^from substrate.topology import definition as _topo$' tests/kernel/test_declaration_state_shared.py` prints `1`.
- `grep -c '^    from substrate.exceptions import ($' tests/kernel/test_error_hierarchy.py` prints `1`.
- `grep -c '^    from substrate.topology.exceptions import RegistrationError$' tests/kernel/test_error_hierarchy.py` prints `1`.
- `grep -cE '^(async )?def test_' tests/kernel/test_declaration_state_shared.py` prints `2`.
- `grep -cE '^(async )?def test_' tests/kernel/test_error_hierarchy.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.producer as p; assert p.Body is not None and p.Producer is substrate.Producer"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_declaration_state_shared.py tests/kernel/test_error_hierarchy.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_declaration_state_shared.py tests/kernel/test_error_hierarchy.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_declaration_state_shared.py tests/kernel/test_error_hierarchy.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_declaration_state_shared.py tests/kernel/test_error_hierarchy.py -q` reports `3 passed`.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`test_declaration_state_shared.py` reads `Body` and `Producer` from the `producer` package, `test_error_hierarchy.py` takes its nine classes from the modules that define them, the two files pass their three tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk. Inventory instance T3, the first of its two files (`tests/kernel/test_lifecycle_structs.py` is sprint 084's).
- `from substrate.producer import definition as _prod` is one of the three references the deck lists as not plain import lines ("Chunk 1b corrections", what chunks 1c and 1d need): sprint 124 removes `producer/definition.py`, and its search would find this line if it were left. `import substrate.producer as _prod` binds the package, which defines `Body` and `Producer` from sprint 051 on, and reads the same when `producer/` becomes `producer.py` (sprint 126).
- `test_error_hierarchy.py` is one of the nine files outside the chunk that took `RegistrationError` from `registration` (sprint 010, notes). `ReplayError` stays in `substrate.record.replay`; chunk 2 decides where the record's exceptions sit.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
