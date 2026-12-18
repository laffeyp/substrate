# Sprint 090 — `tests/kernel/test_runtime.py` and `tests/kernel/test_runtime_liveness.py` import from the new places

```yaml
---
id: 090
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the import in `tests/kernel/test_runtime.py` that names `substrate.producer.definition`, and the four in `tests/kernel/test_runtime_liveness.py` that name `substrate._support.kinds` (two lines) or `substrate.producer.definition`, or take `RegistrationError` from `substrate.topology.registration`, so each names the module that holds the thing when pass 1 ends: `substrate.producer`, `substrate.event`, `substrate.topology.exceptions`. The property to check: neither file contains `substrate._support` or `producer.definition`, `test_runtime_liveness.py` takes `RegistrationError` from `substrate.topology.exceptions` and still takes `Budget` and `Cap` from `substrate.topology.registration`, and both still collect and pass the same ten tests.

## prerequisites

- 002 (`PRODUCER_FAILED`, `PRODUCER_STARTED`, `RunFailureReason`, `RunStatus`, `RunPhase` in `substrate.event`), 010 (`substrate.topology.exceptions`)
- 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_runtime.py` (130 lines)
- `tests/kernel/test_runtime_liveness.py` (172 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change. `test_runtime.py` keeps its 130 lines; `test_runtime_liveness.py` gains one line (one import becomes two) and is then 173 lines.
- No test is removed, skipped or renamed: `test_runtime.py` keeps its four test functions, `test_runtime_liveness.py` its six.
- `Budget` and `Cap` stay imported from `substrate.topology.registration`, which defines them and keeps its place ("Chunk 1c corrections", 4).
- In `test_runtime_liveness.py`, line 25, `from substrate.event import Event, ProducerRef, Subscription`, stays as it is; the kind names arrive on their own lines, one statement per changed line ("Chunk 1c corrections", 6).
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_runtime.py`
- `tests/kernel/test_runtime_liveness.py`

### Steps

1. In `tests/kernel/test_runtime.py`, change line 17.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

2. In `tests/kernel/test_runtime_liveness.py`, change line 24.

   Old:

```python
from substrate._support.kinds import PRODUCER_FAILED, PRODUCER_STARTED, RunFailureReason, RunStatus
```

   New:

```python
from substrate.event import PRODUCER_FAILED, PRODUCER_STARTED, RunFailureReason, RunStatus
```

3. In the same file, replace line 28 with two lines.

   Old:

```python
from substrate.topology.registration import Budget, Cap, RegistrationError
```

   New:

```python
from substrate.topology.registration import Budget, Cap
from substrate.topology.exceptions import RegistrationError
```

4. In the same file, change the line that was 32 and is now 33.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

5. In the same file, change the line that was 34 and is now 35.

   Old:

```python
from substrate._support.kinds import RunPhase
```

   New:

```python
from substrate.event import RunPhase
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.definition' tests/kernel/test_runtime.py tests/kernel/test_runtime_liveness.py"` returns 0.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_runtime.py` prints `1`.
- `grep -c '^from substrate.event import PRODUCER_FAILED, PRODUCER_STARTED, RunFailureReason, RunStatus$' tests/kernel/test_runtime_liveness.py` prints `1`.
- `grep -c '^from substrate.topology.registration import Budget, Cap$' tests/kernel/test_runtime_liveness.py` prints `1`.
- `grep -c '^from substrate.topology.exceptions import RegistrationError$' tests/kernel/test_runtime_liveness.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_runtime_liveness.py` prints `1`.
- `grep -c '^from substrate.event import RunPhase$' tests/kernel/test_runtime_liveness.py` prints `1`.
- `test "$(wc -l < tests/kernel/test_runtime.py)" -eq 130 && test "$(wc -l < tests/kernel/test_runtime_liveness.py)" -eq 173` returns 0.
- `grep -cE '^(async )?def test_' tests/kernel/test_runtime.py` prints `4`; the same for `tests/kernel/test_runtime_liveness.py` prints `6`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_runtime.py tests/kernel/test_runtime_liveness.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_runtime.py tests/kernel/test_runtime_liveness.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_runtime.py tests/kernel/test_runtime_liveness.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_runtime.py tests/kernel/test_runtime_liveness.py -q` reports `10 passed`.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither test file names `substrate._support` or `producer.definition`, `test_runtime_liveness.py` takes `RegistrationError` from `topology/exceptions.py`, both pass their ten tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk. `test_runtime_liveness.py` is the last of the four files "Chunk 1c corrections" left to chunk 1d for `RegistrationError` (with 082 and 087).
- The new line of step 2 is 90 columns, under the limit of 100.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
