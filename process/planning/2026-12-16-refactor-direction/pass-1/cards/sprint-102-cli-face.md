# Sprint 102 — The `cli` package states its names

---
id: 102
status: pending
phase: 1
pass_kind: architecture
---

## scope

Finish `src/substrate/cli/__init__.py`: it imports its errors from `substrate.exceptions`, takes `_resolve_version`, which only it calls, from `cli/_common.py`, and lists its public names in `__all__`. Verifiable property: the module passes the structure test and the form lint, and `_resolve_version` is defined in it alone.

## prerequisites

- 004 (defines `CRCMismatchError` and `RecordGapError` in `src/substrate/exceptions.py`)
- 101 (leaves `cli/_common.py` as quoted here)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` ("The target tree", "Package faces", "Errors")
- `src/substrate/cli/__init__.py`
- `src/substrate/cli/_common.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `main` is defined before the command modules are imported, because each of them runs `from . import main`.
- The `NOTE` comment in `cli/__init__.py` stays: pass 4 carries it out.

## artifact contract

### Files created

none

### Files modified

- `src/substrate/cli/__init__.py`
- `src/substrate/cli/_common.py`

### Steps

**1.** `src/substrate/cli/__init__.py`, lines 7–15, old:

```python
from __future__ import annotations

import click

from .._support.errors import CRCMismatchError, RecordGapError
from ._common import _resolve_version


class RecordReadingGroup(click.Group):
```

new:

```python
from __future__ import annotations

from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _dist_version

import click

from ..exceptions import CRCMismatchError, RecordGapError
from .interpreter import own_interpreter_env, release_python_home


def _resolve_version() -> str:
    try:
        return _dist_version("substrate-kernel")
    except PackageNotFoundError:  # pragma: no cover — bare source tree, no installed metadata
        return "0.0.0"


class RecordReadingGroup(click.Group):
```

**2.** `src/substrate/cli/__init__.py`, lines 44–47, the end of the file, old:

```python
    stats,
    tail,
    validate,
)
```

new:

```python
    stats,
    tail,
    validate,
)

__all__ = ["main", "own_interpreter_env", "release_python_home"]
```

**3.** `src/substrate/cli/_common.py`, lines 7–10 as card 101 leaves it, old:

```python
from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _dist_version
from pathlib import Path
from typing import Any
```

new:

```python
from pathlib import Path
from typing import Any
```

**4.** `src/substrate/cli/_common.py`, lines 42–44 as card 101 leaves it, old:

```python
    "_producer_label",
    "_resolve_version",
    "_resume_maybe_tailing",
```

new:

```python
    "_producer_label",
    "_resume_maybe_tailing",
```

**5.** `src/substrate/cli/_common.py`, lines 68–77 as card 101 leaves it, the end of the file, old:

```python
    return await _drive_maybe_tailing(
        rt.resume(topology, resume_event=resume_event), record_root, tail_live, verbose
    )


def _resolve_version() -> str:
    try:
        return _dist_version("substrate-kernel")
    except PackageNotFoundError:  # pragma: no cover — bare source tree, no installed metadata
        return "0.0.0"
```

new:

```python
    return await _drive_maybe_tailing(
        rt.resume(topology, resume_event=resume_event), record_root, tail_live, verbose
    )
```

### Content assertions

- `grep -qxF '__all__ = ["main", "own_interpreter_env", "release_python_home"]' src/substrate/cli/__init__.py`
- `sh -c '! grep -nE "_support|_common" src/substrate/cli/__init__.py'`
- `sh -c '! grep -n "_resolve_version" src/substrate/cli/_common.py'`
- `grep -q '^# NOTE: what is the cli used for' src/substrate/cli/__init__.py`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/cli/__init__.py src/substrate/cli/_common.py`
- `RUN ruff format --check src/substrate/cli/__init__.py src/substrate/cli/_common.py`
- `RUN ruff check --config ruff-form.toml src/substrate/cli/__init__.py src/substrate/cli/_common.py`
- `RUN mypy src/substrate/cli/__init__.py src/substrate/cli/_common.py`
- `RUN pytest tests/test_structure.py --runxfail -k "cli/__init__.py"`
- `RUN pytest tests/command_line`

## done criteria

`substrate.cli` states its public names and holds the version helper only it calls.

## notes

- The import of the command modules stays at the foot of `cli/__init__.py` with its `# noqa: E402, F401`: each command module registers itself on `main`, so it can load only after `main` exists. The form lists this exception.
- `__all__` holds the names that code outside `cli/` imports from it and that are not tests: `main` (`__main__.py`, `pyproject.toml`), `own_interpreter_env` (`research/assay/coding.py`, substrate-ui) and `release_python_home` (substrate-ui).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` names no tag; the card is behavior-preserving.
- [x] Assertions and commands run as written.
- [x] Observation contract not required (`architecture`).
- [x] Two files, one concept.
