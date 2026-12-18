# Sprint 212 — finish `tests/kernel/test_append_at_rest.py`

---
id: 212
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/test_append_at_rest.py` imports its constants, kinds and errors from the modules that define them, and opens with one sentence saying what it tests.

## prerequisites

- 004 (defines `BusLockedError` in `src/substrate/exceptions.py`)
- 012 (creates `src/substrate/event/kinds.py`)
- 019 (defines `BLOB_THRESHOLD_BYTES` in `src/substrate/runtime/payload_resolution.py`)
- 031 (defines `RegistrationError` in `src/substrate/exceptions.py`)
- 037 (defines `RecordNotAtRestError` in `src/substrate/runtime/exceptions.py`)

## context_files

- `tests/kernel/test_append_at_rest.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_append_at_rest.py`

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_append_at_rest.py`

### Edits

Lines 3–8, old:

```python
"""K340 (editor shared item 0(d)): an application event appended to a session's record during a
turn or between turns.

`append_at_rest` appends to a PAUSED record without resuming it: the event, then the pause
restated, so the record still ends paused (kernel vocabulary v0.4, AT-REST APPEND).
"""
```

New:

```python
"""Tests `append_at_rest`: an event appended to a record at rest, and what it refuses."""
```

Lines 19–28, old:

```python
from substrate._support.limits import BLOB_THRESHOLD_BYTES
from substrate._support.kinds import RUN_FINALISED, RUN_STARTED, TERMINATION_MATCHED, VOCAB_VERSION
from substrate._support.errors import BusLockedError
from substrate.record.record_reader import read_record
from substrate.producer.definition import Producer
from substrate.runtime.external_event import RecordNotAtRestError, append_at_rest
from substrate.runtime.execution import Runtime
from substrate.termination.policy import Decision
from substrate.topology.definition import Initial, Topology
from substrate.topology.registration import RegistrationError
```

New:

```python
from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES
from substrate.event.kinds import RUN_FINALISED, RUN_STARTED, TERMINATION_MATCHED, VOCAB_VERSION
from substrate.exceptions import BusLockedError, RegistrationError
from substrate.record.record_reader import read_record
from substrate.producer.definition import Producer
from substrate.runtime.exceptions import RecordNotAtRestError
from substrate.runtime.external_event import append_at_rest
from substrate.runtime.execution import Runtime
from substrate.termination.policy import Decision
from substrate.topology.definition import Initial, Topology
```

### Content assertions

- `grep -qxF '"""Tests `append_at_rest`: an event appended to a record at rest, and what it refuses."""' tests/kernel/test_append_at_rest.py` returns 0
- `grep -qxF 'from substrate.exceptions import BusLockedError, RegistrationError' tests/kernel/test_append_at_rest.py` returns 0
- `grep -qxF 'from substrate.runtime.exceptions import RecordNotAtRestError' tests/kernel/test_append_at_rest.py` returns 0
- `sh -c '! grep -q "_support" tests/kernel/test_append_at_rest.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_append_at_rest.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_append_at_rest.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_append_at_rest.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_append_at_rest.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file names no `_support` module, opens with its sentence, and its tests pass.

## notes

`tests/record/test_damage_inside_a_record.py` line 27 imports `Note` from this file; `Note` stays where it is.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
