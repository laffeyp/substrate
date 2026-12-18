# Sprint 204 — `tests/examples/test_code_evolution_declared.py` and `tests/examples/test_game_of_life.py` open with one plain sentence

```yaml
---
id: 204
status: pending
phase: 1
pass_kind: docs
---
```

Kind: describe (module docstring only). Written against substrate `76feb96b`. No card of 054–108 changes either file.

## scope

Replace the module docstring of `tests/examples/test_code_evolution_declared.py` (lines 3–8) and of `tests/examples/test_game_of_life.py` (lines 3–8) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: line 3 of each file is exactly the new one-line docstring, the license header on lines 1–2 is unchanged, and both files still collect and pass the same tests.

## prerequisites

- none. Deck order: this card runs after 203.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/examples/test_code_evolution_declared.py` (58 lines)
- `tests/examples/test_game_of_life.py` (44 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the module docstring changes in each file; lines 1–2 (the license header) and every line after the docstring stay as they are.
- No test is removed, skipped or renamed: each file keeps its two test functions.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/test_code_evolution_declared.py`
- `tests/examples/test_game_of_life.py`

### Steps

1. In `tests/examples/test_code_evolution_declared.py`, replace lines 3–8 with one line.

   Old lines 3–8:

```python
"""Sprint 383 — code_evolution is a frozen ``Topology`` declaration.

code_evolution has no committed `ci_mode` record. It authors from primitives (it owns its
Spawn/Genome/Fitness vocabulary), so the declaration is checked directly: its shape, and a fresh CI
run's terminal `Evolved` cost against the genome's real AST cost.
"""
```

   New line 3:

```python
"""Tests that code evolution is a Topology whose CI run reaches the real cost of its genome."""
```

2. In `tests/examples/test_game_of_life.py`, replace lines 3–8 with one line.

   Old lines 3–8:

```python
"""Game of Life — CI structural + determinism tests (Wave 15).

The blinker is a period-2 oscillator (vertical -> horizontal -> vertical), so a two-generation
run must return to its starting grid, having genuinely changed in between — and every cell of a
generation must have computed concurrently against the shared world-state.
"""
```

   New line 3:

```python
"""Tests that the Game of Life blinker oscillates and that its runs are deterministic."""
```

After the steps, `test_code_evolution_declared.py` has 53 lines and `test_game_of_life.py` 39.

### Content assertions

- `grep -cxF '"""Tests that code evolution is a Topology whose CI run reaches the real cost of its genome."""' tests/examples/test_code_evolution_declared.py` prints `1`.
- `grep -cxF '"""Tests that the Game of Life blinker oscillates and that its runs are deterministic."""' tests/examples/test_game_of_life.py` prints `1`.
- `sed -n 5p tests/examples/test_code_evolution_declared.py` prints `from __future__ import annotations`.
- `sed -n 5p tests/examples/test_game_of_life.py` prints `import pytest`.
- `grep -c '^# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0$' tests/examples/test_code_evolution_declared.py tests/examples/test_game_of_life.py` prints `1` for each file.
- `sh -c "! grep -nE 'Sprint|Wave' tests/examples/test_code_evolution_declared.py tests/examples/test_game_of_life.py"` returns 0.
- `grep -cE '^(async )?def test_' tests/examples/test_code_evolution_declared.py` prints `2`.
- `grep -cE '^(async )?def test_' tests/examples/test_game_of_life.py` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/test_code_evolution_declared.py tests/examples/test_game_of_life.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/test_code_evolution_declared.py tests/examples/test_game_of_life.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/test_code_evolution_declared.py tests/examples/test_game_of_life.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command above reports `4 passed` (run at `76feb96b`).
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its license header, with the one-sentence docstring above, the two files pass their four tests, and every command above returns 0.

## notes

- Gap-B entries 101 and 102: `test_code_evolution_declared.py` cites "sprint 3" (from "Sprint 383"), `test_game_of_life.py` cites "wave 1" (from "Wave 15").
- `test_code_evolution_declared.py` imports `tests.examples.code_evolution_task`; card 136 removes `tests/examples/__init__.py` and does not change this file.
- Neither file holds a NOTE comment.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
