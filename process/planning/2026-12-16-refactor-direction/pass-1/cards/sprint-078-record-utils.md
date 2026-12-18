# Sprint 078 — `record/utils.py` holds `read_all` and `fsync_dir`

---
id: 078
status: pending
phase: 1
pass_kind: architecture
---

## scope

Create `src/substrate/record/utils.py` with the two helpers several `record/` modules call, moved from `src/substrate/record/blobstore.py`: `fsync_dir`, and `_read_all` under the name `read_all`. `blobstore.py` imports both. The checkable property: each is defined once under its public name, in `record/utils.py`, and every caller keeps working.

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

- both bodies are unchanged
- `record_reader.py` and `record_writer.py` still import `fsync_dir` from `blobstore.py` until cards 064 and 063; `fsync_dir as fsync_dir` is the explicit re-export `mypy --strict` asks for
- no other module imports `_read_all` from `blobstore.py`, so it needs no re-export; `record/live.py` keeps its own private copy until card 064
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
"""Helpers the run record's modules share: reading a file to its end, and flushing a directory."""

from __future__ import annotations

import os
from pathlib import Path


def read_all(fd: int) -> bytes:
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
from .utils import fsync_dir as fsync_dir, read_all
```

`src/substrate/record/blobstore.py`, lines 63–90, the end of the file, old:

```python
        try:
            data = _read_all(fd)
        finally:
            os.close(fd)
        actual = hashlib.sha256(data).hexdigest()
        if actual != hex_digest:
            raise CRCMismatchError(
                f"blob {ref.sha256} content-hash mismatch (read bytes hash to sha256:{actual}) — corrupted blob"
            )
        return data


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
        try:
            data = read_all(fd)
        finally:
            os.close(fd)
        actual = hashlib.sha256(data).hexdigest()
        if actual != hex_digest:
            raise CRCMismatchError(
                f"blob {ref.sha256} content-hash mismatch (read bytes hash to sha256:{actual}) — corrupted blob"
            )
        return data
```

### Content assertions

- `sh -c 'test "$(grep -rhE --include="*.py" "^def (read_all|fsync_dir)\(" src/substrate | wc -l | tr -d " ")" = 2'` returns 0
- `sh -c 'test "$(grep -cE "^def (read_all|fsync_dir)\(" src/substrate/record/utils.py)" = 2'` returns 0
- `sh -c '! grep -q "_read_all" src/substrate/record/blobstore.py'` returns 0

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

Both helpers live in `record/utils.py`, `record/blobstore.py` still gives `fsync_dir`, and the checks return 0.

## notes

`record/utils.py` is finished here. Cards 063 and 064 point `record_writer.py` and `record_reader.py` at it, and 064 drops the copy in `record/live.py`. Card 061, built after them, turns the re-export in `blobstore.py` into a plain import.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
