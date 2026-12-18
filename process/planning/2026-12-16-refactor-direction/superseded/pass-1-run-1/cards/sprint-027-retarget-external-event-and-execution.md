# Sprint 027 — `runtime/external_event.py` and `runtime/execution.py` leave `_support`

```yaml
---
id: 027
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `2f3fb7fc` as sprints 001, 002, 003, 005, 010 and 011 leave it.

## scope

Change the imports in `src/substrate/runtime/external_event.py` (four lines) and `src/substrate/runtime/execution.py` (five lines) that name `substrate._support`, or that take `RegistrationError` from `topology.registration`, so each names the module that now defines the thing. The property to check: neither file contains `_support`, and both take `RegistrationError` from `substrate.topology.exceptions`.

## prerequisites

- 001, 002, 003, 005
- 010 (`substrate.topology.exceptions`)
- 011 (the import block of `external_event.py` is as that card leaves it)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/runtime/external_event.py`
- `src/substrate/runtime/execution.py` (299 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change. NOTE 11 in `external_event.py` stays word for word where it is.
- `external_event.py` keeps `from .exceptions import RecordNotAtRestError as RecordNotAtRestError`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/external_event.py`
- `src/substrate/runtime/execution.py`

### Steps

1. In `src/substrate/runtime/external_event.py`, change four lines.

   Old line 14, new line 14:

```python
from .._support.limits import BLOB_THRESHOLD_BYTES
```
```python
from ..limits import BLOB_THRESHOLD_BYTES
```

   Old line 16 (the first line of an eight-line import; its six names and its `)` stay), new line 16:

```python
from .._support.kinds import (
```
```python
from ..event import (
```

   Old line 24, new line 24:

```python
from .._support.encoding import SafeCanonical, try_canonical
```
```python
from ..encoding import SafeCanonical, try_canonical
```

   Old line 29, new line 29:

```python
from ..topology.registration import RegistrationError
```
```python
from ..topology.exceptions import RegistrationError
```

2. In `src/substrate/runtime/execution.py`, change five lines.

   Old lines 34–35, new lines 34–35:

```python
from .._support.limits import BUDGET_US, HYSTERESIS_K
from .._support.kinds import RUN_STARTED, RunStatus
```
```python
from ..limits import BUDGET_US, HYSTERESIS_K
from ..event import RUN_STARTED, RunStatus
```

   Old line 37, new line 37:

```python
from .._support.errors import FsyncError, describe_error
```
```python
from ..exceptions import FsyncError, describe_error
```

   Old line 43, new line 43:

```python
from .._support.kinds import RunPhase
```
```python
from ..event import RunPhase
```

   Old line 51, new lines 51–52:

```python
from ..topology.registration import Registrable, Registration, RegistrationError
```
```python
from ..topology.exceptions import RegistrationError
from ..topology.registration import Registrable, Registration
```

### Content assertions

- `sh -c "! grep -q '_support' src/substrate/runtime/external_event.py src/substrate/runtime/execution.py"` returns 0.
- `grep -c '^from ..topology.exceptions import RegistrationError$' src/substrate/runtime/external_event.py` prints `1`.
- `grep -c '^from ..topology.exceptions import RegistrationError$' src/substrate/runtime/execution.py` prints `1`.
- `grep -c '^from ..topology.registration import Registrable, Registration$' src/substrate/runtime/execution.py` prints `1`.
- `grep -c '^# NOTE:' src/substrate/runtime/external_event.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/external_event.py src/substrate/runtime/execution.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/external_event.py src/substrate/runtime/execution.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/external_event.py src/substrate/runtime/execution.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_runtime.py tests/kernel/test_resume.py tests/kernel/test_inject_event.py tests/kernel/test_append_at_rest.py tests/kernel/test_external_event.py tests/kernel/test_errors_name_the_value.py tests/kernel/test_runtime_liveness.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names `_support`, both take `RegistrationError` from `topology/exceptions.py`, and every command above returns 0.

## notes

- `tests/kernel/test_errors_name_the_value.py:95` scans `runtime/execution.py` by path; the path does not change.
- `execution.py` ends up with three imports from `..event` (lines 35, 42, 43); they are left as three statements so that each change is one line.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
