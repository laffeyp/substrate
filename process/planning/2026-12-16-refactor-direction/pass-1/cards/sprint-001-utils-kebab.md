# Sprint 001 — `utils.py` holds `kebab`

---
id: 001
status: pending
phase: 1
pass_kind: architecture
---

## scope

Create `src/substrate/utils.py` with `kebab`, the first of the helpers several areas call. `src/substrate/_support/names.py` re-exports it. The checkable property: `kebab` is defined once, in `utils.py`.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/_support/names.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- every importer of `substrate._support.names` keeps working
- `utils.py` imports only the standard library, so no import cycle passes through it

## artifact contract

### Files created

- `src/substrate/utils.py`

### Files modified

- `src/substrate/_support/names.py`

### Edits

Create `src/substrate/utils.py`:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Helpers that more than one area of the library calls."""

from __future__ import annotations

import re


def kebab(name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "-", name).lower().replace("_", "-")
```

`src/substrate/_support/names.py`, lines 3–6, old:

```python
import re as _re
from typing import NewType as _NewType

ProducerKind = _NewType("ProducerKind", str)
```

New:

```python
from typing import NewType as _NewType

from ..utils import kebab

__all__ = [
    "CanonicalValue",
    "ContentHash",
    "InstanceId",
    "ProducerKind",
    "RouteId",
    "TriggerId",
    "ViewName",
    "_wire_kind",
    "always",
    "kebab",
]

ProducerKind = _NewType("ProducerKind", str)
```

`src/substrate/_support/names.py`, lines 12–19 of the file before this card, old:

```python
CanonicalValue = _NewType("CanonicalValue", str)


def kebab(name: str) -> str:
    return _re.sub(r"(?<!^)(?=[A-Z])", "-", name).lower().replace("_", "-")


def _wire_kind(t: type) -> str:
```

New:

```python
CanonicalValue = _NewType("CanonicalValue", str)


def _wire_kind(t: type) -> str:
```

### Content assertions

- `grep -q "^def kebab" src/substrate/utils.py` returns 0
- `sh -c '! grep -q "^def kebab" src/substrate/_support/names.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/utils.py src/substrate/_support/names.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/utils.py src/substrate/_support/names.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/utils.py src/substrate/_support/names.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "[utils.py]"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_typed_topology.py tests/kernel/test_routes.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`kebab` lives in `utils.py`, its old path gives the same function, and the checks return 0.

## notes

The closing cards remove `_support/`, so no card runs `ruff-form.toml` or the structure test on it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
