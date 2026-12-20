---
id: 285
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 285 — the second old test of the Game of Life goes

## scope

`tests/examples/test_game_of_life_declared.py` is removed. Two of its three checks, the kinds of the Producers and the ids of the Triggers, are in `tests/examples/game_of_life/test_topology.py`. The third, that the function returns a `Topology`, is now the definition of the class: `class GameOfLife(Topology)`.

## prerequisites

- 284 (writes the test that takes its place)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/examples/test_game_of_life_declared.py`
- `tests/examples/game_of_life/test_topology.py`, as card 284 creates it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The kinds of the two Producers and the ids of the two Triggers are still checked.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/test_game_of_life_declared.py`, removed

### Edits

**`tests/examples/test_game_of_life_declared.py`**: `git rm tests/examples/test_game_of_life_declared.py`.

### Content assertions

- `test ! -e tests/examples/test_game_of_life_declared.py`
- `grep -q '{"cell-on-cell-tick", "world-on-cell-next"}' tests/examples/game_of_life/test_topology.py`
- `grep -q '{"world", "cell"}' tests/examples/game_of_life/test_topology.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest tests/examples/game_of_life/test_topology.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 10: the tests of the example are in the folder that bears its name.

## done criteria

The Game of Life is tested in `tests/examples/game_of_life/` and nowhere else, but for the tests that run over every example.

## notes

C12: the file goes because it tests the old function, whose new form is a class. It checked that the function returns a `Topology`, which the class now is by its definition, and the kinds and ids above.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
