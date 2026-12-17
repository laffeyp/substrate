# Sprint 004 — `names.py` at the package root

```yaml
---
id: 004
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `2f3fb7fc`.

## scope

Move `src/substrate/_support/names.py` to `src/substrate/names.py`, give it the one-line description it lacks, and leave `src/substrate/_support/names.py` as a module that re-exports its 10 names. The property to check: every name `substrate._support.names` exports is the same object as the name in `substrate.names`.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/_support/names.py` (25 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/_support/names.py`

### Invariants

- `process/signals/current.json` is not modified.
- `kebab`, `_wire_kind`, `always` and the seven `NewType`s are unchanged, including the `# type: ignore[no-untyped-def]` on `always`.
- No file other than the two named below changes.

## artifact contract

### Files created

- `src/substrate/names.py`

### Files modified

- `src/substrate/_support/names.py`

### Steps

1. `git mv src/substrate/_support/names.py src/substrate/names.py`.
2. In `src/substrate/names.py`, line 3 reads `import re as _re`. Put these two lines above it (the second is blank), so the docstring is line 3 and `import re as _re` is line 5:

```python
"""The identifier types the parts are named by, and the rule that derives a name."""

```

   Every other line stays. The file is then 27 lines.
3. Create `src/substrate/_support/names.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `substrate.names` at its old path until the last importer has moved."""

from ..names import (
    CanonicalValue,
    ContentHash,
    InstanceId,
    ProducerKind,
    RouteId,
    TriggerId,
    ViewName,
    _wire_kind,
    always,
    kebab,
)

__all__ = [
    "CanonicalValue",
    "ContentHash",
    "InstanceId",
    "ProducerKind",
    "RouteId",
    "TriggerId",
    "ViewName",
    "_wire_kind",
    "always",
    "kebab",
]
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/names.py src/substrate/_support/names.py`.

### Content assertions

- `sed -n 3p src/substrate/names.py` prints `"""The identifier types the parts are named by, and the rule that derives a name."""`.
- `grep -c '^def kebab(name: str) -> str:$' src/substrate/names.py` prints `1`.
- `sh -c "! grep -qE '^(class|def) |NewType' src/substrate/_support/names.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.names as n, substrate._support.names as o; assert len(o.__all__) == 10 and all(getattr(o, k) is getattr(n, k) for k in o.__all__)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py tests/kernel/test_routes.py tests/library/test_joins.py tests/test_public_api.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design; derived kinds, trigger ids, route ids and view names come from the same `kebab`.

## done criteria

`substrate.names` holds the 10 names under a one-line description, `substrate._support.names` re-exports the same objects, and every command above returns 0.

## notes

- Inventory instances N5 and D8. Producer, Trigger, Route and View each derive a name through `kebab`, so the module sits at the package root (deck, Settled 3).
- The re-export lists `_wire_kind` because `src/substrate/topology/definition.py:30` imports it; sprint 021 moves that import.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
