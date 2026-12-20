---
id: 284
status: pending
phase: 4
pass_kind: observation
---

# Sprint 284 — the Game of Life is tested by its record

## scope

`tests/examples/game_of_life/test_topology.py` is created. It checks the grids, the cells and the end of a game from its record, and the parts of the Topology. `tests/examples/test_game_of_life.py`, whose every check is in the new file, is removed.

## prerequisites

- 101 (creates `tests/support/recorded_events.py`)
- 283 (creates `examples/game_of_life/topology.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/game_of_life/topology.py`, as card 283 creates it
- `examples/game_of_life/grid.py`, as card 281 creates it
- `tests/examples/test_game_of_life.py`
- `tests/examples/test_game_of_life_declared.py`
- `src/substrate/testing_support/time_budget.py`
- `tests/support/recorded_events.py`, as card 101 creates it

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `GameOfLife`

### Consumes

- the files under `context_files`

### Invariants

- Every behavior the removed file checked is checked in the new one.

## artifact contract

### Files created

- `tests/examples/game_of_life/test_topology.py`

### Files modified

- `tests/examples/test_game_of_life.py`, removed

### Edits

**`tests/examples/game_of_life/test_topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the generations a Game of Life records, the parts it is made of, and what it refuses."""

from collections import Counter

import pytest

from examples.game_of_life import CellNext, GameOfLife, Generation
from examples.game_of_life.grid import BLINKER, GLIDER
from substrate import RUN_FINALISED, RunStatus, first_divergence, read_last_envelope
from substrate.testing_support.time_budget import NO_BUDGET_US
from tests.support.recorded_events import recorded

BLINKER_TURNED = (
    (0, 0, 0, 0, 0),
    (0, 0, 0, 0, 0),
    (0, 1, 1, 1, 0),
    (0, 0, 0, 0, 0),
    (0, 0, 0, 0, 0),
)


async def test_the_blinker_turns_and_turns_back(tmp_path):
    result = await GameOfLife(BLINKER, generations=2).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    assert recorded(tmp_path, Generation) == [
        Generation(tick=0, grid=BLINKER),
        Generation(tick=1, grid=BLINKER_TURNED),
        Generation(tick=2, grid=BLINKER),
    ]


async def test_the_glider_moves_one_cell_down_and_right_in_four_generations(tmp_path):
    await GameOfLife(GLIDER, generations=4).run(tmp_path)

    moved = ((0,) * 7, *((0, *row[:-1]) for row in GLIDER[:-1]))
    assert recorded(tmp_path, Generation)[-1] == Generation(tick=4, grid=moved)


async def test_each_cell_is_computed_once_for_each_new_generation(tmp_path):
    await GameOfLife(BLINKER, generations=2).run(tmp_path)

    computed = recorded(tmp_path, CellNext)
    assert Counter(cell.tick for cell in computed) == {0: 25, 1: 25}
    assert len({(cell.tick, cell.row, cell.col) for cell in computed}) == 50


async def test_the_run_is_finalised_at_the_last_generation(tmp_path):
    await GameOfLife(BLINKER, generations=0).run(tmp_path)

    assert recorded(tmp_path, Generation) == [Generation(tick=0, grid=BLINKER)]
    assert read_last_envelope(tmp_path)["kind"] == RUN_FINALISED


async def test_two_games_from_one_grid_have_one_record(tmp_path):
    for name in ("first", "second"):
        await GameOfLife(BLINKER, generations=2).run(tmp_path / name, budget_us=NO_BUDGET_US)

    assert first_divergence(tmp_path / "first", tmp_path / "second") is None


def test_a_world_and_a_cell_start_each_other():
    game = GameOfLife(BLINKER, generations=2)

    assert {producer.kind for producer in game.producers} == {"world", "cell"}
    assert {trigger.id for trigger in game.triggers} == {"cell-on-cell-tick", "world-on-cell-next"}


def test_a_grid_that_is_not_rectangular_is_refused():
    with pytest.raises(ValueError, match="must be rectangular"):
        GameOfLife(((0, 1), (1,)), generations=2)


def test_a_negative_number_of_generations_is_refused():
    with pytest.raises(ValueError, match="cannot be negative: -1"):
        GameOfLife(BLINKER, generations=-1)
```

**`tests/examples/test_game_of_life.py`**: `git rm tests/examples/test_game_of_life.py`.

### Content assertions

- `test ! -e tests/examples/test_game_of_life.py`
- `sh -c 'test "$(grep -cE "^(async )?def test_" tests/examples/game_of_life/test_topology.py)" -eq 8'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/game_of_life/test_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/game_of_life/test_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/game_of_life` returns 0

## observation contract

### Input fixtures

- The blinker over two generations and over none, and the glider over four.

### Expected runtime signals

- `Generation` for ticks 0, 1 and 2 of the blinker: upright, lying, upright.
- 25 `CellNext` for tick 0 and 25 for tick 1, and none for tick 2.
- `substrate.RunFinalised` is the last event.

## rules

- 12: `recorded` is the shared reader of card 101; `read_last_envelope`, `first_divergence` and `NO_BUDGET_US` are substrate's.
- 21: each test runs a game as a caller would and reads its record.

## done criteria

The eight tests pass, and the old file is gone.

## notes

C12: `test_game_of_life.py` goes because its example is written anew in `examples/`. Its checks and their new places:

| Old check | New test |
| --- | --- |
| the status, the ticks 0 to 2, the blinker turning and turning back | `test_the_blinker_turns_and_turns_back` |
| 25 `CellNext` for tick 0 and for tick 1 | `test_each_cell_is_computed_once_for_each_new_generation` |
| the last event is `substrate.RunFinalised` | `test_the_run_is_finalised_at_the_last_generation` |
| two runs do not diverge | `test_two_games_from_one_grid_have_one_record` |

Two checks of `test_game_of_life_declared.py`, the kinds of the Producers and the ids of the Triggers, are in `test_a_world_and_a_cell_start_each_other`; card 285 removes that file and says where its third check went.

The old module is still run by `test_golden_master.py` and `test_examples_through_the_command_line.py` until the closing group removes it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
