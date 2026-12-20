# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that an edit of a text that stands twice is refused, unless all of them are asked for."""

import pytest

from substrate_tools.tool_arguments import decode_arguments
from tests.support.tool_argument_suite import file_and_shell_tools


@pytest.fixture
def edit(tmp_path):
    tool = file_and_shell_tools(tmp_path)["edit_file"]
    return lambda *arguments: tool.run(decode_arguments(tool, list(arguments)))


@pytest.fixture
def code(tmp_path):
    file = tmp_path / "code.py"
    file.write_text("old = 1\nold = old + old\n", encoding="utf-8")
    return file


@pytest.mark.parametrize(
    "flag", [[], *([word] for word in ("false", "False", "0", "no", "", "off"))]
)
def test_a_text_that_stands_twice_is_not_replaced(edit, code, flag):
    with pytest.raises(ValueError, match="not unique"):
        edit(str(code), "old", "new", *flag)

    assert code.read_text(encoding="utf-8") == "old = 1\nold = old + old\n"


@pytest.mark.parametrize("flag", [True, "true"])
def test_every_one_is_replaced_when_that_is_asked(edit, code, flag):
    assert edit(str(code), "old", "new", flag) == f"edited {code} (4 replacements)"
    assert code.read_text(encoding="utf-8") == "new = 1\nnew = new + new\n"
