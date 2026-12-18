# Sprint 081 — `tests/kernel/test_errors_name_the_value.py` and `tests/kernel/test_external_event.py` import from the new places

```yaml
---
id: 081
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the three imports in `tests/kernel/test_errors_name_the_value.py` that name `substrate._support` or `substrate.producer.definition`, and the two in `tests/kernel/test_external_event.py` that name `substrate.producer.definition` or take `RegistrationError` from `substrate.topology.definition`, so each names the module that holds the thing when pass 1 ends: `substrate.event`, `substrate.exceptions`, `substrate.producer`, `substrate.topology.exceptions`. The property to check: neither file contains `substrate._support` or `producer.definition`, `test_external_event.py` takes `RegistrationError` from `substrate.topology.exceptions`, and both still collect and pass the same tests.

## prerequisites

- 001 (`describe_error` in `substrate.exceptions`), 002 (`PRODUCER_FAILED` in `substrate.event`), 010 (`substrate.topology.exceptions`)
- 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_errors_name_the_value.py` (96 lines)
- `tests/kernel/test_external_event.py` (103 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change. `test_errors_name_the_value.py` keeps its 96 lines; `test_external_event.py` gains one line (one import becomes two) and is then 104 lines.
- No test is removed, skipped or renamed: `test_errors_name_the_value.py` keeps its six test functions and `test_external_event.py` its three, two of them parametrized three ways.
- In `test_errors_name_the_value.py`, line 95 is not touched: it names the files `runtime/execution.py`, `bus.py` and `topology/definition.py`, none of which this pass moves (inventory, T2). Line 25, `from substrate.testing_support.exception_repr_sites import sites_writing_a_repr`, stays.
- In `test_external_event.py`, line 22, `from substrate.runtime.external_event import ExternalEvent, append_at_rest`, stays: both names are defined in that module.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_errors_name_the_value.py`
- `tests/kernel/test_external_event.py`

### Steps

1. In `tests/kernel/test_errors_name_the_value.py`, change lines 17, 22 and 23. Lines 18–21, 24 and 25 stay.

   Old line 17, new line 17:

```python
from substrate._support.kinds import PRODUCER_FAILED
```
```python
from substrate.event import PRODUCER_FAILED
```

   Old lines 22–23, new lines 22–23:

```python
from substrate.producer.definition import Producer
from substrate._support.errors import describe_error
```
```python
from substrate.producer import Producer
from substrate.exceptions import describe_error
```

2. In `tests/kernel/test_external_event.py`, change line 24.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

3. In the same file, replace line 27 with two lines. Lines 25, 26 and the line that was 28 (`from tests.support.pause_resume import ApprovalGranted, pause_resume_topology`) stay.

   Old:

```python
from substrate.topology.definition import Initial, RegistrationError, Topology
```

   New:

```python
from substrate.topology.definition import Initial, Topology
from substrate.topology.exceptions import RegistrationError
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.definition' tests/kernel/test_errors_name_the_value.py tests/kernel/test_external_event.py"` returns 0.
- `grep -c '^from substrate.event import PRODUCER_FAILED$' tests/kernel/test_errors_name_the_value.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_errors_name_the_value.py` prints `1`.
- `grep -c '^from substrate.exceptions import describe_error$' tests/kernel/test_errors_name_the_value.py` prints `1`.
- `grep -c '"runtime/execution.py", "bus.py", "topology/definition.py"' tests/kernel/test_errors_name_the_value.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_external_event.py` prints `1`.
- `grep -c '^from substrate.topology.definition import Initial, Topology$' tests/kernel/test_external_event.py` prints `1`.
- `grep -c '^from substrate.topology.exceptions import RegistrationError$' tests/kernel/test_external_event.py` prints `1`.
- `grep -c '^from substrate.runtime.external_event import ExternalEvent, append_at_rest$' tests/kernel/test_external_event.py` prints `1`.
- `grep -cE '^(async )?def test_' tests/kernel/test_errors_name_the_value.py` prints `6`.
- `grep -cE '^(async )?def test_' tests/kernel/test_external_event.py` prints `3`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_errors_name_the_value.py tests/kernel/test_external_event.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_errors_name_the_value.py tests/kernel/test_external_event.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_errors_name_the_value.py tests/kernel/test_external_event.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_errors_name_the_value.py tests/kernel/test_external_event.py -q` reports `13 passed`: six, and one plus two tests of three cases each.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither test file names `substrate._support` or `producer.definition`, `test_external_event.py` takes `RegistrationError` from `topology/exceptions.py`, the two files pass their thirteen tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- `test_external_event.py` line 27 takes `RegistrationError` from `substrate.topology.definition`, a module that only imports the class. The inventory's search S8 looks for `registration import .*RegistrationError` and does not print this line; it was found by reading the file (deck, "Chunk 1c corrections", 1). The import still resolves after sprint 021, which leaves `from .exceptions import RegistrationError` in `topology/definition.py`, but it names a module that does not define the class. The content assertion searches for `substrate\._support`, not `_support`, because `test_errors_name_the_value.py` rightly keeps the text `testing_support`. `git grep -nE 'definition import .*RegistrationError' -- '*.py' ':(exclude)process' ':(exclude)docs'`, run at `888e2f70`, prints this one line and no other.
- `test_errors_name_the_value.py` line 95 passes three file paths to `sites_writing_a_repr`. They are paths under `src/substrate`, not import paths, and all three files keep their places through pass 1.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
