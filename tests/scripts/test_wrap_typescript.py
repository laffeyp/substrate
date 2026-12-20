# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that long TypeScript comments wrap, and that code and directives stay as they are."""

import re

import pytest

from scripts.wrap_comments import Comment, own_line_comments, wrap_typescript

WORDS = " ".join(["word"] * 25)
AFTER_CODE = f"  const value = 1; // {WORDS}"


def _comments(text):
    lines = text.split("\n")
    found = []
    for match in re.finditer(r"/\*.*?\*/|//[^\n]*", text, flags=re.S):
        first = text.count("\n", 0, match.start())
        last = text.count("\n", 0, match.end())
        column = match.start() - (text.rfind("\n", 0, match.start()) + 1)
        end = match.end() - (text.rfind("\n", 0, match.end()) + 1)
        found.append(
            Comment(
                first=first + 1,
                last=last + 1,
                column=column,
                is_block=match.group().startswith("/*"),
                before=lines[first][:column].strip(),
                after=lines[last][end:].strip(),
            )
        )
    return found


def _wrap(text):
    return wrap_typescript(text, _comments(text)).split("\n")


@pytest.mark.parametrize(
    ("comment", "second"),
    [
        (f"  // {WORDS}", "  // word"),
        (f"  /** {WORDS} */", "   * word"),
        (f"  // - {WORDS}", "  //   word"),
        (f"  {{/* {WORDS} */}}", "    * word"),
    ],
)
def test_a_long_comment_wraps_under_its_own_mark(comment, second):
    lines = _wrap(comment)

    assert all(len(line) <= 100 for line in lines)
    assert lines[1].startswith(second)


def test_a_long_comment_after_code_moves_above_it():
    lines = _wrap(AFTER_CODE)

    assert lines[-1] == "  const value = 1;"
    assert all(line.startswith("  // ") for line in lines[:-1])


def test_a_comment_after_code_that_is_left_out_stays_where_it_is():
    chosen = own_line_comments(_comments(AFTER_CODE))

    assert wrap_typescript(AFTER_CODE, chosen) == AFTER_CODE


def test_a_directive_stays_on_its_line():
    directive = f"// eslint-disable-next-line complexity -- {WORDS}"

    assert _wrap(directive) == [directive]
