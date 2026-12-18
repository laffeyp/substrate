# Sprint 211 — finish `tests/kernel/robustness_topologies.py`

---
id: 211
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/robustness_topologies.py` imports `BLOB_THRESHOLD_BYTES` and `ViewName` from the modules that define them, and opens with one sentence saying what it holds.

## prerequisites

- The `core` cards that define `BLOB_THRESHOLD_BYTES` in `src/substrate/runtime/payload_resolution.py` and `ViewName` in `src/substrate/view/definition.py`.

## context_files

- `tests/kernel/robustness_topologies.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/robustness_topologies.py`

### Invariants

- No topology, class or function in the file changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/robustness_topologies.py`

### Edits

Lines 1–16, old:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
from enum import StrEnum

from msgspec import Struct

from substrate._support.limits import BLOB_THRESHOLD_BYTES
from substrate._support.names import ViewName
from substrate.event import Subscription
from substrate.producer.definition import Producer
from substrate.termination.policy import Decision, TerminationPolicy
from substrate.topology.definition import Initial, Topology
from substrate.trigger import Logical, PerEvent, PerKey, Trigger
from substrate.view.definition import View
from substrate.termination.recipes import threshold_count
from substrate.termination.policy import quiescence
```

New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Small topologies the robustness tests run: bad values, blobs, cooldowns and failing parts."""

from enum import StrEnum

from msgspec import Struct

from substrate.event import Subscription
from substrate.producer.definition import Producer
from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES
from substrate.termination.policy import Decision, TerminationPolicy
from substrate.topology.definition import Initial, Topology
from substrate.trigger import Logical, PerEvent, PerKey, Trigger
from substrate.view.definition import View, ViewName
from substrate.termination.recipes import threshold_count
from substrate.termination.policy import quiescence
```

### Content assertions

- `grep -qxF '"""Small topologies the robustness tests run: bad values, blobs, cooldowns and failing parts."""' tests/kernel/robustness_topologies.py` returns 0
- `sh -c '! grep -q "_support" tests/kernel/robustness_topologies.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/robustness_topologies.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/robustness_topologies.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/robustness_topologies.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_robustness_failures.py tests/kernel/test_robustness_ingestion.py tests/kernel/test_robustness_storage_and_cooldown.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file names no `_support` module, opens with its sentence, and the three test files that run its topologies pass.

## notes

The file holds no tests; the three test files named above import it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
