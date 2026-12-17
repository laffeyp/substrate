# Sprint 060 — `record/projections/provenance.py` and `record/projections/summary.py` leave `_support`

```yaml
---
id: 060
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the two imports in `src/substrate/record/projections/provenance.py` and the one in `src/substrate/record/projections/summary.py` that name `substrate._support`, so they name `substrate.exceptions`, `substrate.view` and `substrate.event`. The property to check: neither file contains `_support`, and `provenance.py` takes `ViewShape` from the `view` package.

## prerequisites

- 001 (`substrate.exceptions`), 002 (`RUN_STARTED` in `substrate.event`)
- 046 (`ViewShape` is defined in `src/substrate/view/__init__.py`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/record/projections/provenance.py` (70 lines)
- `src/substrate/record/projections/summary.py` (36 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: two lines in `provenance.py`, one in `summary.py`.
- The two `# noqa: BLE001 — ...` comments in `summary.py` (lines 18 and 30) stay on their lines.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/projections/provenance.py`
- `src/substrate/record/projections/summary.py`

### Steps

1. In `src/substrate/record/projections/provenance.py`, change lines 14 and 16. Line 13 (`from ...event import Event`) and line 15 (`from ..read_model import Explanation, Record`) stay.

   Old line 14, new line 14:

```python
from ..._support.errors import ProducerNotFound, SequenceOutOfRange
```
```python
from ...exceptions import ProducerNotFound, SequenceOutOfRange
```

   Old line 16, new line 16:

```python
from ..._support.contracts import ViewShape
```
```python
from ...view import ViewShape
```

2. In `src/substrate/record/projections/summary.py`, change line 11.

   Old:

```python
from ..._support.kinds import RUN_STARTED
```

   New:

```python
from ...event import RUN_STARTED
```

### Content assertions

- `sh -c "! grep -q '_support' src/substrate/record/projections/provenance.py src/substrate/record/projections/summary.py"` returns 0.
- `grep -c '^from ...exceptions import ProducerNotFound, SequenceOutOfRange$' src/substrate/record/projections/provenance.py` prints `1`.
- `grep -c '^from ...view import ViewShape$' src/substrate/record/projections/provenance.py` prints `1`.
- `grep -c '^from ...event import RUN_STARTED$' src/substrate/record/projections/summary.py` prints `1`.
- `grep -c 'noqa: BLE001' src/substrate/record/projections/summary.py` prints `2`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.exceptions as x, substrate.view as v, substrate.record.projections.provenance as p, substrate.record.projections.summary as s; assert p.ViewShape is v.ViewShape and p.SequenceOutOfRange is x.SequenceOutOfRange and p.view_at is substrate.view_at and s.run_name is substrate.run_name"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/projections/provenance.py src/substrate/record/projections/summary.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/projections/provenance.py src/substrate/record/projections/summary.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/projections/provenance.py src/substrate/record/projections/summary.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_inspect.py tests/record/test_record_sources_agree.py tests/record/test_record_read_model.py tests/agents/tools/test_inspect_record.py tests/test_public_api.py -q`

## observation contract

- No record changes by design; both files only read a record. The card does not change the import-linter contracts, so `lint-imports` runs at chunk close with the run records, the full suite and the other project-wide gates (checklist G, direction 25).

## done criteria

Neither file names `_support`, `provenance.py` takes `ViewShape` from `substrate.view`, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- `ViewShape` is defined in `substrate.view` and is not in that package's `__all__` (deck, "Chunk 1b corrections", what chunks 1c and 1d need); a name a module defines itself is importable, and `mypy --strict` accepts it, without being listed.
- `substrate.record.projections` is in the third layer of the import contract. `substrate.view` itself is named in no layer until sprint 117; it imports `substrate.names` and `substrate.event` only (sprint 047), so the import adds no chain to a higher layer.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
