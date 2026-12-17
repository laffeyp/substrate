# Sprint 099 — `tests/record/test_graph.py` and `tests/record/test_inspect.py` import from the new places

```yaml
---
id: 099
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the import in `tests/record/test_graph.py` that names `substrate._support.errors`, and the three in `tests/record/test_inspect.py` that name `substrate.view.standard`, `substrate.producer.definition` or `substrate._support.errors`, so each names the module that holds the thing when pass 1 ends: `substrate.exceptions`, `substrate.view`, `substrate.producer`. The property to check: neither file contains `substrate._support`, `producer.definition` or `view.standard`, and both still collect and pass the same 33 tests.

## prerequisites

- 001 (`RecordIncompleteError`, `SubstrateError`, `ProducerNotFound`, `SequenceOutOfRange` in `substrate.exceptions`)
- 047 (`KindCount` in `substrate.view`), 051 (`Producer` in `substrate.producer`)
- 075 (`tests/record/support.py`, which `test_graph.py` imports, is already retargeted; this card needs nothing from it)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/test_graph.py` (253 lines)
- `tests/record/test_inspect.py` (320 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change; each file keeps its line count (253 and 320).
- No test is removed, skipped or renamed: `test_graph.py` keeps its seventeen test functions, `test_inspect.py` its sixteen.
- In `test_inspect.py`, the mid-file imports marked `# noqa: E402` (lines 241, 242 and 277, the last of them `from substrate.termination.policy import Decision, TerminationPolicy`) and the function-local import at line 315 stay as they are. Lines 12–18, 20, 22 and 24 stay.
- In `test_graph.py`, lines 12, 14 and 15 stay.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_graph.py`
- `tests/record/test_inspect.py`

### Steps

1. In `tests/record/test_graph.py`, change line 13.

   Old:

```python
from substrate._support.errors import RecordIncompleteError, SubstrateError
```

   New:

```python
from substrate.exceptions import RecordIncompleteError, SubstrateError
```

2. In `tests/record/test_inspect.py`, change line 19.

   Old:

```python
from substrate.view.standard import KindCount
```

   New:

```python
from substrate.view import KindCount
```

3. In the same file, change line 21.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

4. In the same file, change line 23.

   Old:

```python
from substrate._support.errors import ProducerNotFound, SequenceOutOfRange
```

   New:

```python
from substrate.exceptions import ProducerNotFound, SequenceOutOfRange
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.definition|view\.standard' tests/record/test_graph.py tests/record/test_inspect.py"` returns 0.
- `grep -c '^from substrate.exceptions import RecordIncompleteError, SubstrateError$' tests/record/test_graph.py` prints `1`.
- `grep -c '^from substrate.view import KindCount$' tests/record/test_inspect.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/record/test_inspect.py` prints `1`.
- `grep -c '^from substrate.exceptions import ProducerNotFound, SequenceOutOfRange$' tests/record/test_inspect.py` prints `1`.
- `grep -c '# noqa: E402$' tests/record/test_inspect.py` prints `3`.
- `test "$(wc -l < tests/record/test_graph.py)" -eq 253 && test "$(wc -l < tests/record/test_inspect.py)" -eq 320` returns 0.
- `grep -cE '^(async )?def test_' tests/record/test_graph.py` prints `17`; the same for `tests/record/test_inspect.py` prints `16`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_graph.py tests/record/test_inspect.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_graph.py tests/record/test_inspect.py -q` reports `33 passed`. `test_graph.py` reads the committed records `fan_out_and_cancel` and `round_robin` through `tests/record/support.py`; neither changes.
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

Neither test file names `substrate._support`, `producer.definition` or `view.standard`, both pass their 33 tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
