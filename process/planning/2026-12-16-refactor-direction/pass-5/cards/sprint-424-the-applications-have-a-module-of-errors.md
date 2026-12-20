---
id: 424
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 424 — the applications have a module of errors

*Committed in substrate-ui.*

## scope

`launch/exceptions.py` holds `ManifestError`, with its path, its cause and its text. `catalog.py`, which raises it, and the test that reads it import it from there.

## prerequisites

- 419 (changes `tests/orchestration/test_modules_import_alone.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Errors, internal code, tooling"
- `launch/catalog.py`
- `tests/orchestration/applications/test_application_manifests.py`
- `tests/orchestration/test_modules_import_alone.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The text is still `application manifest at <path>: <cause>`, and `path` and `cause` are kept.
- A malformed manifest is skipped or raised as `on_error` says.

## artifact contract

### Files created

- `launch/exceptions.py`

### Files modified

- `launch/catalog.py`
- `tests/orchestration/applications/test_application_manifests.py`
- `tests/orchestration/test_modules_import_alone.py`, one line of its list
- `WORKING_AGREEMENT.md`, one row and a new one

### Edits

Line numbers are those of `c8944615`.

**`launch/exceptions.py`**, the whole file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The error of an application's manifest: which file it is, and what is wrong with it."""

from __future__ import annotations

from pathlib import Path


class ManifestError(Exception):
    def __init__(self, path: Path, cause: str) -> None:
        super().__init__(f"application manifest at {path}: {cause}")
        self.path = path
        self.cause = cause
```

**`launch/catalog.py`**, line 18. Old:

```python
from msgspec import Struct

```

New:

```python
from msgspec import Struct

from launch.exceptions import ManifestError

```

Lines 35–41. The class goes:

```python
class ManifestError(Exception):
    def __init__(self, path: Path, cause: str) -> None:
        super().__init__(f"application manifest at {path}: {cause}")
        self.path = path
        self.cause = cause


```

In `__all__`, the line goes:

```python
    "ManifestError",
```

**`tests/orchestration/applications/test_application_manifests.py`**, lines 17–22. Old:

```python
from launch.catalog import (
    ApplicationSpec,
    ManifestError,
    load_manifests,
    spec_to_wire,
)
```

New:

```python
from launch.catalog import ApplicationSpec, load_manifests, spec_to_wire
from launch.exceptions import ManifestError
```

**`tests/orchestration/test_modules_import_alone.py`**, in `_EXPECTED["launch"]`. Old:

```python
        "launch.catalog",
```

New:

```python
        "launch.catalog",
        "launch.exceptions",
```

**`WORKING_AGREEMENT.md`**, the row of `launch/catalog.py`. Old:

```
`ApplicationRuns`, `ManifestError`, `load_manifests`,
```

New:

```
`ApplicationRuns`, `load_manifests`,
```

Below that row, a new one:

```
| The error of an application's manifest: `ManifestError` | `launch/exceptions.py` | Carries the manifest's `path` and the `cause`; `load_manifests` raises it or passes over the file, as `on_error` says. Writes no state. |
```

### Content assertions

- `sh -c '! grep -nE "^class .*(Exception|Error)\)" launch/catalog.py'`
- `sh -c '! git grep -nE "from launch\.catalog import .*ManifestError" -- "*.py"'`

### Command exit codes

- `uv run --project . ruff check launch tests/orchestration/applications tests/orchestration/test_modules_import_alone.py` returns 0
- `uv run --project . ruff format --check launch tests/orchestration/applications tests/orchestration/test_modules_import_alone.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400 launch/exceptions.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check launch/exceptions.py launch/catalog.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/applications tests/test_server_applications_223.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_application_manifests.py` reads the text and the path of the error.

## rules

- 6: the package's error stands in its errors module.

## done criteria

`launch/` defines its error in `exceptions.py` and nowhere else.

## notes

The two comments that open with `NOTE:`, in `launch/__init__.py` and `launch/catalog.py`, stay: the group `backend` carries them out when it moves the folder. `git add launch/exceptions.py` before the gates that list tracked files.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One home and its old place, with the tests that name them, one concept.
