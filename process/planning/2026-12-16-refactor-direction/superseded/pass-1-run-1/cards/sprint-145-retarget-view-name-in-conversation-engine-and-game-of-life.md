# Sprint 145 — the conversation engine and Game of Life take `ViewName` from `substrate.view`

```yaml
---
id: 145
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `76feb96b`, whose `src/` is that of `2f3fb7fc`, as card 069 leaves `src/substrate/examples/conversation/engine.py` and card 070 leaves `src/substrate/examples/game_of_life.py`.

## scope

Change the one import of `ViewName` in `src/substrate/examples/conversation/engine.py` and in `src/substrate/examples/game_of_life.py` from `substrate.names` to `substrate.view`. The property to check: neither file imports `ViewName` from `names`, and the `ViewName` each module holds is `substrate.view.ViewName`.

## prerequisites

- 069 (`engine.py` reads `from substrate.names import ViewName` at line 56)
- 070 (`game_of_life.py` reads `from substrate.names import ViewName` at line 54)
- 142 (`substrate.view` exports `ViewName`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/conversation/engine.py` (235 lines)
- `src/substrate/examples/game_of_life.py` (203 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the two import lines below change; each file keeps its line count (235 and 203).
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/conversation/engine.py`
- `src/substrate/examples/game_of_life.py`

### Steps

1. In `src/substrate/examples/conversation/engine.py`, change line 56. Line 55, `from substrate.view import View`, and lines 57–59 stay.

   Old:

```python
from substrate.names import ViewName
```

   New:

```python
from substrate.view import ViewName
```

2. In `src/substrate/examples/game_of_life.py`, change line 54, the last import line, with the same old and new line. Line 53, `from substrate.view import View`, stays.

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/examples/conversation/engine.py src/substrate/examples/game_of_life.py`.

### Content assertions

- `grep -c '^from substrate.view import ViewName$' src/substrate/examples/conversation/engine.py` prints `1`.
- `grep -c '^from substrate.view import ViewName$' src/substrate/examples/game_of_life.py` prints `1`.
- `sh -c "! grep -q 'names import ViewName' src/substrate/examples/conversation/engine.py src/substrate/examples/game_of_life.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.view as v, substrate.examples.conversation.engine as e, substrate.examples.game_of_life as g; assert e.ViewName is v.ViewName and g.ViewName is v.ViewName; assert e.TRANSCRIPT.name == 'transcript' and (g._GENS.name, g._NEXTS.name) == ('gens', 'nexts')"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/conversation/engine.py src/substrate/examples/game_of_life.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/conversation/engine.py src/substrate/examples/game_of_life.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/conversation/engine.py src/substrate/examples/game_of_life.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/conversation/test_conversation_engine.py tests/examples/conversation/test_conversation_declared.py tests/examples/conversation/test_conversation_demos.py tests/examples/test_game_of_life.py tests/examples/test_game_of_life_declared.py tests/examples/test_golden_master.py -q`

## observation contract

- No record changes by design: the View names `transcript`, `gens` and `nexts` are built by the same calls; `test_golden_master.py` compares fresh runs with the committed records. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both examples import `ViewName` from the View module, and every command above returns 0.

## notes

- Gap C of the review; the `ViewName` chain (142–152). The tests are those cards 069 and 070 run for these two files.
- Cards 069 and 070 change import lines one for one, so the line numbers above are those at `2f3fb7fc`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
