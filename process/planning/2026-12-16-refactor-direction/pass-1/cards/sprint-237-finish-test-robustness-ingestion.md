# Sprint 237 — finish `tests/kernel/test_robustness_ingestion.py`

---
id: 237
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/test_robustness_ingestion.py` imports `BLOB_THRESHOLD_BYTES`, `safe_raw` and `try_canonical` from the modules that define them, and opens with one sentence saying what it tests.

## prerequisites

- 008 (defines `safe_raw` and `try_canonical` in `src/substrate/encoding.py`)
- 019 (defines `BLOB_THRESHOLD_BYTES` in `src/substrate/runtime/payload_resolution.py`)

## context_files

- `tests/kernel/test_robustness_ingestion.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_robustness_ingestion.py`

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_robustness_ingestion.py`

### Edits

Lines 3–11, old:

```python
"""Priority-1 robustness tests: the sanitize-or-log cluster, blob offload, persistent
locking, trigger-level logical cooldown, view-failure finalisation, and the empty-View
registration guard. These cover the external-review findings — every ingestion point
that accepts user values must record an event or sanitize, never crash the writer."""

import math

from substrate._support.limits import BLOB_THRESHOLD_BYTES
from substrate._support.encoding import safe_raw, try_canonical
```

New:

```python
"""Tests that a bad value is logged and an oversized one stored as a blob, with no crash."""

import math

from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES
from substrate.encoding import safe_raw, try_canonical
```

### Content assertions

- `grep -qxF '"""Tests that a bad value is logged and an oversized one stored as a blob, with no crash."""' tests/kernel/test_robustness_ingestion.py` returns 0
- `sh -c '! grep -q "substrate\._support" tests/kernel/test_robustness_ingestion.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_robustness_ingestion.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_robustness_ingestion.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_robustness_ingestion.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_robustness_ingestion.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file names no `substrate._support` module, opens with its sentence, and its tests pass.

## notes

The locking, cooldown and View-failure tests the old docstring names are in `test_robustness_storage_and_cooldown.py` and `test_robustness_failures.py`. Line 15 imports `tests.kernel.robustness_topologies`; the closing card that moves the test folders changes that path.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
