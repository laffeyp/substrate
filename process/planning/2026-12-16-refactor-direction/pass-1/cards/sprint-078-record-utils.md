# Sprint 078 — `record/utils.py` holds `fsync_dir`

---
id: 078
status: pending
phase: 1
pass_kind: architecture
---

## scope

Create `src/substrate/record/utils.py` with `fsync_dir`, moved from `src/substrate/record/blobstore.py`. `blobstore.py` imports and re-exports it. The checkable property: the function is defined once, in `record/utils.py`, and its three callers keep working.

## prerequisites

- the core cards, 001–048. **Built before 061.**

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The target tree" and "Placement of the rest of `_support/`"
- `src/substrate/record/blobstore.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- the function's body is unchanged
- `record_reader.py` and `record_writer.py` still import `fsync_dir` from `blobstore.py` until cards 064 and 063; `fsync_dir as fsync_dir` is the explicit re-export `mypy --strict` asks for
- `record/utils.py` imports only the standard library; no cycle

## artifact contract

### Files created

- `src/substrate/record/utils.py`

### Files modified

- `src/substrate/record/blobstore.py`

### Edits

Create `src/substrate/record/utils.py`:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The helper the run record's modules share: flushing a directory to disk."""

from __future__ import annotations

import os
from pathlib import Path


def fsync_dir(directory: Path) -> None:
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
    dfd = os.open(directory, flags)
    try:
        os.fsync(dfd)
    finally:
        os.close(dfd)
```

The line numbers of `src/substrate/record/blobstore.py` are the file before this card.

`src/substrate/record/blobstore.py`, lines 20–21, old:

```python
from .._support.errors import CRCMismatchError
from ..event import BlobRef
```

New:

```python
from .._support.errors import CRCMismatchError
from ..event import BlobRef
from .utils import fsync_dir as fsync_dir
```

`src/substrate/record/blobstore.py`, lines 75–90, the end of the file, old:

```python
def _read_all(fd: int) -> bytes:
    chunks: list[bytes] = []
    while True:
        chunk = os.read(fd, 1 << 20)
        if not chunk:
            return b"".join(chunks)
        chunks.append(chunk)


def fsync_dir(directory: Path) -> None:
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
    dfd = os.open(directory, flags)
    try:
        os.fsync(dfd)
    finally:
        os.close(dfd)
```

New:

```python
def _read_all(fd: int) -> bytes:
    chunks: list[bytes] = []
    while True:
        chunk = os.read(fd, 1 << 20)
        if not chunk:
            return b"".join(chunks)
        chunks.append(chunk)
```

### Content assertions

- `grep -q "^def fsync_dir" src/substrate/record/utils.py` returns 0
- `sh -c 'test "$(grep -rh --include="*.py" "^def fsync_dir" src/substrate | wc -l | tr -d " ")" = 1'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/utils.py src/substrate/record/blobstore.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/utils.py src/substrate/record/blobstore.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/record/utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/utils.py src/substrate/record/blobstore.py src/substrate/record/record_reader.py src/substrate/record/record_writer.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "record/utils.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_blob_claim_check.py tests/record/test_blob_path_traversal.py tests/record/test_record_writer.py tests/record/test_damage_inside_a_record.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`fsync_dir` lives in `record/utils.py`, `record/blobstore.py` gives the same function, and the checks return 0.

## notes

`record/utils.py` is finished here. Cards 063 and 064 point `record_writer.py` and `record_reader.py` at it; card 061, built after them, turns the re-export in `blobstore.py` into a plain import.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
