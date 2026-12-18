# Sprint 238 — finish `tests/kernel/test_robustness_storage_and_cooldown.py`

---
id: 238
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/test_robustness_storage_and_cooldown.py` imports `BLOB_THRESHOLD_BYTES` and `BusLockedError` from the modules that define them, and gains a module docstring: one sentence saying what it tests.

## prerequisites

- 004 (defines `BusLockedError` in `src/substrate/exceptions.py`)
- 019 (defines `BLOB_THRESHOLD_BYTES` in `src/substrate/runtime/payload_resolution.py`)

## context_files

- `tests/kernel/test_robustness_storage_and_cooldown.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_robustness_storage_and_cooldown.py`

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_robustness_storage_and_cooldown.py`

### Edits

Lines 1–7, old:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

import pytest

from substrate._support.limits import BLOB_THRESHOLD_BYTES
from substrate._support.errors import BusLockedError
```

New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the lock on a persistent record, Trigger cooldowns and the blob of an oversized input."""

import pytest

from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES
from substrate.exceptions import BusLockedError
```

### Content assertions

- `grep -qxF '"""Tests the lock on a persistent record, Trigger cooldowns and the blob of an oversized input."""' tests/kernel/test_robustness_storage_and_cooldown.py` returns 0
- `sh -c '! grep -q "substrate\._support" tests/kernel/test_robustness_storage_and_cooldown.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_robustness_storage_and_cooldown.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_robustness_storage_and_cooldown.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_robustness_storage_and_cooldown.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_robustness_storage_and_cooldown.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file names no `substrate._support` module, opens with its sentence, and its tests pass.

## notes

Line 10 imports `tests.kernel.robustness_topologies`; the closing card that moves the test folders changes that path.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
