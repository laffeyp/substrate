# Sprint 112 — The `installation` package states its name

---
id: 112
status: pending
phase: 1
pass_kind: architecture
---

## scope

Finish `src/substrate/installation/__init__.py` and `src/substrate/installation/home.py`: each opens with one plain sentence, and the package face imports `substrate_home` and lists it in `__all__`. Verifiable property: both modules pass the structure test and the form lint.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` ("Package faces")
- `src/substrate/installation/__init__.py`
- `src/substrate/installation/home.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `substrate.installation.home.substrate_home` keeps its path: substrate-ui imports it in 20 lines.

## artifact contract

### Files created

none

### Files modified

- `src/substrate/installation/__init__.py`
- `src/substrate/installation/home.py`

### Steps

**1.** `src/substrate/installation/__init__.py`, line 2, the end of the file, old:

```python
# Copyright (C) 2026 Peter Laffey
```

new:

```python
# Copyright (C) 2026 Peter Laffey
"""Exports `substrate_home`, which finds the directory substrate keeps its state in."""

from .home import substrate_home

__all__ = ["substrate_home"]
```

**2.** `src/substrate/installation/home.py`, lines 2–4, old:

```python
# Copyright (C) 2026 Peter Laffey
import os as _os
from pathlib import Path as _Path
```

new:

```python
# Copyright (C) 2026 Peter Laffey
"""Finds the directory substrate keeps its state in: `$SUBSTRATE_HOME`, else `~/.substrate`."""

import os as _os
from pathlib import Path as _Path
```

### Content assertions

- `grep -qxF '__all__ = ["substrate_home"]' src/substrate/installation/__init__.py`
- `grep -q '^"""Finds the directory substrate keeps its state in' src/substrate/installation/home.py`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/installation/__init__.py src/substrate/installation/home.py`
- `RUN ruff format --check src/substrate/installation/__init__.py src/substrate/installation/home.py`
- `RUN ruff check --config ruff-form.toml src/substrate/installation/__init__.py src/substrate/installation/home.py`
- `RUN mypy src/substrate/installation/__init__.py src/substrate/installation/home.py`
- `RUN pytest tests/test_structure.py --runxfail -k "installation/__init__.py or installation/home.py"`
- `RUN pytest tests/agents/tools/test_background_task_table.py`

## done criteria

`substrate.installation` states its public name, and both modules meet the form.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` names no tag; the card is behavior-preserving.
- [x] Assertions and commands run as written.
- [x] Observation contract not required (`architecture`).
- [x] Two files, one concept.
