# Sprint 348 — finish `test_game_of_life.py` and `test_game_of_life_declared.py`

---
id: 348
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/examples/test_game_of_life.py` and `tests/examples/test_game_of_life_declared.py` each open with one sentence saying what it tests, with no wave or sprint number.

## prerequisites

- none

## context_files

- `tests/examples/test_game_of_life.py`
- `tests/examples/test_game_of_life_declared.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the two files above

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/test_game_of_life.py`
- `tests/examples/test_game_of_life_declared.py`

### Edits

`tests/examples/test_game_of_life.py`, lines 3–8, old:

```python
"""Game of Life — CI structural + determinism tests (Wave 15).

The blinker is a period-2 oscillator (vertical -> horizontal -> vertical), so a two-generation
run must return to its starting grid, having genuinely changed in between — and every cell of a
generation must have computed concurrently against the shared world-state.
"""
```

New:

```python
"""Tests that the Game of Life blinker oscillates and that its runs are deterministic."""
```

`tests/examples/test_game_of_life_declared.py`, lines 3–7, old:

```python
"""Sprint 377 — the Game of Life engine is a frozen ``Topology`` declaration.

The record-level guard for `game_of_life` and `game_of_life_glider` is the golden master
(`test_golden_master_18_360`).
"""
```

New:

```python
"""Tests that the Game of Life is a Topology with world and cell Producers."""
```

### Content assertions

- `grep -qxF '"""Tests that the Game of Life blinker oscillates and that its runs are deterministic."""' tests/examples/test_game_of_life.py` returns 0
- `grep -qxF '"""Tests that the Game of Life is a Topology with world and cell Producers."""' tests/examples/test_game_of_life_declared.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/test_game_of_life.py tests/examples/test_game_of_life_declared.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/test_game_of_life.py tests/examples/test_game_of_life_declared.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/examples/test_game_of_life.py tests/examples/test_game_of_life_declared.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/test_game_of_life.py tests/examples/test_game_of_life_declared.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both files open with their sentence and their tests pass.

## notes

The imports inside `test_game_of_life_topology_is_a_declaration` stay: `ruff-form.toml` does not apply `PLC0415` to `tests/`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
