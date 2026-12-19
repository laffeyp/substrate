---
id: 005
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 005 — one loop reads a file to its end

## scope

`_read_bytes_nofollow` in `record/record_reader.py` calls `read_all` from `record/utils.py` in place of its own copy of the loop. The loop is then written once in the library.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, "The code inside the files", pass 3
- `src/substrate/record/record_reader.py`
- `src/substrate/record/utils.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The function returns the same bytes, refuses a symbolic link as before, and closes the file on every path.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/record_reader.py`

### Edits

**`src/substrate/record/record_reader.py`**, line 18. Old:

```python
from .utils import fsync_dir
```

New:

```python
from .utils import fsync_dir, read_all
```

**`src/substrate/record/record_reader.py`**, lines 34–45. Old:

```python
def _read_bytes_nofollow(path: Path) -> bytes:
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(path, flags)
    try:
        chunks: list[bytes] = []
        while True:
            chunk = os.read(fd, 1 << 20)
            if not chunk:
                return b"".join(chunks)
            chunks.append(chunk)
    finally:
        os.close(fd)
```

New:

```python
def _read_bytes_nofollow(path: Path) -> bytes:
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(path, flags)
    try:
        return read_all(fd)
    finally:
        os.close(fd)
```

### Content assertions

- `sh -c 'test "$(git grep -n "chunks.append(chunk)" -- src/substrate/record | wc -l)" -eq 1'`
- `sh -c 'grep -q "return read_all(fd)" src/substrate/record/record_reader.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/record_reader.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/record_reader.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: the function uses the existing `read_all`.

## done criteria

`record/utils.py` holds the only loop that reads a file to its end.

## notes

`_hot_tail_frames` in the same file also calls `os.read`, at line 268. It reads backwards in blocks until it finds a seq, which is another job, and it stays.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
