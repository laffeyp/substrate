# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Each import of this package that a guide's Python block shows resolves, so a reader who copies
the block does not meet a module that has gone."""

from __future__ import annotations

import ast
import importlib
import re
from pathlib import Path

import pytest

DOCS = Path(__file__).resolve().parents[2] / "docs"
GUIDES = ("tutorial.md", "adding-a-topology.md", "tool-loop/tool-loop-agent.md")
PYTHON_BLOCK = re.compile(r"^```python\n(.*?)^```", re.M | re.S)


def imports_of(guide: str) -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    for block in PYTHON_BLOCK.findall((DOCS / guide).read_text(encoding="utf-8")):
        for node in ast.walk(ast.parse(block)):
            if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("substrate"):
                found.extend((str(node.module), alias.name) for alias in node.names)
    return found


@pytest.mark.parametrize("guide", GUIDES)
def test_every_import_a_guide_shows_resolves(guide: str) -> None:
    names = imports_of(guide)
    assert names
    missing = [
        f"{module}.{name}"
        for module, name in names
        if not hasattr(importlib.import_module(module), name)
    ]
    assert missing == []
