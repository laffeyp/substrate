# Sprint 069 — the code-evolution example and the conversation engine import from the part packages

```yaml
---
id: 069
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the two imports in `src/substrate/examples/code_evolution.py` and the six in `src/substrate/examples/conversation/engine.py` that name `substrate._support.names`, an inner module of the `producer`, `trigger` and `view` packages, or `substrate.topology.registration` for `RegistrationError`, so each names the module that holds the thing when pass 1 ends. The property to check: neither file contains `_support`, `producer.definition`, `trigger.context`, `view.definition`, `view.standard` or `topology.registration`.

## prerequisites

- 004 (`substrate.names`), 010 (`substrate.topology.exceptions`)
- 046 (`View` in `substrate.view`), 047 (`KindBuffer`, `kind_buffer` in `substrate.view`), 051 (`Producer` in `substrate.producer`), 052 (`Ctx` in `substrate.trigger`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/code_evolution.py` (323 lines)
- `src/substrate/examples/conversation/engine.py` (235 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: two in `code_evolution.py`, six in `engine.py`. No import is merged with another and none moves.
- `raise RegistrationError("a conversation needs at least 2 speakers")` in `engine.py` (line 196) is unchanged and raises the same class.
- The imports of `substrate.topology.definition` and `substrate.topology.join` stay (deck, Settled 2).
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/code_evolution.py`
- `src/substrate/examples/conversation/engine.py`

### Steps

1. In `src/substrate/examples/code_evolution.py`, change lines 64 and 66. Line 65, `from substrate.trigger import Trigger`, stays.

   Old line 64, new line 64:

```python
from substrate.producer.definition import Producer
```
```python
from substrate.producer import Producer
```

   Old line 66, new line 66:

```python
from substrate.view.standard import kind_buffer
```
```python
from substrate.view import kind_buffer
```

2. In `src/substrate/examples/conversation/engine.py`, change lines 42, 46, 50, 53, 55 and 56. Lines 43–45, 47–49, 51, 52, 54 and 57–59 stay.

   Old line 42, new line 42:

```python
from substrate.topology.registration import RegistrationError
```
```python
from substrate.topology.exceptions import RegistrationError
```

   Old line 46, new line 46:

```python
from substrate.view.standard import KindBuffer
```
```python
from substrate.view import KindBuffer
```

   Old line 50, new line 50:

```python
from substrate.trigger.context import Ctx
```
```python
from substrate.trigger import Ctx
```

   Old line 53, new line 53:

```python
from substrate.producer.definition import Producer
```
```python
from substrate.producer import Producer
```

   Old lines 55–56, new lines 55–56:

```python
from substrate.view.definition import View
from substrate._support.names import ViewName
```
```python
from substrate.view import View
from substrate.names import ViewName
```

### Content assertions

- `sh -c "! grep -qE '_support|producer\.definition|trigger\.context|view\.definition|view\.standard|topology\.registration' src/substrate/examples/code_evolution.py src/substrate/examples/conversation/engine.py"` returns 0.
- `grep -c '^from substrate.producer import Producer$' src/substrate/examples/code_evolution.py` prints `1`.
- `grep -c '^from substrate.view import kind_buffer$' src/substrate/examples/code_evolution.py` prints `1`.
- `grep -c '^from substrate.topology.exceptions import RegistrationError$' src/substrate/examples/conversation/engine.py` prints `1`.
- `grep -c '^from substrate.view import' src/substrate/examples/conversation/engine.py` prints `2`.
- `grep -c '^from substrate.trigger import Ctx$' src/substrate/examples/conversation/engine.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' src/substrate/examples/conversation/engine.py` prints `1`.
- `grep -c '^from substrate.names import ViewName$' src/substrate/examples/conversation/engine.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.examples.code_evolution as c, substrate.examples.conversation.engine as e; assert c.Producer is substrate.Producer is e.Producer and c.kind_buffer is substrate.kind_buffer and e.RegistrationError is substrate.RegistrationError and e.KindBuffer is substrate.KindBuffer and e.Ctx is substrate.Ctx and e.View is substrate.View and e.ViewName is substrate.ViewName"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/code_evolution.py src/substrate/examples/conversation/engine.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/code_evolution.py src/substrate/examples/conversation/engine.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/code_evolution.py src/substrate/examples/conversation/engine.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/test_code_evolution.py tests/examples/test_code_evolution_declared.py tests/examples/code_evolution/test_code_evolution_join.py tests/examples/conversation/test_conversation_engine.py tests/examples/conversation/test_conversation_declared.py tests/examples/conversation/test_conversation_demos.py -q`

## observation contract

- No record changes by design; `debate`, `intel_asymmetry`, `natural_conversation`, `natural_conversation_bare` and `prisoners_dilemma` are among the twelve run records, and the plan (pass 4) names the conversation examples as configurations of this engine. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names `_support`, an inner module of `producer`, `trigger` or `view`, or `topology.registration`, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk. `engine.py` is one of the nine files outside the chunk that took `RegistrationError` from `registration` (sprint 010, notes).
- Both docstrings cite waves, stages and a test file that no longer exists under that name. They are chunk 2's to rewrite; this card touches imports only.
- `substrate.examples` is in no layer of the layers contract and in no `source_modules` list read for this card (`pyproject.toml`, the first four contracts); it appears there only as a forbidden target.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
