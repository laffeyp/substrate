# Sprint 066 — the `best_of_n` and `code_review` topologies import from the part packages

```yaml
---
id: 066
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the five imports in `src/substrate/topologies/best_of_n/__init__.py` and the five in `src/substrate/topologies/code_review/__init__.py` that name `substrate._support.names` or an inner module of the `view`, `trigger`, `producer` and `predicate` packages, so each names `substrate.names` or the package itself. The property to check: neither file contains `_support`, `.definition`, `view.standard` or `trigger.context` in an import of those four packages.

## prerequisites

- 004 (`substrate.names`)
- 046 (`View` in `substrate.view`), 047 (`KindBuffer` in `substrate.view`), 048 (`completed` in `substrate.predicate`), 051 (`Producer` in `substrate.producer`), 052 (`Ctx` in `substrate.trigger`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topologies/best_of_n/__init__.py` (185 lines)
- `src/substrate/topologies/code_review/__init__.py` (175 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: five in each file. No import is merged with another and none moves.
- The imports of `...topology.definition` and `...topology.join` stay in both files: `topology/` remains a package of modules through pass 1 (deck, Settled 2).
- An absolute import stays absolute and a relative one stays relative.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/best_of_n/__init__.py`
- `src/substrate/topologies/code_review/__init__.py`

### Steps

1. In `src/substrate/topologies/best_of_n/__init__.py`, change lines 36, 38, 41, 42 and 43. Lines 35, 37, 39, 40, 44 and 45 stay.

   Old line 36, new line 36:

```python
from substrate.view.standard import KindBuffer
```
```python
from substrate.view import KindBuffer
```

   Old line 38, new line 38:

```python
from ...trigger.context import Ctx
```
```python
from ...trigger import Ctx
```

   Old lines 41–43, new lines 41–43:

```python
from ...producer.definition import Producer
from ...view.definition import View
from ..._support.names import ViewName
```
```python
from ...producer import Producer
from ...view import View
from ...names import ViewName
```

2. In `src/substrate/topologies/code_review/__init__.py`, change lines 34, 37, 39, 40 and 41. Lines 31–33, 35, 36, 38 and 42 stay.

   Old line 34, new line 34:

```python
from substrate.view.standard import KindBuffer
```
```python
from substrate.view import KindBuffer
```

   Old line 37, new line 37:

```python
from ...producer.definition import Producer
```
```python
from ...producer import Producer
```

   Old lines 39–41, new lines 39–41:

```python
from ...view.definition import View
from ..._support.names import ViewName
from ...predicate.definition import completed
```
```python
from ...view import View
from ...names import ViewName
from ...predicate import completed
```

### Content assertions

- `sh -c "! grep -qE '_support|(producer|view|predicate)\.definition|view\.standard|trigger\.context' src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/code_review/__init__.py"` returns 0.
- `grep -c '^from substrate.view import KindBuffer$' src/substrate/topologies/best_of_n/__init__.py` prints `1`.
- `grep -c '^from ...trigger import Ctx$' src/substrate/topologies/best_of_n/__init__.py` prints `1`.
- `grep -c '^from ...producer import Producer$' src/substrate/topologies/best_of_n/__init__.py` prints `1`.
- `grep -c '^from ...view import View$' src/substrate/topologies/best_of_n/__init__.py` prints `1`.
- `grep -c '^from ...names import ViewName$' src/substrate/topologies/best_of_n/__init__.py` prints `1`.
- `grep -c '^from substrate.view import KindBuffer$' src/substrate/topologies/code_review/__init__.py` prints `1`.
- `grep -c '^from ...producer import Producer$' src/substrate/topologies/code_review/__init__.py` prints `1`.
- `grep -c '^from ...predicate import completed$' src/substrate/topologies/code_review/__init__.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.topologies.best_of_n as b, substrate.topologies.code_review as c; assert b.Ctx is substrate.Ctx and b.Producer is substrate.Producer is c.Producer and b.View is substrate.View is c.View and b.KindBuffer is substrate.KindBuffer is c.KindBuffer and b.ViewName is substrate.ViewName and c.completed is substrate.completed"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/code_review/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/code_review/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/code_review/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_best_of_n.py tests/agents/patterns/test_best_of_n_fragment.py tests/agents/patterns/test_best_of_n_join.py tests/agents/patterns/test_code_review.py tests/agents/patterns/test_code_review_declared.py tests/agents/patterns/test_code_review_join.py tests/agents/patterns/test_code_review_golden_master.py -q`

## observation contract

- No record changes by design; `src/substrate/topologies/code_review/records/ci_mode.record` is one of the twelve run records, and its `RunStarted` manifest names each Producer by qualified name, which holds no module path. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both topology packages import the parts from `substrate.view`, `substrate.trigger`, `substrate.producer`, `substrate.predicate` and `substrate.names`, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- `substrate.topologies` is in no layer of the layers contract. It is a forbidden target of the closed-core and general-computation contracts and a source of the test-support contract; none of the new imports reaches `substrate.testing_support`.
- Both docstrings cite sprints, waves or section marks. They are chunk 2's to rewrite; this card touches imports only.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
