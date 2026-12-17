# Sprint 023 — `runtime/payload_resolution.py` and `runtime/producer_input.py` leave `_support`

```yaml
---
id: 023
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `2f3fb7fc` as sprints 001, 002, 003 and 005 leave it.

## scope

Change the three imports in `src/substrate/runtime/payload_resolution.py` and the three in `src/substrate/runtime/producer_input.py` that name `substrate._support`, so they name `substrate.limits`, `substrate.encoding`, `substrate.event` and `substrate.exceptions`. The property to check: neither file contains `_support`.

## prerequisites

- 001, 002, 003, 005

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/runtime/payload_resolution.py` (121 lines)
- `src/substrate/runtime/producer_input.py` (40 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/payload_resolution.py`
- `src/substrate/runtime/producer_input.py`

### Steps

1. In `src/substrate/runtime/payload_resolution.py`, change lines 19–21 (the four names and the `)` of the third import stay).

   Old:

```python
from .._support.limits import BLOB_THRESHOLD_BYTES
from .._support.encoding import SafeCanonical, safe_raw, try_canonical
from .._support.kinds import (
```

   New:

```python
from ..limits import BLOB_THRESHOLD_BYTES
from ..encoding import SafeCanonical, safe_raw, try_canonical
from ..event import (
```

2. In `src/substrate/runtime/producer_input.py`, change lines 12–14.

   Old:

```python
from .._support.limits import BLOB_THRESHOLD_BYTES
from .._support.encoding import content_hash, try_canonical
from .._support.errors import InputTypeError
```

   New:

```python
from ..limits import BLOB_THRESHOLD_BYTES
from ..encoding import content_hash, try_canonical
from ..exceptions import InputTypeError
```

### Content assertions

- `sh -c "! grep -q '_support' src/substrate/runtime/payload_resolution.py src/substrate/runtime/producer_input.py"` returns 0.
- `grep -c '^from ..encoding import SafeCanonical, safe_raw, try_canonical$' src/substrate/runtime/payload_resolution.py` prints `1`.
- `grep -c '^from ..exceptions import InputTypeError$' src/substrate/runtime/producer_input.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/payload_resolution.py src/substrate/runtime/producer_input.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/payload_resolution.py src/substrate/runtime/producer_input.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/payload_resolution.py src/substrate/runtime/producer_input.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_robustness_ingestion.py tests/kernel/test_input_check.py tests/kernel/test_input_isolation.py tests/record/test_blob_claim_check.py -q`

## observation contract

- No record changes by design; every `input_sha256` and every offloaded payload is computed by the same functions. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names `_support`, and every command above returns 0.

## notes

- `substrate.runtime` is in the bottom layer of the import contract with the four modules these files now import.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
