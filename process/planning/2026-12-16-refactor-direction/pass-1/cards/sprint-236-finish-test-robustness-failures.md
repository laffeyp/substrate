# Sprint 236 — finish `tests/kernel/test_robustness_failures.py`

---
id: 236
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/test_robustness_failures.py` imports `ViewName` from `substrate.view.definition` and `RegistrationError` from `substrate.exceptions`, and gains a module docstring: one sentence saying what it tests.

## prerequisites

- The `core` cards that define `ViewName` in `src/substrate/view/definition.py` and `RegistrationError` in `src/substrate/exceptions.py`.

## context_files

- `tests/kernel/test_robustness_failures.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_robustness_failures.py`

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_robustness_failures.py`

### Edits

Lines 1–13, old:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

import pytest

from substrate._support.names import ViewName
from substrate.event import Subscription
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.topology.definition import Initial, Topology
from substrate.topology.registration import RegistrationError
from substrate.view.definition import View
from substrate.testing_support.assertions import assert_event
```

New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a failing View, policy or finalisation payload ends the run with a record of it."""

import pytest

from substrate.event import Subscription
from substrate.exceptions import RegistrationError
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.topology.definition import Initial, Topology
from substrate.view.definition import View, ViewName
from substrate.testing_support.assertions import assert_event
```

### Content assertions

- `grep -qxF '"""Tests that a failing View, policy or finalisation payload ends the run with a record of it."""' tests/kernel/test_robustness_failures.py` returns 0
- `grep -qxF 'from substrate.exceptions import RegistrationError' tests/kernel/test_robustness_failures.py` returns 0
- `sh -c '! grep -q "substrate\._support" tests/kernel/test_robustness_failures.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_robustness_failures.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_robustness_failures.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_robustness_failures.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_robustness_failures.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file names no `substrate._support` module, opens with its sentence, and its tests pass.

## notes

Line 14 imports `tests.kernel.robustness_topologies`; the closing card that moves the test folders changes that path.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
