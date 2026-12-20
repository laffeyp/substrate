---
id: 187
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 187 — which programs breed, and when the search ends

## scope

`examples/code_evolution/selection.py` is created with its test. It holds `Program`, a program that passed its gate, and `Selection`, which answers which programs are the parents of the next generation and whether the search is over.

## prerequisites

- 185 (creates the package)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/code_evolution.py`, lines 78–102 and 168–187
- `tests/examples/test_code_evolution.py`, lines 18–69

## signal contract

### Emits

- none; the module runs no Topology

### Consumes

- the files under `context_files`

### Invariants

- The same programs give the same parents, the same best and the same end as in the old `_decide`.

## artifact contract

### Files created

- `examples/code_evolution/selection.py`
- `tests/examples/code_evolution/test_selection.py`

### Files modified

- none

### Edits

**`examples/code_evolution/selection.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Which programs are the parents of the next generation, and when the search is over."""

from __future__ import annotations

from collections.abc import Sequence

from msgspec import Struct


class Program(Struct, frozen=True):
    gen: int
    slot: int
    code: str
    cost: int


class Selection:
    def __init__(self, *, max_generations: int = 4, elite_size: int = 2, patience: int = 3) -> None:
        _refuse_below(1, "max_generations", max_generations)
        _refuse_below(0, "elite_size", elite_size)
        _refuse_below(1, "patience", patience)
        self._max_generations = max_generations
        self._elite_size = elite_size
        self._patience = patience

    def elite(self, programs: Sequence[Program]) -> tuple[Program, ...]:
        return tuple(sorted(programs, key=_rank)[: self._elite_size])

    def is_over(self, programs: Sequence[Program], gen: int) -> bool:
        return gen >= self._max_generations or self._is_stagnant(programs, gen)

    def _is_stagnant(self, programs: Sequence[Program], gen: int) -> bool:
        earlier = [program.cost for program in programs if program.gen <= gen - self._patience]
        return bool(earlier) and min(earlier) == min(program.cost for program in programs)


def best(programs: Sequence[Program]) -> Program | None:
    return min(programs, key=_rank, default=None)


def _refuse_below(least: int, name: str, number: int) -> None:
    if number < least:
        raise ValueError(f"{name} must be >= {least}, got {number}")


def _rank(program: Program) -> tuple[int, int, int]:
    return program.cost, program.gen, program.slot
```

**`tests/examples/code_evolution/test_selection.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the cheapest programs breed and that the search ends when it stops improving."""

import pytest

from examples.code_evolution.selection import Program, Selection, best


def _one_program_for_each_generation(*costs):
    return [Program(gen=gen, slot=0, code="", cost=cost) for gen, cost in enumerate(costs, start=1)]


def test_the_elite_is_the_cheapest_programs_cheapest_first():
    programs = [
        Program(gen=1, slot=0, code="a", cost=50),
        Program(gen=1, slot=1, code="b", cost=30),
        Program(gen=1, slot=2, code="c", cost=70),
    ]

    elite = Selection(elite_size=2).elite(programs)

    assert [program.code for program in elite] == ["b", "a"]


def test_an_elite_of_none_has_no_parents():
    programs = _one_program_for_each_generation(50, 30)

    assert Selection(elite_size=0).elite(programs) == ()


@pytest.mark.parametrize(
    ("limits", "message"),
    [
        ({"max_generations": 0}, "max_generations must be >= 1, got 0"),
        ({"elite_size": -1}, "elite_size must be >= 0, got -1"),
        ({"patience": 0}, "patience must be >= 1, got 0"),
    ],
    ids=["no-generation", "elite-below-none", "no-patience"],
)
def test_a_limit_that_cannot_be_kept_is_refused(limits, message):
    with pytest.raises(ValueError, match=message):
        Selection(**limits)


def test_the_best_is_the_cheapest():
    dear, cheap = Program(gen=1, slot=0, code="", cost=50), Program(gen=2, slot=0, code="", cost=20)

    assert best([dear, cheap]) == cheap


def test_the_best_of_equal_cost_is_the_earliest():
    late, early = Program(gen=2, slot=0, code="", cost=20), Program(gen=1, slot=1, code="", cost=20)

    assert best([late, early]) == early


def test_no_program_is_the_best_of_none():
    assert best([]) is None


@pytest.mark.parametrize("programs", [[], _one_program_for_each_generation(50, 20)])
def test_the_search_is_over_at_the_last_generation(programs):
    assert Selection(max_generations=2, patience=5).is_over(programs, 2)


def test_the_search_is_over_when_the_cost_has_not_fallen_for_as_long_as_its_patience():
    selection = Selection(max_generations=10, patience=2)

    assert selection.is_over(_one_program_for_each_generation(30, 30, 30), 3)


@pytest.mark.parametrize(
    ("costs", "gen"),
    [((50, 40, 30), 3), ((30, 30), 2), ((), 5)],
    ids=["cost falls", "patience is not spent", "nothing has passed"],
)
def test_the_search_goes_on(costs, gen):
    selection = Selection(max_generations=10, patience=2)

    assert not selection.is_over(_one_program_for_each_generation(*costs), gen)
```

### Content assertions

- `sh -c 'test "$(grep -c "^def test_" tests/examples/code_evolution/test_selection.py)" -eq 9'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/code_evolution/selection.py tests/examples/code_evolution/test_selection.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/code_evolution/selection.py tests/examples/code_evolution/test_selection.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/code_evolution/selection.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/code_evolution` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/code_evolution/test_selection.py` returns 0

## observation contract

None beyond the tests of the card.

## rules

- 11: what makes a program fit to breed is one decision, in a module of its own.
- 14: `_decide` returned one of three words with a value for each. Each question is now its own function.
- 15: `Selection` joins the three limits with the answers that depend on them. `best` depends on none, so it is a function.
- 16: a `Program` has passed its gate, so no field says whether it has.
- 18: the module takes values and returns values.
- 19: a limit that cannot be kept is refused when the `Selection` is made.

## done criteria

The nine tests, fourteen cases in all, pass.

## notes

C12, the five tests of `_decide` and their new places: that the best is the cheapest is in `test_the_best_is_the_cheapest`, and that the search ends at the last generation in `test_the_search_is_over_at_the_last_generation`, whose empty case, with `test_no_program_is_the_best_of_none`, is the search that found nothing. The elite is in the first test, stagnation in the last but one, and a falling cost in the last.

The old code took any number. With no generations it ran one, with an elite of -1 it bred from every program but the dearest, and with a patience of 0 it ended after the first generation, progress or not. An elite of 0 does what it says: each generation starts from the task alone.

Stagnation asks for a program from `patience` generations ago. The old code put 1,000,000,000 where there was none, and came to the same answer.

The module and its test are one card because neither changes another file.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The tests of the card are the observation.
- [x] Two files, one concept.
