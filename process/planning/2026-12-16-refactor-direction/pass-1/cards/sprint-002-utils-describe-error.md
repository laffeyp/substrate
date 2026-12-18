# Sprint 002 — `utils.py` holds `describe_error`

---
id: 002
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `describe_error` from `src/substrate/_support/errors.py` to `src/substrate/utils.py`. `_support/errors.py` re-exports it. The checkable property: `describe_error` is defined once, in `utils.py`.

## prerequisites

- 001

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/utils.py`
- `src/substrate/_support/errors.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- the text `describe_error` returns is unchanged, so every recorded error string is unchanged
- every importer of `substrate._support.errors` keeps working

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/utils.py`
- `src/substrate/_support/errors.py`

### Edits

`src/substrate/utils.py`, lines 7–10 as card 001 leaves them, old:

```python
import re


def kebab(name: str) -> str:
```

New:

```python
import re


def describe_error(exc: BaseException, *, _depth: int = 0) -> str:
    text = str(exc)
    head = f"{type(exc).__name__}: {text}" if text else type(exc).__name__
    cause = exc.__cause__
    if cause is not None and _depth < 2:
        return f"{head}; caused by {describe_error(cause, _depth=_depth + 1)}"
    return head


def kebab(name: str) -> str:
```

`src/substrate/_support/errors.py`, lines 12–24, old:

```python
from typing import Any


def describe_error(exc: BaseException, *, _depth: int = 0) -> str:
    text = str(exc)
    head = f"{type(exc).__name__}: {text}" if text else type(exc).__name__
    cause = exc.__cause__
    if cause is not None and _depth < 2:
        return f"{head}; caused by {describe_error(cause, _depth=_depth + 1)}"
    return head


class SubstrateError(Exception):
```

New:

```python
from typing import Any

from ..utils import describe_error

__all__ = [
    "BusLockedError",
    "CRCMismatchError",
    "FrameTooLargeError",
    "FsyncError",
    "InputTypeError",
    "ProducerNotFound",
    "RecordGapError",
    "RecordIncompleteError",
    "ReentrantAppendError",
    "SegmentDamagedError",
    "SequenceOutOfRange",
    "SubstrateError",
    "TornFrameError",
    "UnsupportedFrameVersion",
    "UnsupportedPlatformError",
    "describe_error",
]


class SubstrateError(Exception):
```

### Content assertions

- `grep -q "^def describe_error" src/substrate/utils.py` returns 0
- `sh -c '! grep -q "^def describe_error" src/substrate/_support/errors.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/utils.py src/substrate/_support/errors.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/utils.py src/substrate/_support/errors.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/utils.py src/substrate/_support/errors.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "[utils.py]"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_errors_name_the_value.py tests/agents/models/test_command_line_responder_errors.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`describe_error` lives in `utils.py`, its old path gives the same function, and the checks return 0.

## notes

`utils.py` is finished here: no later card changes it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
