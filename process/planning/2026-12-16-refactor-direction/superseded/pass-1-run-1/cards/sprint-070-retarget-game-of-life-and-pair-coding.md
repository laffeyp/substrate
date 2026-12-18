# Sprint 070 — the game-of-life and pair-coding examples import from the part packages

```yaml
---
id: 070
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `888e2f70`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the four imports in `src/substrate/examples/game_of_life.py` and the four in `src/substrate/examples/pair_coding.py` that name `substrate._support.names` or an inner module of the `producer` and `view` packages, so each names `substrate.names`, `substrate.producer` or `substrate.view`. The property to check: neither file contains `_support`, `producer.definition`, `view.definition` or `view.standard`.

## prerequisites

- 004 (`substrate.names`)
- 046 (`View` in `substrate.view`), 047 (`KindBuffer` in `substrate.view`), 051 (`Producer` and `Body` in `substrate.producer`)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/game_of_life.py` (203 lines)
- `src/substrate/examples/pair_coding.py` (181 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change: four in each file. No import is merged with another and none moves.
- `from substrate.topology.definition import Initial, Topology` stays in both files (deck, Settled 2).
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/game_of_life.py`
- `src/substrate/examples/pair_coding.py`

### Steps

1. In `src/substrate/examples/game_of_life.py`, change lines 49, 50, 53 and 54. Lines 46–48, 51 and 52 stay.

   Old lines 49–50, new lines 49–50:

```python
from substrate.view.standard import KindBuffer
from substrate.producer.definition import Body, Producer
```
```python
from substrate.view import KindBuffer
from substrate.producer import Body, Producer
```

   Old lines 53–54, new lines 53–54:

```python
from substrate.view.definition import View
from substrate._support.names import ViewName
```
```python
from substrate.view import View
from substrate.names import ViewName
```

2. In `src/substrate/examples/pair_coding.py`, change lines 49, 52, 55 and 56. Lines 47, 48, 50, 51, 53 and 54 stay.

   Old line 49, new line 49:

```python
from substrate.view.standard import KindBuffer
```
```python
from substrate.view import KindBuffer
```

   Old line 52, new line 52:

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

- `sh -c "! grep -qE '_support|producer\.definition|view\.definition|view\.standard' src/substrate/examples/game_of_life.py src/substrate/examples/pair_coding.py"` returns 0.
- `grep -c '^from substrate.producer import Body, Producer$' src/substrate/examples/game_of_life.py` prints `1`.
- `grep -c '^from substrate.view import' src/substrate/examples/game_of_life.py` prints `2`.
- `grep -c '^from substrate.names import ViewName$' src/substrate/examples/game_of_life.py` prints `1`.
- `grep -c '^from substrate.producer import Producer$' src/substrate/examples/pair_coding.py` prints `1`.
- `grep -c '^from substrate.view import' src/substrate/examples/pair_coding.py` prints `2`.
- `grep -c '^from substrate.names import ViewName$' src/substrate/examples/pair_coding.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.producer as p, substrate.examples.game_of_life as g, substrate.examples.pair_coding as c; assert g.Body is p.Body and g.Producer is substrate.Producer is c.Producer and g.View is substrate.View is c.View and g.KindBuffer is substrate.KindBuffer is c.KindBuffer and g.ViewName is substrate.ViewName is c.ViewName"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/game_of_life.py src/substrate/examples/pair_coding.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/game_of_life.py src/substrate/examples/pair_coding.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/game_of_life.py src/substrate/examples/pair_coding.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/test_game_of_life.py tests/examples/test_game_of_life_declared.py tests/examples/test_pair_coding.py tests/examples/test_golden_master.py tests/examples/test_examples_are_declarations.py -q`

## observation contract

- No record changes by design; `game_of_life`, `game_of_life_glider` and `pair_coding` are three of the twelve run records. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names `_support` or an inner module of `producer` or `view`, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- `Body` is listed in `substrate.producer.__all__` (sprint 015), so `from substrate.producer import Body, Producer` names two public names of the package.
- Each file then has two one-line imports from `substrate.view`. They are left as two statements so that each change is one line.
- Both docstrings cite waves, sprints and stages. They are chunk 2's to rewrite; this card touches imports only.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
