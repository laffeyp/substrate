# Sprint 071 — the recursive-decomposition example and the code-synthesis reference import from the new places

```yaml
---
id: 071
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the one import in `src/substrate/examples/recursive_decomposition.py` and the five in `src/substrate/examples/spec_references/codesynth.py` that name `substrate._support.names`, an inner module of the `producer` and `view` packages, or `substrate.producer.embedded`, so each names `substrate.names`, `substrate.producer`, `substrate.view` or `substrate.embedded`. The property to check: neither file contains `_support`, `producer.definition`, `producer.embedded`, `view.definition` or `view.standard`.

## prerequisites

- 004 (`substrate.names`)
- 046 (`View` in `substrate.view`), 047 (`BufferView` in `substrate.view`), 049 (`src/substrate/embedded.py`), 051 (`Producer` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/recursive_decomposition.py` (172 lines)
- `src/substrate/examples/spec_references/codesynth.py` (196 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: one in `recursive_decomposition.py`, five in `codesynth.py`. No import is merged with another and none moves.
- `codesynth.py` keeps `import ast` (line 33) and the inner function named `ast` in `_ast_checker`; neither is touched.
- `from substrate.topology.definition import Initial, Topology` stays in both files (deck, Settled 2).
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/recursive_decomposition.py`
- `src/substrate/examples/spec_references/codesynth.py`

### Steps

1. In `src/substrate/examples/recursive_decomposition.py`, change line 35.

   Old:

```python
from substrate.producer.definition import Producer
```

   New:

```python
from substrate.producer import Producer
```

2. In `src/substrate/examples/spec_references/codesynth.py`, change lines 43, 44, 47, 48 and 49. Lines 40–42, 45 and 46 stay.

   Old lines 43–44, new lines 43–44:

```python
from substrate.view.standard import BufferView
from substrate.producer.definition import Producer
```
```python
from substrate.view import BufferView
from substrate.producer import Producer
```

   Old lines 47–49, new lines 47–49:

```python
from substrate.view.definition import View
from substrate._support.names import ViewName
from substrate.producer.embedded import Embedded, EmbeddedInput
```
```python
from substrate.view import View
from substrate.names import ViewName
from substrate.embedded import Embedded, EmbeddedInput
```

### Content assertions

- `sh -c "! grep -qE '_support|producer\.definition|producer\.embedded|view\.definition|view\.standard' src/substrate/examples/recursive_decomposition.py src/substrate/examples/spec_references/codesynth.py"` returns 0.
- `grep -c '^from substrate.producer import Producer$' src/substrate/examples/recursive_decomposition.py` prints `1`.
- `grep -c '^from substrate.view import BufferView$' src/substrate/examples/spec_references/codesynth.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' src/substrate/examples/spec_references/codesynth.py` prints `1`.
- `grep -c '^from substrate.view import View$' src/substrate/examples/spec_references/codesynth.py` prints `1`.
- `grep -c '^from substrate.names import ViewName$' src/substrate/examples/spec_references/codesynth.py` prints `1`.
- `grep -c '^from substrate.embedded import Embedded, EmbeddedInput$' src/substrate/examples/spec_references/codesynth.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.embedded as m, substrate.examples.recursive_decomposition as r, substrate.examples.spec_references.codesynth as c; assert r.Producer is substrate.Producer is c.Producer and c.Embedded is m.Embedded is substrate.Embedded and c.EmbeddedInput is m.EmbeddedInput and c.BufferView is substrate.BufferView and c.View is substrate.View and c.ViewName is substrate.ViewName"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/recursive_decomposition.py src/substrate/examples/spec_references/codesynth.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/recursive_decomposition.py src/substrate/examples/spec_references/codesynth.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/recursive_decomposition.py src/substrate/examples/spec_references/codesynth.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/test_recursive_decomposition.py tests/examples/test_recursive_decomposition_declared.py tests/examples/spec_references/test_reference_topologies.py tests/examples/test_golden_master.py -q`

## observation contract

- No record changes by design; `recursive_decomposition` is one of the twelve run records. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names `_support`, an inner module of `producer` or `view`, or `producer.embedded`, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk. `codesynth.py` is one of the four files outside the chunk that import `substrate.producer.embedded` (sprint 049, notes); sprint 116 removes that path and names this card as a prerequisite.
- `substrate.examples` is in no layer of the layers contract, so its import of `substrate.embedded` is not constrained by it.
- Both docstrings cite sprints, stages or section marks. They are chunk 2's to rewrite; this card touches imports only.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
