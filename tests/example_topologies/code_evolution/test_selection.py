# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the cheapest programs breed and that the search ends when it stops improving."""

import pytest

from example_topologies.code_evolution.selection import Program, Selection, best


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
