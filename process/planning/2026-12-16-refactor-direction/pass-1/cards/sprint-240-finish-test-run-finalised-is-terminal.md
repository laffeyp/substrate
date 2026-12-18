# Sprint 240 — finish `tests/kernel/test_run_finalised_is_terminal.py`

---
id: 240
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/test_run_finalised_is_terminal.py` imports its kinds from `substrate.event.kinds` and gains a module docstring: one sentence saying what it tests.

## prerequisites

- The `core` card that creates `src/substrate/event/kinds.py`.

## context_files

- `tests/kernel/test_run_finalised_is_terminal.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_run_finalised_is_terminal.py`

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_run_finalised_is_terminal.py`

### Edits

Lines 1–12, old:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from msgspec import Struct

from substrate._support.kinds import RUN_FINALISED, RUN_STARTED
```

New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that each `RunFinalised` closes its run, and the next frame starts a new run."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from msgspec import Struct

from substrate.event.kinds import RUN_FINALISED, RUN_STARTED
```

### Content assertions

- `grep -qxF '"""Tests that each `RunFinalised` closes its run, and the next frame starts a new run."""' tests/kernel/test_run_finalised_is_terminal.py` returns 0
- `sh -c '! grep -q "substrate\._support" tests/kernel/test_run_finalised_is_terminal.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_run_finalised_is_terminal.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_run_finalised_is_terminal.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_run_finalised_is_terminal.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_run_finalised_is_terminal.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file names no `substrate._support` module, opens with its sentence, and its tests pass.

## notes

None.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
