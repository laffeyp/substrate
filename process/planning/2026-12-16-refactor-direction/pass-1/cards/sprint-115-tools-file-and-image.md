# Sprint 115 — Finish `tools/file_tools.py` and `tools/image_tools.py`

---
id: 115
status: pending
phase: 1
pass_kind: architecture
---

## scope

Finish `src/substrate/tools/file_tools.py` and `src/substrate/tools/image_tools.py`: each opens with one plain sentence and holds every import at the top, both import the argument helpers from `tools/utils.py`, and `file_tools.py` imports `ToolCancelled` from `tools/exceptions.py`. Verifiable property: both modules pass the structure test and the form lint.

## prerequisites

- 113 (creates `src/substrate/tools/exceptions.py`)
- 114 (creates `src/substrate/tools/utils.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` ("Errors", "Tooling, as installed")
- `src/substrate/tools/file_tools.py`
- `src/substrate/tools/image_tools.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No tool's behavior, limits or messages change.

## artifact contract

### Files created

none

### Files modified

- `src/substrate/tools/file_tools.py`
- `src/substrate/tools/image_tools.py`

### Steps

**1.** `src/substrate/tools/file_tools.py`, lines 2–18, old:

```python
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import re
from pathlib import Path
from typing import Annotated, Any

from msgspec import Meta, Struct

from substrate.tools.tool import (
    ToolCancelled,
    ToolContext,
    as_boolean,
    positive_integer,
    resolve_path,
)
```

new:

```python
# Copyright (C) 2026 Peter Laffey
"""Defines the tools that read, list, search, edit and write files."""

from __future__ import annotations

import fnmatch
import os
import re
import threading
from pathlib import Path
from typing import Annotated, Any

from msgspec import Meta, Struct

from substrate.tools.exceptions import ToolCancelled
from substrate.tools.tool import ToolContext
from substrate.tools.utils import as_boolean, positive_integer, resolve_path
```

**2.** `src/substrate/tools/file_tools.py`, lines 90–94, old:

```python
def walk_files(where: Path, ctx: ToolContext | None = None) -> Any:
    import os
    import threading

    stop = threading.Event()
```

new:

```python
def walk_files(where: Path, ctx: ToolContext | None = None) -> Any:
    stop = threading.Event()
```

**3.** `src/substrate/tools/file_tools.py`, lines 108–111, old:

```python
def _glob_parts_match(pat: list[str], parts: tuple[str, ...]) -> bool:
    import fnmatch

    if not pat:
```

new:

```python
def _glob_parts_match(pat: list[str], parts: tuple[str, ...]) -> bool:
    if not pat:
```

**4.** `src/substrate/tools/image_tools.py`, lines 2–12, old:

```python
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from msgspec import Struct

from substrate.tools.tool import ToolContext, resolve_path
```

new:

```python
# Copyright (C) 2026 Peter Laffey
"""Defines the tools that store an image file or a web page's screenshot in the run record."""

from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from msgspec import Struct

from substrate.record.blobstore import BlobStore
from substrate.tools.tool import ToolContext
from substrate.tools.utils import resolve_path
```

**5.** `src/substrate/tools/image_tools.py`, lines 23–29, old:

```python
def read_image(root: Path, args: ReadImage, ctx: ToolContext | None = None) -> dict[str, Any]:
    from substrate.record.blobstore import BlobStore

    import subprocess
    import tempfile

    path = resolve_path(root, args.path)
```

new:

```python
def read_image(root: Path, args: ReadImage, ctx: ToolContext | None = None) -> dict[str, Any]:
    path = resolve_path(root, args.path)
```

**6.** `src/substrate/tools/image_tools.py`, lines 90–94, old:

```python
) -> dict[str, Any]:
    import subprocess
    import tempfile

    url = str(args.url)
```

new:

```python
) -> dict[str, Any]:
    url = str(args.url)
```

### Content assertions

- `grep -qx 'from substrate.tools.exceptions import ToolCancelled' src/substrate/tools/file_tools.py`
- `grep -qx 'from substrate.tools.utils import as_boolean, positive_integer, resolve_path' src/substrate/tools/file_tools.py`
- `grep -qx 'from substrate.tools.utils import resolve_path' src/substrate/tools/image_tools.py`
- `grep -qx 'from substrate.record.blobstore import BlobStore' src/substrate/tools/image_tools.py`
- `sh -c '! grep -nE "^    (import|from) " src/substrate/tools/file_tools.py src/substrate/tools/image_tools.py'`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/tools/file_tools.py src/substrate/tools/image_tools.py`
- `RUN ruff format --check src/substrate/tools/file_tools.py src/substrate/tools/image_tools.py`
- `RUN ruff check --config ruff-form.toml src/substrate/tools/file_tools.py src/substrate/tools/image_tools.py`
- `RUN mypy src/substrate/tools/file_tools.py src/substrate/tools/image_tools.py`
- `RUN pytest tests/test_structure.py --runxfail -k "tools/file_tools.py or tools/image_tools.py"`
- `RUN pytest tests/agents/tools/test_file_tools.py tests/agents/tools/test_walking_tools_bounded.py tests/agents/tools/test_read_tool_arguments.py tests/agents/tools/test_edit_and_write_arguments.py`

## done criteria

Both modules meet the form.

## notes

- `tests/agents/tools/test_read_tool_arguments.py:188` and `:212` patch `run` on the `subprocess` module itself, so the patches reach `image_tools.py` through the top import.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` names no tag; the card is behavior-preserving.
- [x] Assertions and commands run as written.
- [x] Observation contract not required (`architecture`).
- [x] Two files, one concept.
