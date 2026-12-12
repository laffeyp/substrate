# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Long TypeScript comments wrap; code and directives stay as they are."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[2] / "scripts"))
import wrap_comments  # noqa: E402

WORDS = " ".join(["word"] * 25)


def _comments(text: str) -> list[dict[str, object]]:
    """Stands in for the TypeScript reader, which needs substrate-ui's node_modules."""
    found: list[dict[str, object]] = []
    lines = text.split("\n")
    for match in re.finditer(r"/\*.*?\*/|//[^\n]*", text, flags=re.S):
        first = text.count("\n", 0, match.start())
        last = text.count("\n", 0, match.end())
        column = match.start() - (text.rfind("\n", 0, match.start()) + 1)
        end = match.end() - (text.rfind("\n", 0, match.end()) + 1)
        found.append(
            {
                "first": first + 1,
                "last": last + 1,
                "column": column,
                "block": match.group().startswith("/*"),
                "before": lines[first][:column].strip(),
                "after": lines[last][end:].strip(),
            }
        )
    return found


def _wrap(text: str) -> list[str]:
    return wrap_comments.wrap_typescript(text, _comments(text), lift=True).split("\n")


@pytest.mark.parametrize(
    ("comment", "second"),
    [
        (f"  // {WORDS}", "  // word"),
        (f"  /** {WORDS} */", "   * word"),
        (f"  // - {WORDS}", "  //   word"),
        (f"  {{/* {WORDS} */}}", "    * word"),
    ],
)
def test_a_long_comment_wraps_under_its_own_mark(comment: str, second: str) -> None:
    lines = _wrap(comment)
    assert all(len(line) <= 100 for line in lines)
    assert lines[1].startswith(second)


def test_a_long_comment_after_code_moves_above_it() -> None:
    lines = _wrap(f"  const value = 1; // {WORDS}")
    assert lines[-1] == "  const value = 1;"
    assert all(line.startswith("  // ") for line in lines[:-1])


def test_a_directive_stays_on_its_line() -> None:
    directive = f"// eslint-disable-next-line complexity -- {WORDS}"
    assert _wrap(directive) == [directive]
