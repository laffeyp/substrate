# Sprint 150 — the joins test and the record tests' support take `ViewName` from `substrate.view`

```yaml
---
id: 150
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `76feb96b`, whose `tests/` is that of `2f3fb7fc`, as card 093 leaves `tests/library/test_joins.py` and card 075 leaves `tests/record/support.py`.

## scope

Change the one import of `ViewName` in `tests/library/test_joins.py` and in `tests/record/support.py` from `substrate.names` to `substrate.view`. The property to check: neither file imports `ViewName` from `names`, and the tests that use them still collect and pass.

## prerequisites

- 075 (`support.py` reads `from substrate.names import ViewName` at line 11)
- 093 (`test_joins.py` reads `from substrate.names import ViewName` at line 15)
- 142 (`substrate.view` exports `ViewName`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/library/test_joins.py` (103 lines)
- `tests/record/support.py` (247 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the two import lines below change; each file keeps its line count (103 and 247).
- No test is removed, skipped or renamed. The four committed records under `tests/fixtures/records/` do not change.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/library/test_joins.py`
- `tests/record/support.py`

### Steps

1. In `tests/library/test_joins.py`, change line 15. Line 14, `from substrate.topology.join import Join`, and line 16, `from substrate.trigger import Ctx`, stay.

   Old:

```python
from substrate.names import ViewName
```

   New:

```python
from substrate.view import ViewName
```

2. In `tests/record/support.py`, change line 11, the first `substrate` import, with the same old and new line. Line 12, `from substrate.producer import Producer`, stays.

3. `uv run --locked --extra dev --python 3.12 ruff format tests/library/test_joins.py tests/record/support.py`.

### Content assertions

- `grep -c '^from substrate.view import ViewName$' tests/library/test_joins.py` prints `1`.
- `grep -c '^from substrate.view import ViewName$' tests/record/support.py` prints `1`.
- `sh -c "! grep -q 'names import ViewName' tests/library/test_joins.py tests/record/support.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.view as v, tests.library.test_joins as j, tests.record.support as s; assert j.ViewName is v.ViewName and s.ViewName is v.ViewName and len(s.TOPOLOGIES) == 4"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/library/test_joins.py tests/record/support.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/library/test_joins.py tests/record/support.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/library/test_joins.py tests/record/test_record_sources_agree.py tests/record/test_record_read_model.py tests/record/test_topology_manifest.py tests/record/test_record_comparator.py tests/record/test_narrate.py tests/record/test_graph.py -q`

No `mypy` command: neither file is under `src/substrate` (deck, "Edited under direction 25").

## observation contract

- No record changes by design: the `transcript` View of `round_robin` is built by the same call, and the record tests compare against the committed records, which do not change. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files import `ViewName` from the View module, and every command above returns 0.

## notes

- Gap C of the review; the `ViewName` chain (142–152). `support.py` is a helper; the six record tests in the pytest line are the files that import it (`git grep -l tests.record.support -- tests`), as card 075 ran them.
- Cards 075 and 093 change import lines one for one, so the line numbers above are those at `2f3fb7fc`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
