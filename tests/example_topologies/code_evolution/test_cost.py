# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a smaller program costs less and that one that cannot be read has no cost."""

import pytest

from example_topologies.code_evolution.cost import NO_COST, syntax_cost

_TERSE = "def f(x: int) -> int:\n    return x + 1\n"
_VERBOSE = "def f(x: int) -> int:\n    y = x\n    z = 1\n    return y + z\n"


def test_a_smaller_program_costs_less():
    assert 0 < syntax_cost({"m.py": _TERSE}) < syntax_cost({"m.py": _VERBOSE})


def test_the_cost_of_a_program_is_that_of_its_python_files_together():
    both = syntax_cost({"a.py": _TERSE, "b.py": _VERBOSE, "README.md": "# Two modules"})

    assert both == syntax_cost({"a.py": _TERSE}) + syntax_cost({"b.py": _VERBOSE})


@pytest.mark.parametrize("files", [{}, {"README.md": "# None"}, {"m.py": "def f(:"}])
def test_what_is_not_readable_python_has_no_cost(files):
    assert syntax_cost(files) == NO_COST
