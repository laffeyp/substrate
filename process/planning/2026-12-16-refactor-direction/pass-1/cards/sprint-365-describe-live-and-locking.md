# Sprint 365 — one-sentence descriptions for `live.py` and `locking.py`

```yaml
---
id: 365
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (docstring). Written against substrate `fbddbee4` as cards 339–364 leave it.

## scope

Replace the module docstrings of `src/substrate/record/live.py` and `src/substrate/record/locking.py`, which cite spec sections and requirement ids, with one plain sentence each. The property to check: each docstring is exactly the sentence below.

## prerequisites

- 342

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/record/live.py` (137 lines)
- `src/substrate/record/locking.py` (70 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files below

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change. The message string at `locking.py:27`, which names N-PORT-1, is code and stays.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/live.py`
- `src/substrate/record/locking.py`

### Steps

1. In `src/substrate/record/live.py`, replace lines 3–25.

   Old:

```python
"""Live attach — the read-only follower (technical §13, F-PERS-4).

`attach(root)` opens a run record that may still be growing and lets a reader follow it
as the writer appends. The follower's contract is satisfied BY CONSTRUCTION (F-PERS-4):

  - it NEVER opens any file for writing (read-only file modes only),
  - it NEVER takes the persistent-bus lock,
  - it NEVER signals the writer.

Sealed segments are read in full (immutable forever). A line in one that is cut short or fails its
checksum is damage wherever it stands, the last line too. The hot (`.open`) segment is
tailed: read complete newline-terminated lines, CRC-verify each (the same §3.3 check as
recovery), and IGNORE the trailing partial line (a frame the writer has not finished).
A complete line that fails its checksum with a good line after it is damage, never a line
still being written: the follower gives the frames before it and sets `damage` to the
message; a bad last line with nothing after it waits, as a torn tail does. At damage the follower
stops: it gives no later frame or segment, and every later read names the same line.
Change detection is polling: the hot segment is append-only, so `stat().st_size` growth
is a complete signal that there is more to read (`POLL_INTERVAL_MS`, default 100).

This module is the read path under `substrate tail` (F-CLI-5) and the live inspection
surfaces; it emits nothing to the bus (F-OBS-6) and mutates nothing on disk.
"""
```

   New:

```python
"""A read-only follower that reads a run record while its writer is still appending."""
```

2. In `src/substrate/record/locking.py`, replace lines 3–11.

   Old:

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
"""The exclusive advisory lock a persistent run takes on its record's root."""
```

### Content assertions

- `grep -qxF '"""A read-only follower that reads a run record while its writer is still appending."""' src/substrate/record/live.py` returns 0.
- `grep -qxF '"""The exclusive advisory lock a persistent run takes on its record'"'"'s root."""' src/substrate/record/locking.py` returns 0.
- `sh -c "! grep -qE 'F-PERS-4|technical spec' src/substrate/record/live.py src/substrate/record/locking.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/live.py src/substrate/record/locking.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/live.py src/substrate/record/locking.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/live.py src/substrate/record/locking.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_attach.py tests/kernel/test_locking.py tests/record/test_damage_inside_a_record.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

Both modules open with one plain sentence, and every command above returns 0.

## notes

- Inventory instances D6 (`live.py`: technical §13, §3.3, F-PERS-4, F-CLI-5, F-OBS-6) and D7 (`locking.py`: technical spec §11, N-PORT-1). Deck chunk 1, Settled 9.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
