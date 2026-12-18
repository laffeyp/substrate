# Sprint 273 — the Game of Life example opens with one plain sentence

```yaml
---
id: 273
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card before this one changes `src/substrate/examples/game_of_life.py`.

## scope

Replace the module docstring of `src/substrate/examples/game_of_life.py` (lines 3–36, which cite "Wave 15", "Stage 5 of the substrate refactor" and "design review r3") with one plain sentence saying what the file does. The property to check: the module docstring is one line, equal to the sentence below, and the two Game of Life test modules pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/game_of_life.py` (203 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed. The file has no NOTE comment.
- No line after the docstring changes. No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/game_of_life.py`

### Steps

1. Replace lines 3–36 (34 lines) with one line.

   Old (first and last lines of the block; every line from 3 to 36 goes):

```python
"""Conway's Game of Life — a tick-based simulation (Wave 15).
...
own name map.
"""
```

   New:

```python
"""Conway's Game of Life, with a world Producer per generation and a cell Producer per cell."""
```

   The file becomes 170 lines; line 5 is `from __future__ import annotations`.

### Content assertions

- `sed -n 3p src/substrate/examples/game_of_life.py` prints `"""Conway's Game of Life, with a world Producer per generation and a cell Producer per cell."""`.
- `sed -n 5p src/substrate/examples/game_of_life.py` prints `from __future__ import annotations`.
- `test "$(wc -l < src/substrate/examples/game_of_life.py | tr -d ' ')" = 170` returns 0.
- `sh -c "! grep -nE 'Wave|Stage 5|design review' src/substrate/examples/game_of_life.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/game_of_life.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/game_of_life.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/game_of_life.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/test_game_of_life.py tests/examples/test_game_of_life_declared.py -q`

## observation contract

- No record changes by design; the `game_of_life` and `game_of_life_glider` records hold Producer `qualname`s, not source text. The record comparison runs at chunk close (checklist G).

## done criteria

The file opens, after the license header, with one plain sentence saying what it does, and every command above returns 0.

## notes

- 95 columns, under `max-doc-length = 100`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
