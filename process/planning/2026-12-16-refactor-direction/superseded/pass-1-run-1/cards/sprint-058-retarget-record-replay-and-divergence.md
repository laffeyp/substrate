# Sprint 058 — `record/replay.py` and `record/projections/divergence.py` leave `_support`

```yaml
---
id: 058
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the three imports in `src/substrate/record/replay.py` and the one in `src/substrate/record/projections/divergence.py` that name `substrate._support`, so they name `substrate.event`, `substrate.encoding` and `substrate.exceptions`. The property to check: neither file contains `_support`.

## prerequisites

- 001 (`substrate.exceptions`), 002 (the kind vocabulary in `substrate.event`), 005 (`substrate.encoding`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/record/replay.py` (239 lines)
- `src/substrate/record/projections/divergence.py` (252 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: three lines in `replay.py`, one in `divergence.py`.
- `class ReplayError(SubstrateError)` stays in `replay.py`; chunk 2 decides where the record's exceptions sit (deck, Settled 4).
- In `replay.py`, line 42, `from ..event import BlobRef`, stays as its own statement.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/replay.py`
- `src/substrate/record/projections/divergence.py`

### Steps

1. In `src/substrate/record/replay.py`, change lines 37–39.

   Old:

```python
from .._support.kinds import RUN_FINALISED, RUN_STARTED, TRIGGER_FIRED
from .._support.encoding import content_hash, sha256_hex
from .._support.errors import CRCMismatchError, RecordIncompleteError, SubstrateError
```

   New:

```python
from ..event import RUN_FINALISED, RUN_STARTED, TRIGGER_FIRED
from ..encoding import content_hash, sha256_hex
from ..exceptions import CRCMismatchError, RecordIncompleteError, SubstrateError
```

2. In `src/substrate/record/projections/divergence.py`, change line 16. The file sits one folder deeper, so the import keeps three dots.

   Old:

```python
from ..._support.encoding import content_hash
```

   New:

```python
from ...encoding import content_hash
```

### Content assertions

- `sh -c "! grep -q '_support' src/substrate/record/replay.py src/substrate/record/projections/divergence.py"` returns 0.
- `grep -c '^from ..event import RUN_FINALISED, RUN_STARTED, TRIGGER_FIRED$' src/substrate/record/replay.py` prints `1`.
- `grep -c '^from ..encoding import content_hash, sha256_hex$' src/substrate/record/replay.py` prints `1`.
- `grep -c '^from ..exceptions import CRCMismatchError, RecordIncompleteError, SubstrateError$' src/substrate/record/replay.py` prints `1`.
- `grep -c '^from ...encoding import content_hash$' src/substrate/record/projections/divergence.py` prints `1`.
- `grep -c '^class ReplayError(SubstrateError):$' src/substrate/record/replay.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.exceptions as x, substrate.encoding as e, substrate.record.replay as r, substrate.record.projections.divergence as d; assert r.SubstrateError is x.SubstrateError and issubclass(r.ReplayError, x.SubstrateError) and r.ReplayError is substrate.ReplayError and r.content_hash is e.content_hash is d.content_hash"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/replay.py src/substrate/record/projections/divergence.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/replay.py src/substrate/record/projections/divergence.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/replay.py src/substrate/record/projections/divergence.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_replay.py tests/record/test_record_comparator.py tests/record/test_blob_claim_check.py tests/topology/test_builder_equivalence.py tests/kernel/test_error_hierarchy.py -q`

## observation contract

- No record changes by design; the comparison hashes payloads with the same `content_hash`. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names `_support`, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- `substrate.record.replay` and `substrate.record.projections` share the third layer of the import contract (`pyproject.toml`, `layers`); `substrate.event`, `substrate.encoding` and `substrate.exceptions` are in the bottom layer, so each import points down.
- `ReplayError` is one of the exception classes the plan lists outside an exceptions module (`record/replay.py`); it belongs to chunk 2, which reads `record/`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
