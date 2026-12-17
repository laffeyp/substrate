# Sprint 068 — the tool-loop topology and the adversarial-pair example import from the part packages

```yaml
---
id: 068
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the five imports in `src/substrate/topologies/tool_loop/topology.py` and the three in `src/substrate/examples/adversarial_pair.py` that name `substrate._support.names` or an inner module of the `producer`, `trigger` and `view` packages, so each names `substrate.names` or the package itself. The property to check: neither file contains `_support`, `producer.definition`, `trigger.context`, `view.definition` or `view.standard`.

## prerequisites

- 004 (`substrate.names`)
- 046 (`View` in `substrate.view`), 047 (`KindBuffer`, `kind_buffer` in `substrate.view`), 051 (`Producer` in `substrate.producer`), 052 (`Ctx` in `substrate.trigger`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topologies/tool_loop/topology.py` (125 lines)
- `src/substrate/examples/adversarial_pair.py` (169 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: five in `topology.py`, three in `adversarial_pair.py`. No import is merged with another and none moves.
- `from substrate.topology.definition import Initial, Topology` stays in both files (deck, Settled 2).
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/tool_loop/topology.py`
- `src/substrate/examples/adversarial_pair.py`

### Steps

1. In `src/substrate/topologies/tool_loop/topology.py`, change lines 25, 26, 29, 31 and 33. Lines 27, 28, 30 and 32 stay.

   Old lines 25–26, new lines 25–26:

```python
from substrate._support.names import ViewName
from substrate.producer.definition import Producer
```
```python
from substrate.names import ViewName
from substrate.producer import Producer
```

   Old line 29, new line 29:

```python
from substrate.trigger.context import Ctx
```
```python
from substrate.trigger import Ctx
```

   Old line 31, new line 31:

```python
from substrate.view.definition import View
```
```python
from substrate.view import View
```

   Old line 33, new line 33:

```python
from substrate.view.standard import KindBuffer
```
```python
from substrate.view import KindBuffer
```

2. In `src/substrate/examples/adversarial_pair.py`, change lines 37, 40 and 42. Lines 34–36, 38, 39 and 41 stay.

   Old line 37, new line 37:

```python
from substrate.trigger.context import Ctx
```
```python
from substrate.trigger import Ctx
```

   Old line 40, new line 40:

```python
from substrate.producer.definition import Producer
```
```python
from substrate.producer import Producer
```

   Old line 42, new line 42:

```python
from substrate.view.standard import kind_buffer
```
```python
from substrate.view import kind_buffer
```

### Content assertions

- `sh -c "! grep -qE '_support|producer\.definition|trigger\.context|view\.definition|view\.standard' src/substrate/topologies/tool_loop/topology.py src/substrate/examples/adversarial_pair.py"` returns 0.
- `grep -c '^from substrate.names import ViewName$' src/substrate/topologies/tool_loop/topology.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' src/substrate/topologies/tool_loop/topology.py` prints `1`.
- `grep -c '^from substrate.trigger import Ctx$' src/substrate/topologies/tool_loop/topology.py` prints `1`.
- `grep -c '^from substrate.view import' src/substrate/topologies/tool_loop/topology.py` prints `2`.
- `grep -c '^from substrate.trigger import Ctx$' src/substrate/examples/adversarial_pair.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' src/substrate/examples/adversarial_pair.py` prints `1`.
- `grep -c '^from substrate.view import kind_buffer$' src/substrate/examples/adversarial_pair.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.topologies.tool_loop.topology as t, substrate.examples.adversarial_pair as a; assert t.Ctx is substrate.Ctx is a.Ctx and t.Producer is substrate.Producer is a.Producer and t.View is substrate.View and t.KindBuffer is substrate.KindBuffer and t.ViewName is substrate.ViewName and a.kind_buffer is substrate.kind_buffer"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/tool_loop/topology.py src/substrate/examples/adversarial_pair.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/tool_loop/topology.py src/substrate/examples/adversarial_pair.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/tool_loop/topology.py src/substrate/examples/adversarial_pair.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tool_loop/test_tool_loop.py tests/agents/tool_loop/test_tool_loop_declared.py tests/examples/test_adversarial_pair.py tests/examples/test_examples_are_declarations.py -q`

## observation contract

- No record changes by design; `adversarial_pair` is one of the twelve run records, and the derived names in it (`kind-buffer-artifact`, `find-on-artifact`) come from the same `kebab` over the same class and function names. The tool loop is not among the twelve; its tests in the command list cover it. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names `_support` or an inner module of `producer`, `trigger` or `view`, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- `topology.py` then has two one-line imports from `substrate.view` and two from `substrate.trigger` (`Ctx` at line 29, `PerEvent, Trigger` at line 30); `adversarial_pair.py` has three from `substrate.trigger` (lines 34, 37, 38). They are left as separate statements so that each change is one line.
- The docstring of `adversarial_pair.py` cites a wave and a stage. It is chunk 2's to rewrite; this card touches imports only.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
