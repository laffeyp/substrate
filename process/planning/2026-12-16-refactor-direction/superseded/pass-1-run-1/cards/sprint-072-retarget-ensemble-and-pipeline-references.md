# Sprint 072 — the ensemble and pipeline references import from the new places

```yaml
---
id: 072
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the three imports in `src/substrate/examples/spec_references/ensemble.py` and the four in `src/substrate/examples/spec_references/pipeline.py` that name `substrate._support` or an inner module of the `producer`, `predicate` and `view` packages, so each names `substrate.event`, `substrate.names`, `substrate.producer`, `substrate.predicate` or `substrate.view`. The property to check: neither file contains `_support`, `producer.definition`, `predicate.definition`, `view.definition` or `view.standard`.

## prerequisites

- 002 (`PRODUCER_EMITTED_INVALID` in `substrate.event`), 004 (`substrate.names`)
- 046 (`View` in `substrate.view`), 047 (`kind_buffer` in `substrate.view`), 048 (`completed` in `substrate.predicate`), 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/spec_references/ensemble.py` (130 lines)
- `src/substrate/examples/spec_references/pipeline.py` (272 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: three in `ensemble.py`, four in `pipeline.py`. No import is merged with another and none moves.
- In `pipeline.py`, line 47 (`from substrate.event import Subscription`), line 58 (`from substrate.runtime.lifecycle_events import ProducerEmittedInvalidEvent`) and line 59 (`from substrate.event import Event`) stay as they are.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/spec_references/ensemble.py`
- `src/substrate/examples/spec_references/pipeline.py`

### Steps

1. In `src/substrate/examples/spec_references/ensemble.py`, change lines 39, 41 and 42. Line 40, `from substrate.trigger import Trigger`, stays.

   Old line 39, new line 39:

```python
from substrate.producer.definition import Producer
```
```python
from substrate.producer import Producer
```

   Old lines 41–42, new lines 41–42:

```python
from substrate.predicate.definition import completed
from substrate.view.standard import kind_buffer
```
```python
from substrate.predicate import completed
from substrate.view import kind_buffer
```

2. In `src/substrate/examples/spec_references/pipeline.py`, change lines 46, 52, 53 and 57. Lines 47–51 and 54–56 stay.

   Old line 46, new line 46:

```python
from substrate._support.kinds import PRODUCER_EMITTED_INVALID
```
```python
from substrate.event import PRODUCER_EMITTED_INVALID
```

   Old lines 52–53, new lines 52–53:

```python
from substrate._support.names import ViewName, kebab
from substrate.producer.definition import Producer
```
```python
from substrate.names import ViewName, kebab
from substrate.producer import Producer
```

   Old line 57, new line 57:

```python
from substrate.view.definition import View
```
```python
from substrate.view import View
```

### Content assertions

- `sh -c "! grep -qE '_support|(producer|predicate|view)\.definition|view\.standard' src/substrate/examples/spec_references/ensemble.py src/substrate/examples/spec_references/pipeline.py"` returns 0.
- `grep -c '^from substrate.producer import Producer$' src/substrate/examples/spec_references/ensemble.py` prints `1`.
- `grep -c '^from substrate.predicate import completed$' src/substrate/examples/spec_references/ensemble.py` prints `1`.
- `grep -c '^from substrate.view import kind_buffer$' src/substrate/examples/spec_references/ensemble.py` prints `1`.
- `grep -c '^from substrate.event import' src/substrate/examples/spec_references/pipeline.py` prints `3`.
- `grep -c '^from substrate.names import ViewName, kebab$' src/substrate/examples/spec_references/pipeline.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' src/substrate/examples/spec_references/pipeline.py` prints `1`.
- `grep -c '^from substrate.view import View$' src/substrate/examples/spec_references/pipeline.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.names as n, substrate.event as v, substrate.examples.spec_references.ensemble as e, substrate.examples.spec_references.pipeline as p; assert e.Producer is substrate.Producer is p.Producer and e.completed is substrate.completed and e.kind_buffer is substrate.kind_buffer and p.kebab is n.kebab and p.ViewName is substrate.ViewName and p.View is substrate.View and p.PRODUCER_EMITTED_INVALID == v.PRODUCER_EMITTED_INVALID"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/spec_references/ensemble.py src/substrate/examples/spec_references/pipeline.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/spec_references/ensemble.py src/substrate/examples/spec_references/pipeline.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/spec_references/ensemble.py src/substrate/examples/spec_references/pipeline.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/spec_references/test_reference_topologies.py tests/examples/test_golden_master.py tests/examples/test_examples_are_declarations.py -q`

## observation contract

- No record changes by design. Neither reference topology is among the twelve run records; the test files in the command list run both. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names `_support` or an inner module of `producer`, `predicate` or `view`, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- `pipeline.py` then has three one-line imports from `substrate.event` (lines 46, 47 and 59). They are left as three statements so that each change is one line.
- `pipeline.py` derives a view name with `kebab`; the function is the same object in `substrate.names` (sprint 004), so the name `invalid-by-row` does not change.
- Both docstrings cite stages and section marks. They are chunk 2's to rewrite; this card touches imports only.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
