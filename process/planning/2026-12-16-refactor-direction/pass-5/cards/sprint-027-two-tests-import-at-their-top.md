---
id: 027
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 027 — two tests import at their top

## scope

`test_responder_protocol.py` and `command_line/test_command_line_responder_cancel.py`, under `tests/substrate_language_models/`, import what they use at the top of the file. The first is named for the behavior it tests.

## prerequisites

- 014 (moves both files)
- 016 (changes the Responder the second one tests)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_language_models/test_responder_protocol.py`
- `tests/substrate_language_models/command_line/test_command_line_responder_cancel.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- The test of the cancel does not change but for the place of one import.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_language_models/test_responder_protocol.py`
- `tests/substrate_language_models/command_line/test_command_line_responder_cancel.py`

### Edits

**`test_responder_protocol.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that any class with a `respond` is a Responder."""

import pytest

from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import (
    ModelRequest,
    ModelResponse,
    ModelUsage,
    Responder,
)


class Shouting:
    async def respond(self, request: ModelRequest) -> ModelResponse:
        usage = ModelUsage(model="shouting", prompt_tokens=0, completion_tokens=0, wall_ms=0)
        return ModelResponse(text=request.prompt.upper(), usage=usage)


@pytest.mark.parametrize("responder", [DeterministicResponder(seed=1), Shouting()])
def test_a_class_with_respond_is_a_responder_and_inherits_nothing(responder):
    assert isinstance(responder, Responder)
    assert Responder not in type(responder).__mro__
```

**`test_command_line_responder_cancel.py`**, lines 7–8 at `de6c351f`. Old:

```python
import asyncio
from pathlib import Path
```

New:

```python
import asyncio
import subprocess
from pathlib import Path
```

**`test_command_line_responder_cancel.py`**, lines 14–17 at `de6c351f`. Old:

```python
def _alive(pid: int) -> bool:
    import subprocess

    state = subprocess.run(
```

New:

```python
def _alive(pid: int) -> bool:
    state = subprocess.run(
```

### Content assertions

- `sh -c '! grep -nE "^ +(from|import) " tests/substrate_language_models/test_responder_protocol.py tests/substrate_language_models/command_line/test_command_line_responder_cancel.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001,PLC0415,PT011,F401 tests/substrate_language_models/test_responder_protocol.py tests/substrate_language_models/command_line/test_command_line_responder_cancel.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_language_models/test_responder_protocol.py tests/substrate_language_models/command_line/test_command_line_responder_cancel.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_language_models/test_responder_protocol.py tests/substrate_language_models/command_line/test_command_line_responder_cancel.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 9: imports sit at the top of the module.
- 21: the name says the behavior.

## done criteria

`PLC0415` finds nothing in either file.

## notes

The old test also asserted that `Responder`, imported twice from one module, is itself. That tested the import system, and it goes.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
