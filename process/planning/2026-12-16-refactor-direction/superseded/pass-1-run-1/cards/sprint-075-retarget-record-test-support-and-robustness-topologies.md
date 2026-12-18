# Sprint 075 — `tests/record/support.py` and `tests/kernel/robustness_topologies.py` import from the new places

```yaml
---
id: 075
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the five imports in `tests/record/support.py` and the four in `tests/kernel/robustness_topologies.py` that name `substrate._support` or an inner module of the `producer`, `view` and `predicate` packages, so each names `substrate.names`, `substrate.limits` or the package itself. The property to check: neither file contains `_support`, `producer.definition`, `predicate.definition`, `view.definition` or `view.standard`.

## prerequisites

- 003 (`substrate.limits`), 004 (`substrate.names`)
- 046 (`View` in `substrate.view`), 047 (`KindBuffer`, `kind_buffer` in `substrate.view`), 048 (`completed` in `substrate.predicate`), 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/support.py` (247 lines)
- `tests/kernel/robustness_topologies.py` (302 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: five in `support.py`, four in `robustness_topologies.py`. No import is merged with another and none moves.
- No test is removed, skipped or renamed; neither file holds a test function.
- The imports of `substrate.topology.definition`, `substrate.termination.policy` and `substrate.termination.recipes` stay in both files (deck, Settled 2).
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/support.py`
- `tests/kernel/robustness_topologies.py`

### Steps

1. In `tests/record/support.py`, change lines 11, 12, 17, 18 and 20. Lines 13–16 and 19 stay.

   Old lines 11–12, new lines 11–12:

```python
from substrate._support.names import ViewName
from substrate.producer.definition import Producer
```
```python
from substrate.names import ViewName
from substrate.producer import Producer
```

   Old lines 17–18, new lines 17–18:

```python
from substrate.view.definition import View
from substrate.predicate.definition import completed
```
```python
from substrate.view import View
from substrate.predicate import completed
```

   Old line 20, new line 20:

```python
from substrate.view.standard import KindBuffer, kind_buffer
```
```python
from substrate.view import KindBuffer, kind_buffer
```

2. In `tests/kernel/robustness_topologies.py`, change lines 7, 8, 10 and 14. Lines 9, 11–13, 15 and 16 stay.

   Old lines 7–8, new lines 7–8:

```python
from substrate._support.limits import BLOB_THRESHOLD_BYTES
from substrate._support.names import ViewName
```
```python
from substrate.limits import BLOB_THRESHOLD_BYTES
from substrate.names import ViewName
```

   Old line 10, new line 10:

```python
from substrate.producer.definition import Producer
```
```python
from substrate.producer import Producer
```

   Old line 14, new line 14:

```python
from substrate.view.definition import View
```
```python
from substrate.view import View
```

### Content assertions

- `sh -c "! grep -qE '_support|(producer|predicate|view)\.definition|view\.standard' tests/record/support.py tests/kernel/robustness_topologies.py"` returns 0.
- `grep -c '^from substrate.names import ViewName$' tests/record/support.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/record/support.py` prints `1`.
- `grep -c '^from substrate.view import' tests/record/support.py` prints `2`.
- `grep -c '^from substrate.predicate import completed$' tests/record/support.py` prints `1`.
- `grep -c '^from substrate.limits import BLOB_THRESHOLD_BYTES$' tests/kernel/robustness_topologies.py` prints `1`.
- `grep -c '^from substrate.names import ViewName$' tests/kernel/robustness_topologies.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' tests/kernel/robustness_topologies.py` prints `1`.
- `grep -c '^from substrate.view import View$' tests/kernel/robustness_topologies.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, tests.record.support as s, tests.kernel.robustness_topologies as r; assert s.Producer is substrate.Producer is r.Producer and s.View is substrate.View is r.View and s.ViewName is substrate.ViewName is r.ViewName and s.completed is substrate.completed and s.KindBuffer is substrate.KindBuffer and s.kind_buffer is substrate.kind_buffer and r.BLOB_THRESHOLD_BYTES == substrate.BLOB_THRESHOLD_BYTES"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/support.py tests/kernel/robustness_topologies.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/support.py tests/kernel/robustness_topologies.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_record_sources_agree.py tests/record/test_record_read_model.py tests/record/test_topology_manifest.py tests/record/test_record_comparator.py tests/record/test_narrate.py tests/record/test_graph.py tests/kernel/test_robustness_failures.py tests/kernel/test_robustness_ingestion.py tests/kernel/test_robustness_storage_and_cooldown.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- No record changes by design; neither helper is among the twelve run records. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither helper names `_support` or an inner module of `producer`, `predicate` or `view`, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk. Both are helpers that tests import; the nine test files in the command list are the ones whose source names `tests.record.support` or `robustness_topologies` (`grep -rln` over `tests`, run at `888e2f70`), less `tests/kernel/test_typed_topology.py`, which that search prints for the other kernel helper, `typed_topology_negatives.py`.
- The topologies of `tests/record/support.py` have committed records under `tests/fixtures/records`; the tests named above compare against them, and a Producer's kind, a Trigger's id and a View's name derive from the same functions as before.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by the tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
