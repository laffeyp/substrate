# Sprint 077 — `tests/kernel/test_attach.py` and `tests/kernel/test_budget.py` import `Producer` from its package

```yaml
---
id: 077
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the one import in `tests/kernel/test_attach.py` and the one in `tests/kernel/test_budget.py` that name `substrate.producer.definition`, so they name `substrate.producer`. The property to check: neither file contains `producer.definition`, and both still collect and pass the same tests.

## prerequisites

- 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_attach.py` (142 lines)
- `tests/kernel/test_budget.py` (185 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- One line changes in each file.
- No test is removed, skipped or renamed: `test_attach.py` keeps its six test functions and `test_budget.py` its twelve.
- In `test_budget.py`, the three imports from `substrate.topology.registration` (line 27 `Budget, Cap`; line 30 `ProducerKindReg`; line 140, inside `test_budget_and_cap_importable_from_kernel_topology`, `Budget, Cap`) stay: those names are defined in that module, which this pass does not move.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_attach.py`
- `tests/kernel/test_budget.py`

### Steps

1. In `tests/kernel/test_attach.py`, change line 19.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

2. In `tests/kernel/test_budget.py`, change line 29. The old and the new line are the same as in step 1.

### Content assertions

- `sh -c "! grep -q 'producer\.definition' tests/kernel/test_attach.py tests/kernel/test_budget.py"` returns 0.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_attach.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/test_budget.py` prints `1`.
- `grep -c 'from substrate.topology.registration import' tests/kernel/test_budget.py` prints `3`.
- `grep -cE '^(async )?def test_' tests/kernel/test_attach.py` prints `6`.
- `grep -cE '^(async )?def test_' tests/kernel/test_budget.py` prints `12`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_attach.py tests/kernel/test_budget.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_attach.py tests/kernel/test_budget.py -q` reports `18 passed`.
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

Neither test file names `producer.definition`, the two files pass their eighteen tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- `test_attach.py` patches `substrate.record.record_writer.SEGMENT_MAX_BYTES` and `substrate.record.live.os.open` by name (lines 82 and 136). Sprint 057 changes where `record_writer.py` imports `SEGMENT_MAX_BYTES` from, not the name it binds, so the patch still lands on the module attribute the writer reads.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
