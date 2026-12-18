# Sprint 003 — `utils.py` holds `is_reserved` and `RESERVED_PREFIX`

---
id: 003
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `is_reserved` and the constant it reads, `RESERVED_PREFIX`, from `src/substrate/_support/kinds.py` to `src/substrate/utils.py`. `_support/kinds.py` re-exports both. The checkable property: each is defined once, in `utils.py`.

## prerequisites

- 002

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/utils.py`
- `src/substrate/_support/kinds.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- every importer of `substrate._support.kinds` keeps working
- `utils.py` still imports only the standard library

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/utils.py`
- `src/substrate/_support/kinds.py`

### Edits

`src/substrate/utils.py`, lines 7–10 as card 002 leaves them, old:

```python
import re


def describe_error(exc: BaseException, *, _depth: int = 0) -> str:
```

New:

```python
import re

RESERVED_PREFIX = "substrate."


def describe_error(exc: BaseException, *, _depth: int = 0) -> str:
```

`src/substrate/utils.py`, lines 16–19 as card 002 leaves them, old:

```python
    return head


def kebab(name: str) -> str:
```

New:

```python
    return head


def is_reserved(kind: str) -> bool:
    return kind.startswith(RESERVED_PREFIX)


def kebab(name: str) -> str:
```

`src/substrate/_support/kinds.py`, lines 21–24, old:

```python
import enum as _enum
from enum import StrEnum

VOCAB_VERSION = "0.8"
```

New:

```python
import enum as _enum
from enum import StrEnum

from ..utils import RESERVED_PREFIX, is_reserved

__all__ = [
    "FAILURE_KINDS",
    "INJECTION_APPLIED",
    "INPUT_BUILD_FAILED",
    "LIFECYCLE_KINDS",
    "LIFECYCLE_SCHEMA_VERSION",
    "PREDICATE_QUARANTINED",
    "PRODUCER_CANCELLED",
    "PRODUCER_COMPLETED",
    "PRODUCER_EMITTED_INVALID",
    "PRODUCER_FAILED",
    "PRODUCER_STARTED",
    "RESERVED_PREFIX",
    "RUN_FINALISED",
    "RUN_STARTED",
    "TERMINATION_MATCHED",
    "TRIGGER_FIRED",
    "VOCAB_VERSION",
    "InvalidReason",
    "RunFailureReason",
    "RunPhase",
    "RunStatus",
    "is_reserved",
]

VOCAB_VERSION = "0.8"
```

`src/substrate/_support/kinds.py`, lines 33–35 of the file before this card, old:

```python
RESERVED_PREFIX = "substrate."

RUN_STARTED = "substrate.RunStarted"
```

New:

```python
RUN_STARTED = "substrate.RunStarted"
```

`src/substrate/_support/kinds.py`, lines 66–70 of the file before this card, old:

```python
def is_reserved(kind: str) -> bool:
    return kind.startswith(RESERVED_PREFIX)


class RunStatus(StrEnum):
```

New:

```python
class RunStatus(StrEnum):
```

### Content assertions

- `grep -q "^def is_reserved" src/substrate/utils.py` returns 0
- `grep -q "^RESERVED_PREFIX = " src/substrate/utils.py` returns 0
- `sh -c '! grep -qE "^(def is_reserved|RESERVED_PREFIX = )" src/substrate/_support/kinds.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/utils.py src/substrate/_support/kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/utils.py src/substrate/_support/kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/utils.py src/substrate/_support/kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "[utils.py]"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_vocabulary_parity.py tests/kernel/test_external_event.py tests/kernel/test_typed_topology.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`utils.py` holds the four names the form gives it, the old paths give the same objects, and the checks return 0.

## notes

`utils.py` is finished here: no later card changes it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
