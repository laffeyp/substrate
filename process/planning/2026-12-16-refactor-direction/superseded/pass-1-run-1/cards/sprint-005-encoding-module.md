# Sprint 005 — `encoding.py` at the package root

```yaml
---
id: 005
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `2f3fb7fc` as sprints 002 and 003 leave it.

## scope

Move `src/substrate/_support/encoding.py` to `src/substrate/encoding.py`, point its one import of the kind vocabulary at `substrate.event`, and leave `src/substrate/_support/encoding.py` as a module that re-exports its 8 public names. The property to check: every name `substrate._support.encoding` exports is the same object as the name in `substrate.encoding`.

## prerequisites

- 002 (`InvalidReason` is in `substrate.event`)
- 003 (`substrate.limits` exists)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/_support/encoding.py` (160 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/_support/encoding.py`

### Invariants

- `process/signals/current.json` is not modified.
- No function body changes; the bytes `canonical_bytes` returns for a value are the same.
- The three `# noqa: BLE001 — ...` and `# pragma: no cover - ...` comments stay on their lines.
- No file other than the two named below changes.

## artifact contract

### Files created

- `src/substrate/encoding.py`

### Files modified

- `src/substrate/_support/encoding.py`

### Steps

1. `git mv src/substrate/_support/encoding.py src/substrate/encoding.py`.
2. In `src/substrate/encoding.py`, replace lines 3–20 (the docstring that begins `"""Canonical encoding — the bytes everything hashes over (technical spec §4).` and ends with a line holding only `"""`) with this one line:

```python
"""Canonical encoding: the one byte form of a value, which every content hash is taken over."""
```

3. In the same file, change the import of `InvalidReason`.

   Old:

```python
from .kinds import InvalidReason
```

   New:

```python
from .event import InvalidReason
```

   The line above it, `from .limits import JSON_SAFE_INT_MAX, JSON_SAFE_INT_MIN`, stays as written; from the package root it names `substrate.limits`. The file is then 143 lines.
4. Create `src/substrate/_support/encoding.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `substrate.encoding` at its old path until the last importer has moved."""

from ..encoding import (
    NonCanonicalValueError,
    SafeCanonical,
    canonical_bytes,
    content_hash,
    safe_raw,
    sha256_hex,
    to_canonical_builtins,
    try_canonical,
)

__all__ = [
    "NonCanonicalValueError",
    "SafeCanonical",
    "canonical_bytes",
    "content_hash",
    "safe_raw",
    "sha256_hex",
    "to_canonical_builtins",
    "try_canonical",
]
```

5. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/encoding.py src/substrate/_support/encoding.py`.

### Content assertions

- `grep -c '^from .event import InvalidReason$' src/substrate/encoding.py` prints `1`.
- `grep -c '^from .limits import JSON_SAFE_INT_MAX, JSON_SAFE_INT_MIN$' src/substrate/encoding.py` prints `1`.
- `sh -c "! grep -q '§' src/substrate/encoding.py"` returns 0.
- `sh -c "! grep -qE '^(class|def) ' src/substrate/_support/encoding.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.encoding as n, substrate._support.encoding as o; assert len(o.__all__) == 8 and all(getattr(o, k) is getattr(n, k) for k in o.__all__)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/encoding.py src/substrate/_support/encoding.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/encoding.py src/substrate/_support/encoding.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/encoding.py src/substrate/_support/encoding.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_encoding.py tests/record/test_framing.py tests/kernel/test_lifecycle_structs.py tests/kernel/test_robustness_ingestion.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`substrate.encoding` holds the canonical encoding under a one-line description, `substrate._support.encoding` re-exports the same 8 objects, and every command above returns 0.

## notes

- Inventory instances N6 and D4. `_check` and `_stringify_non_canonical` are private and no file imports them, so the re-export leaves them out (inventory search S10).
- `NonCanonicalValueError` moves to `exceptions.py` in sprint 006.
- The Trigger (`PerKey`), the Bus and the record all encode through this module, so it sits at the package root (deck, Settled 3).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
