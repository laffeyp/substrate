# Sprint 360 — the input-check test imports `check_input` from its home

```yaml
---
id: 360
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4` as card 359 leaves it.

## scope

In `tests/kernel/test_input_check.py`, import `check_input` from `substrate.runtime.producer_input`. The property to check: no tracked file imports `substrate.record.inputs`, and the test passes.

## prerequisites

- 359

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_input_check.py` (58 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file below

### Invariants

- `process/signals/current.json` is not modified.
- No test is removed or skipped.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_input_check.py`

### Steps

1. Change line 11.

   Old:

```python
from substrate.record.inputs import check_input
```

   New:

```python
from substrate.runtime.producer_input import check_input
```

### Content assertions

- `grep -qxF 'from substrate.runtime.producer_input import check_input' tests/kernel/test_input_check.py` returns 0.
- `sh -c "! git grep -nE 'record\.inputs|record import inputs' -- '*.py' ':(exclude)src/substrate/record/inputs.py'"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_input_check.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_input_check.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_input_check.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

The test imports `check_input` from `runtime/producer_input.py` and passes.

## notes

- Inventory instance P2. substrate-ui imports no `substrate.record.inputs` (deck "Inventory").

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
