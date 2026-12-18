# Sprint 076 — `tests/kernel/typed_topology_negatives.py` and `tests/kernel/test_append_at_rest.py` import from the new places

```yaml
---
id: 076
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the two imports in `tests/kernel/typed_topology_negatives.py` and the six in `tests/kernel/test_append_at_rest.py` that name `substrate._support`, an inner module of the `producer` and `view` packages, or a module that no longer defines the exception it is asked for, so each names the module that holds the thing when pass 1 ends. The property to check: neither file contains `_support`, `producer.definition`, `view.standard` or `topology.registration`, and `test_append_at_rest.py` takes `RecordNotAtRestError` from `substrate.runtime.exceptions`.

## prerequisites

- 001 (`substrate.exceptions`), 002 (the kind vocabulary in `substrate.event`), 003 (`substrate.limits`)
- 010 (`substrate.topology.exceptions`), 011 (`substrate.runtime.exceptions`)
- 047 (`kind_buffer` in `substrate.view`), 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/typed_topology_negatives.py` (60 lines)
- `tests/kernel/test_append_at_rest.py` (203 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change. `typed_topology_negatives.py` keeps its 60 lines; `test_append_at_rest.py` gains one line (one import becomes two) and is then 204 lines.
- No test is removed, skipped or renamed. `test_append_at_rest.py` keeps its seven test functions and every assertion in them.
- The four deliberate type errors in `typed_topology_negatives.py` (the assignments to `n1`, `n2`, `n3` and `n5`) are not touched.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/typed_topology_negatives.py`
- `tests/kernel/test_append_at_rest.py`

### Steps

1. In `tests/kernel/typed_topology_negatives.py`, change lines 21 and 23. Line 22, `from substrate.trigger import Trigger`, and line 24 stay.

   Old line 21, new line 21:

```python
from substrate.producer.definition import Producer
```
```python
from substrate.producer import Producer
```

   Old line 23, new line 23:

```python
from substrate.view.standard import kind_buffer
```
```python
from substrate.view import kind_buffer
```

2. In `tests/kernel/test_append_at_rest.py`, replace lines 19–21.

   Old:

```python
from substrate._support.limits import BLOB_THRESHOLD_BYTES
from substrate._support.kinds import RUN_FINALISED, RUN_STARTED, TERMINATION_MATCHED, VOCAB_VERSION
from substrate._support.errors import BusLockedError
```

   New:

```python
from substrate.limits import BLOB_THRESHOLD_BYTES
from substrate.event import RUN_FINALISED, RUN_STARTED, TERMINATION_MATCHED, VOCAB_VERSION
from substrate.exceptions import BusLockedError
```

3. In the same file, replace lines 23–24. Line 22, `from substrate.record.record_reader import read_record`, stays. Two lines become three.

   Old:

```python
from substrate.producer.definition import Producer
from substrate.runtime.external_event import RecordNotAtRestError, append_at_rest
```

   New:

```python
from substrate.producer import Producer
from substrate.runtime.exceptions import RecordNotAtRestError
from substrate.runtime.external_event import append_at_rest
```

4. In the same file, change the import of `RegistrationError` (line 28 before step 3, line 29 after it).

   Old:

```python
from substrate.topology.registration import RegistrationError
```

   New:

```python
from substrate.topology.exceptions import RegistrationError
```

### Content assertions

- `sh -c "! grep -qE '_support|producer\.definition|view\.standard|topology\.registration' tests/kernel/typed_topology_negatives.py tests/kernel/test_append_at_rest.py"` returns 0.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/typed_topology_negatives.py` prints `1`.
- `grep -c '^from substrate.view import kind_buffer$' tests/kernel/typed_topology_negatives.py` prints `1`.
- `test "$(wc -l < tests/kernel/typed_topology_negatives.py | tr -d ' ')" = 60` returns 0.
- `grep -c '^from substrate.limits import BLOB_THRESHOLD_BYTES$' tests/kernel/test_append_at_rest.py` prints `1`.
- `grep -c '^from substrate.event import RUN_FINALISED, RUN_STARTED, TERMINATION_MATCHED, VOCAB_VERSION$' tests/kernel/test_append_at_rest.py` prints `1`.
- `grep -c '^from substrate.exceptions import BusLockedError$' tests/kernel/test_append_at_rest.py` prints `1`.
- `grep -c '^from substrate.runtime.exceptions import RecordNotAtRestError$' tests/kernel/test_append_at_rest.py` prints `1`.
- `grep -c '^from substrate.runtime.external_event import append_at_rest$' tests/kernel/test_append_at_rest.py` prints `1`.
- `grep -c '^from substrate.topology.exceptions import RegistrationError$' tests/kernel/test_append_at_rest.py` prints `1`.
- `grep -cE '^(async )?def test_' tests/kernel/test_append_at_rest.py` prints `7`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/typed_topology_negatives.py tests/kernel/test_append_at_rest.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/typed_topology_negatives.py tests/kernel/test_append_at_rest.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_append_at_rest.py tests/kernel/test_typed_topology.py -q`

No project `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only; `tests/kernel/test_typed_topology.py` runs its own `mypy --strict` over the negatives file.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_append_at_rest.py -q` reports `7 passed`.
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py -q -k test_four_wiring_mistakes_rejected_by_mypy` reports `1 passed`: `mypy --strict` over the negatives file still fails, and still prints the four messages the test looks for.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names `_support`, `producer.definition`, `view.standard` or `topology.registration`, the append-at-rest test file passes its seven tests, the negatives file is still rejected by `mypy --strict` for its four mistakes, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk. `test_append_at_rest.py` is the one file outside the chunk that takes `RecordNotAtRestError` from `runtime.external_event`, and one of the nine that took `RegistrationError` from `registration` (sprint 010, notes).
- `typed_topology_negatives.py` is not collected by pytest and not part of the mypy gate. `tests/kernel/test_typed_topology.py`, lines 148–162, runs `mypy --strict` over it and looks for four message fragments (`incompatible type "Callable[[Ctx[Candidate]], Wrong]"`, `has no attribute "memberr"`, `"__add__" of "tuple"`, and the `Adjudicate` / `Wrong` mismatch). None holds a module path or a line number, and both names this card retargets are in their packages' `__all__` (`Producer`, sprint 015; `kind_buffer`, sprint 046), so `--strict` reports no missing export.
- `append_at_rest` stays imported from `substrate.runtime.external_event`, the module that defines it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
