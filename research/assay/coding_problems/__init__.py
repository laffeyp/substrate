# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The bank of coding problems the assay grades, with dev and held-out tests per problem."""

from research.assay.coding import CodingProblem
from research.assay.coding_problems.algorithms import algorithm_problems
from research.assay.coding_problems.lists import list_problems
from research.assay.coding_problems.numbers import number_problems
from research.assay.coding_problems.opening import opening_problems
from research.assay.coding_problems.parsing import parsing_problems
from research.assay.coding_problems.strings import string_problems


def coding_problem_bank() -> list[CodingProblem]:
    return [
        *opening_problems(),
        *number_problems(),
        *string_problems(),
        *list_problems(),
        *parsing_problems(),
        *algorithm_problems(),
    ]
