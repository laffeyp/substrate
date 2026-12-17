# Sprint 003 — `limits.py` at the package root

```yaml
---
id: 003
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `2f3fb7fc`.

## scope

Move `src/substrate/_support/limits.py` to `src/substrate/limits.py` and leave `src/substrate/_support/limits.py` as a module that re-exports its 13 constants. The property to check: every name `substrate._support.limits` exports is the same object as the name in `substrate.limits`.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/_support/limits.py` (25 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/_support/limits.py`

### Invariants

- `process/signals/current.json` is not modified.
- No constant changes value.
- No file other than the two named below changes.

## artifact contract

### Files created

- `src/substrate/limits.py`

### Files modified

- `src/substrate/_support/limits.py`

### Steps

1. `git mv src/substrate/_support/limits.py src/substrate/limits.py`.
2. In `src/substrate/limits.py`, replace lines 3–7 (the docstring that begins `"""Named constants.` and ends with a line holding only `"""`) with this one line:

```python
"""The named limits, the JSON-safe integer range, and the id of the initial trigger."""
```

   Every other line stays. The file is then 21 lines.
3. Create `src/substrate/_support/limits.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `substrate.limits` at its old path until the last importer has moved."""

from ..limits import (
    ADMISSION_BOUND,
    BLOB_THRESHOLD_BYTES,
    BUDGET_US,
    FRAME_MAX_BYTES,
    FSYNC_INTERVAL_MS,
    HYSTERESIS_K,
    INITIAL_TRIGGER_ID,
    JSON_SAFE_INT_MAX,
    JSON_SAFE_INT_MIN,
    POLL_INTERVAL_MS,
    SEGMENT_MAX_BYTES,
    SIDECAR_FLUSH_MS,
    WRITER_STATS_INTERVAL_MS,
)

__all__ = [
    "ADMISSION_BOUND",
    "BLOB_THRESHOLD_BYTES",
    "BUDGET_US",
    "FRAME_MAX_BYTES",
    "FSYNC_INTERVAL_MS",
    "HYSTERESIS_K",
    "INITIAL_TRIGGER_ID",
    "JSON_SAFE_INT_MAX",
    "JSON_SAFE_INT_MIN",
    "POLL_INTERVAL_MS",
    "SEGMENT_MAX_BYTES",
    "SIDECAR_FLUSH_MS",
    "WRITER_STATS_INTERVAL_MS",
]
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/limits.py src/substrate/_support/limits.py`.

### Content assertions

- `grep -c '^BLOB_THRESHOLD_BYTES = 64 \* 1024$' src/substrate/limits.py` prints `1`.
- `sh -c "! grep -qE '^[A-Z_]+ = ' src/substrate/_support/limits.py"` returns 0.
- `sh -c "! grep -q '§' src/substrate/limits.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.limits as n, substrate._support.limits as o; assert len(o.__all__) == 13 and all(getattr(o, k) is getattr(n, k) for k in o.__all__)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_blob_claim_check.py tests/kernel/test_robustness_ingestion.py tests/record/test_encoding.py tests/test_public_api.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

`substrate.limits` holds the 13 constants, `substrate._support.limits` re-exports the same objects, and every command above returns 0.

## notes

- Inventory instances N4 and D7. The constants are read by the record, the Bus and the runtime alike, so the module sits at the package root (deck, Settled 3).
- `src/substrate/_support/encoding.py:31` reads `from .limits import ...`; it keeps resolving to the re-export until sprint 005 moves that file.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
