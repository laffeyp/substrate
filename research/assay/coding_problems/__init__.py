# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A curated, PRE-REGISTERED bank of firewalled coding problems — breadth for the coding claims.

Each problem carries DEV tests (the agent's gate) and HELD-OUT tests (the oracle's grade) on DISJOINT
inputs, so a candidate overfit to the dev inputs fails the held-out grade (the firewall). The set spans
string ops, parsing, search, and small algorithms — enough breadth that "orchestration reaches the
strong model" is a claim about coding, not about one lucky task. The bank is committed (git-timestamped
= the pre-registration); `tests/test_coding_problems.py` verifies every problem is solvable and the
firewall is fair by running a reference solution through both gates.
"""

from research.assay.coding import CodingProblem
from research.assay.coding_problems.algorithms import algorithm_problems
from research.assay.coding_problems.lists import list_problems
from research.assay.coding_problems.numbers import number_problems
from research.assay.coding_problems.opening import opening_problems
from research.assay.coding_problems.parsing import parsing_problems
from research.assay.coding_problems.strings import string_problems


def coding_problem_bank() -> list[CodingProblem]:
    """The frozen problem set (pre-registered). Disjoint dev/held-out tests per problem."""
    return [
        *opening_problems(),
        *number_problems(),
        *string_problems(),
        *list_problems(),
        *parsing_problems(),
        *algorithm_problems(),
    ]
