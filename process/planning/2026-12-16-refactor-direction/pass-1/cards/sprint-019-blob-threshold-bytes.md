# Sprint 019 — `runtime/payload_resolution.py` holds `BLOB_THRESHOLD_BYTES`

---
id: 019
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `BLOB_THRESHOLD_BYTES` from `src/substrate/_support/limits.py` to `src/substrate/runtime/payload_resolution.py`, whose `offload_payload` it configures. `_support/limits.py` re-exports it. The checkable property: the constant is defined once, in `runtime/payload_resolution.py`.

## prerequisites

- 018

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/runtime/payload_resolution.py`
- `src/substrate/_support/limits.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- the value is unchanged, so the same payloads go to the blob store
- `payload_resolution.py` imports `_support.encoding` and `_support.kinds` at run time, neither of which reaches `_support.limits`; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/payload_resolution.py`
- `src/substrate/_support/limits.py`

### Edits

`src/substrate/runtime/payload_resolution.py`, lines 19–20, old:

```python
from .._support.limits import BLOB_THRESHOLD_BYTES
from .._support.encoding import SafeCanonical, safe_raw, try_canonical
```

New:

```python
from .._support.encoding import SafeCanonical, safe_raw, try_canonical
```

`src/substrate/runtime/payload_resolution.py`, lines 28–34 of the file before this card, old:

```python
if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter
    from ..topology.registration import Registration


@dataclass(frozen=True)
class Emission:
```

New:

```python
if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter
    from ..topology.registration import Registration

BLOB_THRESHOLD_BYTES = 64 * 1024


@dataclass(frozen=True)
class Emission:
```

`src/substrate/_support/limits.py`, line 14 as card 018 leaves it, old:

```python
from ..record.record_writer import SEGMENT_MAX_BYTES
```

New:

```python
from ..record.record_writer import SEGMENT_MAX_BYTES
from ..runtime.payload_resolution import BLOB_THRESHOLD_BYTES
```

`src/substrate/_support/limits.py`, lines 28–29 as card 018 leaves them, old:

```python
BLOB_THRESHOLD_BYTES = 64 * 1024
BUDGET_US = 100
```

New:

```python
BUDGET_US = 100
```

### Content assertions

- `grep -q "^BLOB_THRESHOLD_BYTES = 64 \* 1024$" src/substrate/runtime/payload_resolution.py` returns 0
- `sh -c '! grep -q "^BLOB_THRESHOLD_BYTES" src/substrate/_support/limits.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/payload_resolution.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/payload_resolution.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/payload_resolution.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_blob_claim_check.py tests/record/test_replay.py tests/kernel/test_append_at_rest.py tests/kernel/test_robustness_ingestion.py tests/kernel/test_robustness_storage_and_cooldown.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`BLOB_THRESHOLD_BYTES` lives in `runtime/payload_resolution.py`, the old path gives the same value, and the checks return 0.

## notes

`record/blobstore.py`'s docstring names the constant without a path and stays true; its finish card replaces the docstring. The `record-runtime` group finishes `payload_resolution.py`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
