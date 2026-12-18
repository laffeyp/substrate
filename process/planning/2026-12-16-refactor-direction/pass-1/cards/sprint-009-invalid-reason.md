# Sprint 009 — `encoding.py` holds `InvalidReason`

---
id: 009
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `InvalidReason` from `src/substrate/_support/kinds.py` to `src/substrate/encoding.py`, the module whose `SafeCanonical.reason` it types. `_support/kinds.py` re-exports it. The checkable property: `InvalidReason` is defined once, in `encoding.py`.

## prerequisites

- 003, 008

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/encoding.py`
- `src/substrate/_support/kinds.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- the three string values are unchanged
- `encoding.py` no longer imports `_support.kinds`, so `_support.kinds` → `encoding` closes no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/encoding.py`
- `src/substrate/_support/kinds.py`

### Edits

`src/substrate/encoding.py`, lines 8–19 as card 008 leaves them, old:

```python
from dataclasses import dataclass
from typing import Any

import msgspec
import rfc8785

from .exceptions import NonCanonicalValueError
from ._support.limits import JSON_SAFE_INT_MAX, JSON_SAFE_INT_MIN
from ._support.kinds import InvalidReason


def _check(node: Any, path: str = "$") -> None:
```

New:

```python
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

import msgspec
import rfc8785

from .exceptions import NonCanonicalValueError
from ._support.limits import JSON_SAFE_INT_MAX, JSON_SAFE_INT_MIN


class InvalidReason(StrEnum):
    UNKNOWN_KIND = "unknown_kind"
    SCHEMA_VIOLATION = "schema_violation"
    NON_CANONICAL_VALUE = "non_canonical_value"


def _check(node: Any, path: str = "$") -> None:
```

`src/substrate/_support/kinds.py`, line 24 as card 003 leaves it, old:

```python
from ..utils import RESERVED_PREFIX, is_reserved
```

New:

```python
from ..encoding import InvalidReason
from ..utils import RESERVED_PREFIX, is_reserved
```

`src/substrate/_support/kinds.py`, lines 51–60 as card 003 leaves them, old:

```python
VOCAB_VERSION = "0.8"


class InvalidReason(StrEnum):
    UNKNOWN_KIND = "unknown_kind"
    SCHEMA_VIOLATION = "schema_violation"
    NON_CANONICAL_VALUE = "non_canonical_value"


RUN_STARTED = "substrate.RunStarted"
```

New:

```python
VOCAB_VERSION = "0.8"

RUN_STARTED = "substrate.RunStarted"
```

### Content assertions

- `grep -q "^class InvalidReason(StrEnum):" src/substrate/encoding.py` returns 0
- `sh -c '! grep -q "^class InvalidReason" src/substrate/_support/kinds.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/encoding.py src/substrate/_support/kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/encoding.py src/substrate/_support/kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/encoding.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/encoding.py src/substrate/_support/kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "[encoding.py]"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_lifecycle_structs.py tests/kernel/test_robustness_ingestion.py tests/record/test_encoding.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`InvalidReason` lives in `encoding.py`, the old path gives the same enum, and the checks return 0.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
