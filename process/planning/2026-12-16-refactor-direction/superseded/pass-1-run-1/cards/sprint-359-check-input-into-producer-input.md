# Sprint 359 — `check_input` into the Producer-input module

```yaml
---
id: 359
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold. Written against substrate `fbddbee4`.

## scope

Move `check_input`, the Producer input check, from `src/substrate/record/inputs.py` into `src/substrate/runtime/producer_input.py`, its only caller in the library; `record/inputs.py` is reduced to a re-export of the moved function. The property to check: `substrate.record.inputs.check_input is substrate.runtime.producer_input.check_input`, defined in `producer_input.py`, and `producer_input.py` no longer imports `substrate.record.inputs`.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/record/inputs.py` (57 lines)
- `src/substrate/runtime/producer_input.py` (40 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files below

### Invariants

- `process/signals/current.json` is not modified.
- The body of `check_input` and every message it raises are unchanged, character for character.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/producer_input.py`
- `src/substrate/record/inputs.py`

### Steps

1. Replace the whole of `src/substrate/runtime/producer_input.py` so that it reads exactly:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Producer-input resolution: a checked input becomes its recorded fields, hash and copy."""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any

import msgspec
from msgspec import Struct

from ..limits import BLOB_THRESHOLD_BYTES
from ..encoding import content_hash, try_canonical
from ..event import BlobRef
from ..exceptions import InputTypeError

if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter


def check_input(obj: Any, path: str = "$") -> None:
    if obj is None or isinstance(obj, (str, bool, int, float, BlobRef)):
        return
    if isinstance(obj, Struct):
        if not getattr(type(obj), "__struct_config__").frozen:
            raise InputTypeError(f"non-frozen Struct {type(obj).__name__} at {path} (§8.3)")
        return
    if isinstance(obj, (list, tuple)):
        for i, item in enumerate(obj):
            check_input(item, f"{path}[{i}]")
        return
    if isinstance(obj, (set, frozenset)):
        for item in obj:
            check_input(item, f"{path}{{}}")
        return
    if isinstance(obj, Mapping):
        for key, value in obj.items():
            if not isinstance(key, str):
                raise InputTypeError(f"non-str mapping key {key!r} at {path} (§8.3)")
            check_input(value, f"{path}.{key}")
        return
    if isinstance(obj, (bytes, bytearray)):
        raise InputTypeError(
            f"raw bytes at {path}: use a content-hash BlobRef or a fixed-size hex field (§4.2/§8.3)"
        )
    raise InputTypeError(
        f"value of type {type(obj).__name__} at {path} is not an accepted Producer input (§8.3); "
        "put execution resources in topology config"
    )


def producer_input(record: RecordWriter, resolved: Any) -> tuple[dict[str, Any], str, Any]:
    if resolved is None:
        return {"resolved_input": None}, content_hash(None), None
    check_input(resolved)
    safe_canonical = try_canonical(resolved)
    if not safe_canonical.ok:
        raise InputTypeError(
            f"producer input has no canonical form: {safe_canonical.reason} at "
            f"{safe_canonical.at_path}"
        )
    if safe_canonical.nbytes <= BLOB_THRESHOLD_BYTES:
        fields: dict[str, Any] = {"resolved_input": safe_canonical.builtins}
    else:
        blob_reference = record.put_blob(safe_canonical.raw_bytes)
        fields = {"input_blob": {"$blob": blob_reference.sha256, "bytes": blob_reference.bytes}}
    if isinstance(resolved, Struct):
        copy = msgspec.json.decode(safe_canonical.raw_bytes, type=type(resolved))
    else:
        copy = msgspec.json.decode(safe_canonical.raw_bytes)
    return fields, safe_canonical.hash, copy
```

   Against the old file: line 3 (the docstring) gains "a checked input"; `from collections.abc import Mapping` and `from ..event import BlobRef` are added; line 15, `from ..record.inputs import check_input`, is deleted; `check_input` is inserted before `producer_input`, its body copied verbatim from `record/inputs.py` lines 29–57. `producer_input` is unchanged.
2. Replace the whole of `src/substrate/record/inputs.py` so that it reads exactly:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports `check_input` from `substrate.runtime.producer_input`."""

from ..runtime.producer_input import check_input as check_input
```

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/runtime/producer_input.py src/substrate/record/inputs.py`.

### Content assertions

- `grep -qxF 'def check_input(obj: Any, path: str = "$") -> None:' src/substrate/runtime/producer_input.py` returns 0.
- `sh -c "! grep -qF 'record.inputs' src/substrate/runtime/producer_input.py"` returns 0.
- `grep -qxF 'from ..runtime.producer_input import check_input as check_input' src/substrate/record/inputs.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.record.inputs as old, substrate.runtime.producer_input as new; assert old.check_input is new.check_input and new.check_input.__module__ == 'substrate.runtime.producer_input'"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/producer_input.py src/substrate/record/inputs.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/producer_input.py src/substrate/record/inputs.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/producer_input.py src/substrate/record/inputs.py`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_input_check.py tests/kernel/test_input_isolation.py tests/kernel/test_runtime.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

`check_input` lives beside `producer_input`, `record/inputs.py` only re-exports it, and every command above returns 0.

## notes

- Inventory instances P1 (`record/inputs.py`, part code outside its part's home) and D3 (its docstring, which cites §8.3, F-PROD-3, K267, K261, sprints 049/052/053 and the path `kernel/producer_input.py`; the docstring goes with the module, deck Settled R2).
- The `§` marks inside the raised messages are runtime strings, not docstrings, and stay: changing them would change behavior.
- Why `runtime/producer_input.py`: deck Settled R2.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
