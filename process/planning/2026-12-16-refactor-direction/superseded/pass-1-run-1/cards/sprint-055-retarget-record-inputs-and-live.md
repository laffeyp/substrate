# Sprint 055 — `record/inputs.py` and `record/live.py` leave `_support`

```yaml
---
id: 055
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the one import in `src/substrate/record/inputs.py` and the three in `src/substrate/record/live.py` that name `substrate._support`, so they name `substrate.exceptions`, `substrate.limits` and `substrate.event`. The property to check: neither file contains `_support`.

## prerequisites

- 001 (`substrate.exceptions`), 002 (`RUN_FINALISED` in `substrate.event`), 003 (`substrate.limits`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/record/inputs.py` (57 lines)
- `src/substrate/record/live.py` (137 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: one line in `inputs.py`, three in `live.py`.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/inputs.py`
- `src/substrate/record/live.py`

### Steps

1. In `src/substrate/record/inputs.py`, change line 25. Line 26, `from ..event import BlobRef`, stays.

   Old:

```python
from .._support.errors import InputTypeError
```

   New:

```python
from ..exceptions import InputTypeError
```

2. In `src/substrate/record/live.py`, change lines 35–37.

   Old:

```python
from .._support.limits import POLL_INTERVAL_MS
from .._support.errors import SegmentDamagedError
from .._support.kinds import RUN_FINALISED
```

   New:

```python
from ..limits import POLL_INTERVAL_MS
from ..exceptions import SegmentDamagedError
from ..event import RUN_FINALISED
```

### Content assertions

- `sh -c "! grep -q '_support' src/substrate/record/inputs.py src/substrate/record/live.py"` returns 0.
- `grep -c '^from ..exceptions import InputTypeError$' src/substrate/record/inputs.py` prints `1`.
- `grep -c '^from ..limits import POLL_INTERVAL_MS$' src/substrate/record/live.py` prints `1`.
- `grep -c '^from ..exceptions import SegmentDamagedError$' src/substrate/record/live.py` prints `1`.
- `grep -c '^from ..event import RUN_FINALISED$' src/substrate/record/live.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.exceptions as x, substrate.event as e, substrate.record.inputs as i, substrate.record.live as l; assert i.InputTypeError is x.InputTypeError and l.SegmentDamagedError is x.SegmentDamagedError and l.RUN_FINALISED == e.RUN_FINALISED == 'substrate.RunFinalised'"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/inputs.py src/substrate/record/live.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/inputs.py src/substrate/record/live.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/inputs.py src/substrate/record/live.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_input_check.py tests/kernel/test_input_isolation.py tests/kernel/test_attach.py tests/record/test_damage_inside_a_record.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names `_support`, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- `substrate.record.inputs` and `substrate.record.live` are in the bottom layer of the import contract with `substrate.exceptions`, `substrate.limits` and `substrate.event`.
- `substrate.embedded` (sprint 049) imports `substrate.record.live`; `live.py` imports nothing that reaches it, before or after this card.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
