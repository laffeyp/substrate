# Sprint 345 — `projections/provenance.py` imports the record's exceptions

```yaml
---
id: 345
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4` as cards 339–344 leave it.

## scope

Change the exceptions import of `src/substrate/record/projections/provenance.py` from the root module `...exceptions` to the record's `..exceptions`. The property to check: the file no longer imports from `substrate.exceptions`.

## prerequisites

- 339

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/record/projections/provenance.py` (70 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file below

### Invariants

- `process/signals/current.json` is not modified.
- Only line 14 changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/projections/provenance.py`

### Steps

1. Change line 14.

   Old:

```python
from ...exceptions import ProducerNotFound, SequenceOutOfRange
```

   New:

```python
from ..exceptions import ProducerNotFound, SequenceOutOfRange
```

### Content assertions

- `grep -qxF 'from ..exceptions import ProducerNotFound, SequenceOutOfRange' src/substrate/record/projections/provenance.py` returns 0.
- `sh -c "! grep -qF 'from ...exceptions' src/substrate/record/projections/provenance.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/projections/provenance.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/projections/provenance.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/projections/provenance.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_inspect.py tests/record/test_record_read_model.py tests/record/test_narrate.py tests/record/test_blob_claim_check.py tests/record/test_record_sources_agree.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

`provenance.py` imports its two exceptions from `record/exceptions.py`, and every command above returns 0.

## notes

- Inventory instance I9. One file only: the other record modules are paired in 341–344.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
