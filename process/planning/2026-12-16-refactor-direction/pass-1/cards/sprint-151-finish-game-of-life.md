# Sprint 151 — `game_of_life.py` meets the form

---
id: 151
status: pending
phase: 1
pass_kind: architecture
---

## scope

In `src/substrate/examples/game_of_life.py`, replace the docstring with one plain sentence and import `ViewName` from `substrate.view.definition`. The property to check: the module does not name `substrate._support`.

## prerequisites

- The `core` card (001–060) that defines `ViewName` in `src/substrate/view/definition.py`

## context_files

- `sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Placement of the rest of `_support/` (rule 7)", the row for `ViewName`
- `src/substrate/examples/game_of_life.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- Only the docstring and import lines change; the two committed run records (`game_of_life`, `game_of_life_glider`) do not.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/game_of_life.py`, lines 3–36. Old:

```python
"""Conway's Game of Life — a tick-based simulation (Wave 15).

The canonical cellular automaton as a Substrate topology, and the shape the "simulation"
slot is about: many Producers acting each tick against a shared world-state Producer, the
whole run replayable from the log.

  - a `world` Producer emits the current `Generation` (the shared grid) and fans it out as
    one `CellTick` per cell;
  - a `cell` Producer per cell reads its 3x3 neighborhood from the shared grid, applies the
    Life rule (a live cell with 2-3 live neighbors survives; a dead cell with exactly 3 is
    born), and emits its next state;
  - when every cell of a generation has reported, a step Trigger assembles the next grid and
    re-fires `world` for the next tick.

Every cell of a generation runs CONCURRENTLY — the substrate's "nothing sequential that
doesn't have to be" — and the run is replayable from the log: the grid at every generation is
on the record, and the run re-derives identically (the Life rule is a pure function). The loop
is bounded by a generation budget; the grid at each step is a typed event, not hidden state.

CI: a 5x5 grid seeded with a blinker — a period-2 oscillator that flips vertical -> horizontal
-> vertical — run for two generations, so the committed record returns to its start. A
convergence early-stop (still life / repeated grid) is a natural extension; the budget keeps
the demo crisp.

Stage 5 of the substrate refactor: `game_of_life_topology` returns a frozen typed `Topology`
declaration (design review r3 "Topology construction"), not a builder-function callback.
The two Producer kinds derive from their body functions (`world`, `cell`); the
two Trigger ids fall out of the code (`cell-on-cell-tick`, `world-on-cell-next`); the two View
names pin to the closed `_Vocab` enum (`gens` / `nexts` — a contract the Triggers read). The events
are byte-identical to the pre-conversion builder's under a committed derived-name map (only the
derived names and `fingerprint.qualname` differ). The records-only `game_of_life_glider` variant
(`ci_configurations.py`: same engine, a 7x7 glider for four generations) is regenerated under its
own name map.
"""
```

New:

```python
"""Runs Conway's Game of Life as a Topology of a world Producer and a cell Producer."""
```

- The same file, lines 53–54 as they stand before the edit above. Old:

```python
from substrate.view.definition import View
from substrate._support.names import ViewName
```

New:

```python
from substrate.view.definition import View, ViewName
```

### Content assertions

- `sh -c "! grep -q '_support' src/substrate/examples/game_of_life.py"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/game_of_life.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/game_of_life.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/game_of_life.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/game_of_life.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "examples/game_of_life.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/test_game_of_life.py tests/examples/test_game_of_life_declared.py` returns 0

## done criteria

The module opens with one plain sentence and imports `ViewName` from its home.

## notes

None.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.
