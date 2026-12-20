# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The usual cost of a program: the number of nodes in the syntax trees of its Python files."""

from __future__ import annotations

import ast
from collections.abc import Mapping

NO_COST = 10**9


def syntax_cost(files: Mapping[str, str]) -> int:
    try:
        trees = [ast.parse(text) for path, text in files.items() if path.endswith(".py")]
    except SyntaxError:
        return NO_COST
    return sum(1 for tree in trees for _ in ast.walk(tree)) or NO_COST
