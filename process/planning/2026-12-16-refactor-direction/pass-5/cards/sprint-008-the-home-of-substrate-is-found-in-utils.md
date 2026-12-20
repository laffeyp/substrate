---
id: 008
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 008 — the home of substrate is found in `utils.py`

## scope

`substrate_home` is defined in `src/substrate/utils.py`. `src/substrate/installation/home.py` only re-exports it.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the table under "The packages that leave"
- `src/substrate/utils.py`
- `src/substrate/installation/home.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `$SUBSTRATE_HOME` is read at each call. An empty value counts as unset.
- `substrate.installation.home.substrate_home` and `substrate.substrate_home` are the function of `utils.py`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/utils.py`
- `src/substrate/installation/home.py`

### Edits

Line numbers are those of the files at `de6c351f`.

**`src/substrate/utils.py`**, line 7. Old:

```python
import re
```

New:

```python
import os
import re
from pathlib import Path
```

**`src/substrate/utils.py`**, lines 19–20. Old:

```python
def kebab(name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "-", name).lower().replace("_", "-")
```

New:

```python
def kebab(name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "-", name).lower().replace("_", "-")


def substrate_home() -> Path:
    configured = os.environ.get("SUBSTRATE_HOME")
    return Path(configured) if configured else Path.home() / ".substrate"
```

**`src/substrate/installation/home.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The old path of `substrate_home`, kept for the modules that still import it."""

from ..utils import substrate_home

__all__ = ["substrate_home"]
```

### Content assertions

```
uv run --locked --extra dev --python 3.12 python -c '
import substrate
from substrate.installation.home import substrate_home as old
from substrate.utils import substrate_home
assert substrate.substrate_home is old is substrate_home
assert substrate_home.__module__ == "substrate.utils"
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/utils.py src/substrate/installation/home.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/utils.py src/substrate/installation/home.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/utils.py src/substrate/installation/home.py` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py tests/tools/test_bash_environment.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 7: a helper that several areas call stands in the library's `utils.py`.
- 12: the function is moved, and one definition is left.

## done criteria

The function is defined once, in `utils.py`.

## notes

The contract that keeps files and clocks out of the parts that only declare reads each part's own imports, not those of `utils.py`, so `os` and `pathlib` may stand there. `lint-imports` is run for that reason.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
