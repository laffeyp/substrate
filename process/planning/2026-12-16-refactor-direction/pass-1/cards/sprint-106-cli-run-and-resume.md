# Sprint 106 — Finish the `run` and `resume` commands

---
id: 106
status: pending
phase: 1
pass_kind: architecture
---

## scope

Finish `src/substrate/cli/run.py` and `src/substrate/cli/resume.py`: each opens with one plain sentence, imports its three errors from `substrate.exceptions`, and imports its helpers from `cli/utils.py`. Verifiable property: both modules pass the structure test and the form lint.

## prerequisites

- 004 (defines `BusLockedError` and `UnsupportedPlatformError` in `src/substrate/exceptions.py`)
- 031 (moves `RegistrationError` there)
- 101

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` ("Errors")
- `src/substrate/cli/run.py`
- `src/substrate/cli/resume.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The docstrings of the command functions do not change: click prints them as help.
- The exit codes do not change.

## artifact contract

### Files created

none

### Files modified

- `src/substrate/cli/run.py`
- `src/substrate/cli/resume.py`

### Steps

**1.** `src/substrate/cli/run.py`, line 3, old:

```python
"""`substrate run` (F-CLI-1)."""
```

new:

```python
"""Defines `substrate run`, which runs a topology from a module and writes its run record."""
```

**2.** `src/substrate/cli/run.py`, lines 14–19, old:

```python
from substrate._support.errors import BusLockedError, UnsupportedPlatformError
from substrate.runtime.execution import Runtime
from substrate.topology.registration import RegistrationError

from . import main
from ._common import (
```

new:

```python
from substrate.exceptions import BusLockedError, RegistrationError, UnsupportedPlatformError
from substrate.runtime.execution import Runtime

from . import main
from .utils import (
```

**3.** `src/substrate/cli/resume.py`, line 3, old:

```python
"""`substrate resume`."""
```

new:

```python
"""Defines `substrate resume`, which continues a paused run on its existing record."""
```

**4.** `src/substrate/cli/resume.py`, lines 13–18, old:

```python
from substrate._support.errors import BusLockedError, UnsupportedPlatformError
from substrate.runtime.execution import Runtime
from substrate.topology.registration import RegistrationError

from . import main
from ._common import (
```

new:

```python
from substrate.exceptions import BusLockedError, RegistrationError, UnsupportedPlatformError
from substrate.runtime.execution import Runtime

from . import main
from .utils import (
```

### Content assertions

- `grep -qxF 'from substrate.exceptions import BusLockedError, RegistrationError, UnsupportedPlatformError' src/substrate/cli/run.py`
- `grep -qxF 'from substrate.exceptions import BusLockedError, RegistrationError, UnsupportedPlatformError' src/substrate/cli/resume.py`
- `sh -c '! grep -nE "_common|_support|topology.registration" src/substrate/cli/run.py src/substrate/cli/resume.py'`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/cli/run.py src/substrate/cli/resume.py`
- `RUN ruff format --check src/substrate/cli/run.py src/substrate/cli/resume.py`
- `RUN ruff check --config ruff-form.toml src/substrate/cli/run.py src/substrate/cli/resume.py`
- `RUN mypy src/substrate/cli/run.py src/substrate/cli/resume.py`
- `RUN pytest tests/test_structure.py --runxfail -k "cli/run.py or cli/resume.py"`
- `RUN pytest tests/command_line tests/examples/test_examples_through_the_command_line.py`

## done criteria

Both command modules meet the form.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` names no tag; the card is behavior-preserving.
- [x] Assertions and commands run as written.
- [x] Observation contract not required (`architecture`).
- [x] Two files, one concept.
