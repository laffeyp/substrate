# Sprint 107 — `research/tests/assay/test_assay_realmodel.py` and `research/tests/assay/test_run_suite_with_salvage.py` import from the new places

```yaml
---
id: 107
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the one import in each of `research/tests/assay/test_assay_realmodel.py` and `research/tests/assay/test_run_suite_with_salvage.py` that names `substrate.producer.definition`, so each names `substrate.producer`. The property to check: neither file contains `producer.definition`, both still collect the same eleven tests, and the command that runs them exits 0.

## prerequisites

- 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/assay/test_assay_realmodel.py` (121 lines)
- `research/tests/assay/test_run_suite_with_salvage.py` (418 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the two import lines below change; each file keeps its line count (121 and 418).
- No test is removed, skipped or renamed: `test_assay_realmodel.py` keeps its two test functions and its module mark `pytestmark = pytest.mark.realmodel`, `test_run_suite_with_salvage.py` its nine.
- In `test_run_suite_with_salvage.py`, lines 29–40 stay; `Topology` (line 30) and `Initial` (line 40) are imported on separate lines from `substrate.topology.definition`, which does not move, and both lines stay as they are.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/test_assay_realmodel.py`
- `research/tests/assay/test_run_suite_with_salvage.py`

### Steps

1. In `research/tests/assay/test_assay_realmodel.py`, change line 34.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

2. In `research/tests/assay/test_run_suite_with_salvage.py`, change line 41.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

### Content assertions

- `sh -c "! grep -qE 'substrate\._support|producer\.definition' research/tests/assay/test_assay_realmodel.py research/tests/assay/test_run_suite_with_salvage.py"` returns 0.
- `grep -c '^from substrate.producer import Producer$' research/tests/assay/test_assay_realmodel.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' research/tests/assay/test_run_suite_with_salvage.py` prints `1`.
- `test "$(wc -l < research/tests/assay/test_assay_realmodel.py)" -eq 121 && test "$(wc -l < research/tests/assay/test_run_suite_with_salvage.py)" -eq 418` returns 0.
- `grep -cE '^(async )?def test_' research/tests/assay/test_assay_realmodel.py` prints `2`; the same for `research/tests/assay/test_run_suite_with_salvage.py` prints `9`.
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_realmodel.py research/tests/assay/test_run_suite_with_salvage.py --collect-only -q` exits 0 and lists eleven tests.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/test_assay_realmodel.py research/tests/assay/test_run_suite_with_salvage.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/test_assay_realmodel.py research/tests/assay/test_run_suite_with_salvage.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_realmodel.py research/tests/assay/test_run_suite_with_salvage.py -q`

No `mypy` command: both changed files are under `research/tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_realmodel.py research/tests/assay/test_run_suite_with_salvage.py -q` returns 0. The nine tests of `test_run_suite_with_salvage.py` pass. The two of `test_assay_realmodel.py` call a local Ollama model (`qwen2.5:7b-instruct`): where it is reachable they run and pass, as they did at `bac064fc` on the machine the card was written on (`11 passed`); where it is not, each skips itself by its own `_require` (`9 passed, 2 skipped`). Either result exits 0 and matches the result before the card on the same machine.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither test file names `producer.definition`, both collect their eleven tests, the pytest command exits 0, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- The content assertion that collects the eleven tests is what shows the changed import of `test_assay_realmodel.py` resolves even where Ollama is absent: collection imports the module before any test can skip.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
