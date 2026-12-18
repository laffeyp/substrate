# Sprint 364 — one-sentence descriptions for `blobstore.py` and `framing.py`

```yaml
---
id: 364
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (docstring). Written against substrate `fbddbee4` as cards 339–363 leave it.

## scope

Replace the module docstrings of `src/substrate/record/blobstore.py` and `src/substrate/record/framing.py`, which cite spec sections, with one plain sentence each saying what the module does. The property to check: each docstring is exactly the sentence below and names no `§`.

## prerequisites

- 341

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/record/blobstore.py` (90 lines)
- `src/substrate/record/framing.py` (147 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files below

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change; lines 1–2 (the licence header) and all code stay.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/blobstore.py`
- `src/substrate/record/framing.py`

### Steps

1. In `src/substrate/record/blobstore.py`, replace lines 3–11.

   Old:

```python
"""Content-addressed blob store for oversized payloads (technical spec §3.7).

Payloads whose canonical encoding exceeds BLOB_THRESHOLD_BYTES are stored here and
referenced from the envelope as {"$blob": "sha256:<hex>", "bytes": n}. Rules:
write-ahead (the blob is fsynced BEFORE the referencing frame is appended); immutable
(a second write to an existing hash is skipped after a size check — dedup); the path
is derived from the hash ONLY (no user-controlled string ever becomes a path
component, §17); a two-level fan-out keeps directories small.
"""
```

   New:

```python
"""The run record's content-addressed store for payloads too large to sit in a frame."""
```

2. In `src/substrate/record/framing.py`, replace lines 3–21.

   Old:

```python
"""The frame format and torn-tail recovery (technical spec §3.3).

One event = one frame = one line. Two canonical forms exist per event and MUST be
kept distinct (§3.3):

  B_hash  — canonical bytes of the envelope WITHOUT `crc`. What content hashes and
            the crc are computed over.
  B_disk  — canonical bytes of the envelope WITH `crc` added. What lands on disk,
            what readers see, what `tail` displays. Under JCS key ordering `crc`
            lands at a deterministic position.

CRC32 (zlib polynomial, 8 lowercase hex digits) is a torn-write integrity check,
NOT authenticity; content hashes (sha256) do identity work. Recovery proves each
line independently. The first line that is unterminated, unparseable, or crc-mismatched
is the cut point, and everything before it is intact by construction, when no complete
line after it passes its checksum: a crash cut the last write short and nothing follows.
A bad line with a good line after it is damage, not a torn tail; recovery raises
SegmentDamagedError and cuts nothing.
"""
```

   New:

```python
"""One frame per line of the run record: its CRC, its check, and torn-tail recovery."""
```

### Content assertions

- `grep -qxF '"""The run record'"'"'s content-addressed store for payloads too large to sit in a frame."""' src/substrate/record/blobstore.py` returns 0.
- `grep -qxF '"""One frame per line of the run record: its CRC, its check, and torn-tail recovery."""' src/substrate/record/framing.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import ast, sys; [sys.exit(1) for p in ('src/substrate/record/blobstore.py', 'src/substrate/record/framing.py') if '\n' in ast.get_docstring(ast.parse(open(p).read())) or '§' in ast.get_docstring(ast.parse(open(p).read()))]"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/blobstore.py src/substrate/record/framing.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/blobstore.py src/substrate/record/framing.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/blobstore.py src/substrate/record/framing.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_framing.py tests/record/test_blob_path_traversal.py tests/record/test_blob_claim_check.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

Both modules open with one plain sentence, and every command above returns 0.

## notes

- Inventory instances D4 (`blobstore.py`: technical spec §3.7, §17) and D5 (`framing.py`: technical spec §3.3). Deck chunk 1, Settled 9: the sentence says what the file does; the old paragraphs go.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
