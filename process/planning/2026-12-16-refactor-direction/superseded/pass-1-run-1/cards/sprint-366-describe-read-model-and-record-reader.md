# Sprint 366 — one-sentence descriptions for `read_model.py` and `record_reader.py`

```yaml
---
id: 366
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (docstring). Written against substrate `fbddbee4` as cards 339–365 leave it.

## scope

Replace the module docstrings of `src/substrate/record/read_model.py` (which cites stage 10, design r4 and the missing paths `lifecycle.py` and `types.Event`) and `src/substrate/record/record_reader.py` (which cites technical spec §3, §5, §3.5) with one plain sentence each. The property to check: each docstring is exactly the sentence below.

## prerequisites

- 343

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/record/read_model.py` (223 lines)
- `src/substrate/record/record_reader.py` (330 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files below

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/read_model.py`
- `src/substrate/record/record_reader.py`

### Steps

1. In `src/substrate/record/read_model.py`, replace lines 3–23.

   Old:

```python
"""`Record`, the read model over a run's log (stage 10, design r4 "Reading the record").

The log is the write model. `Record.open(path)` reads and CRC-checks the frames ONCE and keeps
them, so several questions about one record cost one read (today every `projections/` function
calls `load_envelopes` first, so a provenance question and a graph question read the file twice).
It owns four things: the cached frames, the index of firings, the run's `TopologyManifest`, and
the blob resolver.

Two views of the same cached frames:

- `events()` yields one `types.Event` per frame, in seq order. A lifecycle frame's payload is the
  typed Struct from `lifecycle.py` (`TriggerFired`, `ProducerStarted`, ...); an application frame's
  payload stays the decoded JSON value. A blob-stub payload is redeemed by default, lazily, as the
  iterator reaches the frame.
- `events_raw()` yields the frame dicts exactly as written (blob stubs left in place), for the
  integrity readers (torn-tail, blob-integrity, byte comparison). The dicts are the cache itself,
  so a caller must not mutate them.

`read_record` and `load_envelopes` are unchanged and keep their `resolve_blobs` flag for external
callers; `Record` is the read surface the projections move onto, one at a time.
"""
```

   New:

```python
"""`Record`, which reads a run record once and gives its frames as dicts or typed Events."""
```

2. In `src/substrate/record/record_reader.py`, replace lines 3–8.

   Old:

```python
"""The run record's reader: reading, recovery, and the hot segment's truncation
(technical spec §3, §5).

The manifest is ADVISORY; segments are AUTHORITATIVE. Every reader operates with the
manifest missing or stale (§3.5): the segment list is recoverable by globbing.
"""
```

   New:

```python
"""Reads a run record's segments in seq order and recovers its hot segment's torn tail."""
```

### Content assertions

- ``uv run --locked --extra dev --python 3.12 python -c "import ast; assert ast.get_docstring(ast.parse(open('src/substrate/record/read_model.py').read())) == '\`Record\`, which reads a run record once and gives its frames as dicts or typed Events.'"`` returns 0. (In a POSIX shell the backslashes before the two backticks keep them literal inside the double quotes.)
- `grep -qxF '"""Reads a run record'"'"'s segments in seq order and recovers its hot segment'"'"'s torn tail."""' src/substrate/record/record_reader.py` returns 0.
- `sh -c "! grep -qE 'stage 10|design r4|technical spec' src/substrate/record/read_model.py src/substrate/record/record_reader.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/read_model.py src/substrate/record/record_reader.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/read_model.py src/substrate/record/record_reader.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/read_model.py src/substrate/record/record_reader.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_record_read_model.py tests/record/test_read_range.py tests/record/test_read_first_envelope.py tests/record/test_read_last_envelope.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

Both modules open with one plain sentence, and every command above returns 0.

## notes

- Inventory instances D8 (`read_model.py`) and D9 (`record_reader.py`). Deck chunk 1, Settled 9.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
