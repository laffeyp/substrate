# Sprint 008 — the canonical encoding moves to the top `encoding.py`

---
id: 008
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `src/substrate/_support/encoding.py` to `src/substrate/encoding.py`. The old path becomes a re-export. The checkable property: the encoding functions are defined once, in `encoding.py`.

## prerequisites

- 007

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/_support/encoding.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no function body changes, so every hash and every recorded byte is unchanged
- `encoding.py` imports `_support.limits` and `_support.kinds`, which at this commit import at most `utils`; no cycle

## artifact contract

### Files created

- `src/substrate/encoding.py`

### Files modified

- `src/substrate/_support/encoding.py`

### Edits

Run `git mv src/substrate/_support/encoding.py src/substrate/encoding.py`.

`src/substrate/encoding.py`, lines 3–20, old:

```python
"""Canonical encoding — the bytes everything hashes over (technical spec §4).

The product promises byte-identical replay, content-hash citations, and divergence
comparison by payload hash. All three require that the same logical value always
serializes to the same bytes, on every OS and Python 3.12+ minor version. Python's
json.dumps does not promise this; RFC 8785 (JCS) does.

Pipeline (technical §4.1): value -> msgspec.to_builtins -> whitelist check -> rfc8785.dumps.
The whitelist (§4.2) is enforced HERE, before rfc8785, rather than relying on the
encoder to reject — JCS numbers are IEEE-754 doubles (integer precision is a
correctness landmine) and have no NaN/Inf form.

Two canonical forms exist per event and must be kept distinct (§3.3): B_hash is the
envelope WITHOUT the `crc` field (what content hashes are computed over); B_disk is
WITH `crc` (the on-disk frame). The crc assembly lives in the record layer; this
module provides the primitive `canonical_bytes` (= B_hash for a crc-less object) and
the content-hash helper.
"""
```

New:

```python
"""Canonical encoding: the one byte form of a value, which every content hash is taken over."""
```

`src/substrate/encoding.py`, lines 31–33 of the file as card 007 leaves it, old:

```python
from ..exceptions import NonCanonicalValueError
from .limits import JSON_SAFE_INT_MAX, JSON_SAFE_INT_MIN
from .kinds import InvalidReason
```

New:

```python
from .exceptions import NonCanonicalValueError
from ._support.limits import JSON_SAFE_INT_MAX, JSON_SAFE_INT_MIN
from ._support.kinds import InvalidReason
```

Create `src/substrate/_support/encoding.py` anew:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports the canonical encoding from its home, `substrate.encoding`."""

from __future__ import annotations

from ..encoding import (
    SafeCanonical,
    canonical_bytes,
    content_hash,
    safe_raw,
    sha256_hex,
    to_canonical_builtins,
    try_canonical,
)
from ..exceptions import NonCanonicalValueError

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

### Content assertions

- `grep -q "^def canonical_bytes" src/substrate/encoding.py` returns 0
- `sh -c '! grep -qE "^(def|class) " src/substrate/_support/encoding.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/encoding.py src/substrate/_support/encoding.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/encoding.py src/substrate/_support/encoding.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/encoding.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/encoding.py src/substrate/_support/encoding.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "[encoding.py]"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_encoding.py tests/record/test_framing.py tests/kernel/test_robustness_ingestion.py tests/agents/tool_loop/test_tool_output_caps.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The canonical encoding lives in `encoding.py`, the old path gives the same objects, and the checks return 0.

## notes

Cards 009 and 010 bring `InvalidReason` and the JSON-safe range into `encoding.py` and end its imports of `_support`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
