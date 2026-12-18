# Sprint 063 — finish `record/locking.py` and `record/record_writer.py`

---
id: 063
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/record/locking.py` and `src/substrate/record/record_writer.py` import `fcntl` once, at the module top, take their errors from `exceptions.py`, and open with one sentence. The checkable property: neither file names `_support` or imports inside a function, and both pass the form checks.

## prerequisites

- 004, 017, 078

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Errors", "Docstrings" and "Tooling, as installed"
- `src/substrate/record/locking.py`
- `src/substrate/record/record_writer.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `fcntl` does not exist on Windows. Both modules still load there: the import at the top catches `ImportError`, as `_fullfsync_const` does today. `acquire_lock` still raises `UnsupportedPlatformError` there before it reads `fcntl`, and `_fullfsync_const` still returns `None`.
- on Linux and macOS every lock and fsync call is unchanged
- `record_writer.py` takes `fsync_dir` from `record/utils.py`
- `exceptions.py` imports nothing from `record/`, and `record/utils.py` only the standard library; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/locking.py`
- `src/substrate/record/record_writer.py`

### Edits

The line numbers of `src/substrate/record/locking.py` are the file before this card.

`src/substrate/record/locking.py`, lines 3–11, old:

```python
"""Persistent-bus locking (technical spec §11).

Persistent mode acquires an exclusive, non-blocking advisory file lock on
`<root>/.lock` before any read-modify of the root; failure raises BusLockedError
carrying the advisory contents. The lock is advisory and same-machine. Per-run mode
needs no lock (the run root is freshly created under a ULID run_id). Windows raises
UnsupportedPlatformError at configuration time — a PID-file fallback with a TOCTOU
window is not acceptable for a correctness primitive (N-PORT-1).
"""
```

New:

```python
"""The exclusive advisory lock on a run record's root: taking it, and releasing it."""
```

`src/substrate/record/locking.py`, lines 19–31, old:

```python
from pathlib import Path

from .._support.errors import BusLockedError, UnsupportedPlatformError


def acquire_lock(root: Path, *, start_time: float) -> int:
    if sys.platform == "win32":  # pragma: no cover - exercised on Windows CI only
        raise UnsupportedPlatformError(
            "persistent buses are unsupported on Windows in v1.0 (N-PORT-1)"
        )
    import fcntl

    root = Path(root)
```

New:

```python
from pathlib import Path

from ..exceptions import BusLockedError, UnsupportedPlatformError

try:
    import fcntl
except ImportError:  # pragma: no cover - Windows
    fcntl = None  # type: ignore[assignment]


def acquire_lock(root: Path, *, start_time: float) -> int:
    if sys.platform == "win32":  # pragma: no cover - exercised on Windows CI only
        raise UnsupportedPlatformError(
            "persistent buses are unsupported on Windows in v1.0 (N-PORT-1)"
        )
    root = Path(root)
```

`src/substrate/record/locking.py`, lines 54–58, old:

```python
def release_lock(fd: int) -> None:
    import fcntl

    try:
        fcntl.flock(fd, fcntl.LOCK_UN)
```

New:

```python
def release_lock(fd: int) -> None:
    try:
        fcntl.flock(fd, fcntl.LOCK_UN)
```

The line numbers of `src/substrate/record/record_writer.py` are the file as card 017 leaves it.

`src/substrate/record/record_writer.py`, lines 3–22, old:

```python
"""The run record's writer: the segment files, the fsync policies, and the manifest
(technical spec §3, §5).

Directory layout (§3.1):

    <run-root>/
      manifest.json            advisory index; rebuildable from segments
      events-000001.jsonl      sealed segment — immutable forever
      events-000002.open.jsonl hot segment — append-only, exactly one
      blobs/sha256/...         content-addressed payloads
      sidecar/                 off-bus diagnostics / writer stats

Sealing happens on ROLL (a segment exceeding SEGMENT_MAX_BYTES), not on close: a
COMPLETE record is signalled by a terminal `substrate.RunFinalised` frame, and
recovery always runs on the single `.open` segment. (Reconciliation: design spec
§3.2 shows a finalised single-segment record whose hot segment is still `.open`;
technical §2 prose says "seal on finalise". We follow the design-spec invariant —
seal-on-roll only — because it keeps "completeness == terminal RunFinalised" and
"recovery operates on the .open segment" both true. Logged in BLACKBOARD.)
"""
```

New:

```python
"""Writes a run record: its segments, blobs and manifest, flushed to disk as its policy says."""
```

`src/substrate/record/record_writer.py`, lines 34–40, old:

```python
from .._support.errors import FsyncError
from ..event import BlobRef
from . import framing
from .blobstore import BlobStore, fsync_dir
from .record_reader import hot_segment, sealed_segments, segment_index

SEGMENT_MAX_BYTES = 64 * 1024 * 1024
```

New:

```python
from ..event import BlobRef
from ..exceptions import FsyncError
from . import framing
from .blobstore import BlobStore
from .record_reader import hot_segment, sealed_segments, segment_index
from .utils import fsync_dir

try:
    import fcntl
except ImportError:  # pragma: no cover - Windows
    fcntl = None  # type: ignore[assignment]

SEGMENT_MAX_BYTES = 64 * 1024 * 1024
```

`src/substrate/record/record_writer.py`, lines 58–64, old:

```python
def _fullfsync_const() -> int | None:
    try:
        import fcntl
    except ImportError:  # pragma: no cover - Windows
        return None
    const = getattr(fcntl, "F_FULLFSYNC", None)
    return const if isinstance(const, int) else None
```

New:

```python
def _fullfsync_const() -> int | None:
    const = getattr(fcntl, "F_FULLFSYNC", None)
    return const if isinstance(const, int) else None
```

`src/substrate/record/record_writer.py`, lines 152–155, old:

```python
            if full is not None:
                import fcntl

                fcntl.fcntl(self._fd, full)
```

New:

```python
            if full is not None:
                fcntl.fcntl(self._fd, full)
```

### Content assertions

- `sh -c '! grep -q "_support" src/substrate/record/locking.py src/substrate/record/record_writer.py'` returns 0
- `sh -c 'test "$(cat src/substrate/record/locking.py src/substrate/record/record_writer.py | grep -c "import fcntl")" = 2'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/locking.py src/substrate/record/record_writer.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/locking.py src/substrate/record/record_writer.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/record/locking.py src/substrate/record/record_writer.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/locking.py src/substrate/record/record_writer.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "record/locking.py or record/record_writer.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_locking.py tests/kernel/test_append_at_rest.py tests/record/test_record_writer.py tests/record/test_read_range.py tests/record/test_damage_inside_a_record.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both modules meet the form, and the checks return 0.

## notes

The form lists these four imports ("Tooling, as installed"): they go to the module top inside `try`/`except ImportError`, as the standard library's `mailbox.py` does. A bare `import fcntl` there would stop `import substrate` on Windows. `getattr(None, "F_FULLFSYNC", None)` is `None`, so that function needs no branch of its own.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
