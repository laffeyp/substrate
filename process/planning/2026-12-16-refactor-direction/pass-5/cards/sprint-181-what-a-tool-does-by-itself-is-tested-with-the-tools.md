---
id: 181
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 181 — what a tool does by itself is tested with the tools

## scope

The tests in the tool loop's folder that run no loop go to `tests/substrate_tools/`: how a model's call is read, what `edit_file` replaces, how many files `glob` lists, and what a tool does with the context of its call.

## prerequisites

- 178 (moves the tests)
- 1142 (takes the model's step out of `test_tool_loop.py`)
- 070, 076, 084 (the parser, the shared suite, and the tests of the file tools)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/example_topologies/tool_loop/test_parse_tool_call.py`, `test_tool_loop.py`, `test_tool_context.py`, `test_tool_output_caps.py` and `test_tool_progress.py`
- `tests/support/tool_argument_suite.py`, as card 076 leaves it
- `tests/substrate_tools/test_walking_tools_bounded.py`, as card 084 leaves it
- `src/substrate_tools/shell_tool.py`, `file_tools.py` and `tool_arguments.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of the tests that move is still made.

## artifact contract

### Files created

- `tests/substrate_tools/test_parse_tool_call.py`, by `git mv`
- `tests/substrate_tools/test_edit_file.py`
- `tests/substrate_tools/test_tool_context.py`

### Files modified

- `tests/example_topologies/tool_loop/test_tool_loop.py`, `test_tool_context.py`, `test_tool_output_caps.py` and `test_tool_progress.py`, one or two tests go from each

### Edits

```
git mv tests/example_topologies/tool_loop/test_parse_tool_call.py tests/substrate_tools/test_parse_tool_call.py
```

**`tests/substrate_tools/test_parse_tool_call.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a tool call is read from a model's message, native or written as JSON in its text."""

from pathlib import Path

import pytest

from substrate_tools.tool_arguments import parse_tool_call
from tests.support.tool_argument_suite import file_and_shell_tools

_SUITE = file_and_shell_tools(Path("."))


def _native(tool, **arguments):
    return {"content": "", "tool_calls": [{"function": {"name": tool, "arguments": arguments}}]}


def _text(content):
    return {"content": content, "tool_calls": None}


@pytest.mark.parametrize(
    ("message", "call"),
    [
        (
            _native("write_file", path="/tmp/hi.txt", text="hello world"),
            ("write_file", ["/tmp/hi.txt", "hello world"]),
        ),
        (
            _native("edit_file", path="f.py", search="a", replace="b"),
            ("edit_file", ["f.py", "a", "b"]),
        ),
        (
            _text(
                '{\n  "name": "write_file",\n  "arguments": {\n    "path": "/tmp/hi.txt",\n'
                '    "text": "hello world"\n  }\n}'
            ),
            ("write_file", ["/tmp/hi.txt", "hello world"]),
        ),
        (
            _text('```json\n{"name": "list_dir", "arguments": {"path": "/etc"}}\n```'),
            ("list_dir", ["/etc"]),
        ),
        (
            _text(
                '{"name": "write_file", "arguments": {"path": "g.py", "text": "x"}}\n'
                '{"name": "grep", "arguments": {"regex": "x", "path": "g.py"}}'
            ),
            ("write_file", ["g.py", "x"]),
        ),
    ],
    ids=["native", "another native", "JSON", "JSON in a fence", "the first of two"],
)
def test_a_call_is_read_however_the_model_writes_it(message, call):
    assert parse_tool_call(message, _SUITE) == ("tool", call)


@pytest.mark.parametrize(
    "text", ["The result is 20.", '{"name": "rm_rf", "arguments": {"path": "/"}}']
)
def test_a_text_that_calls_no_tool_of_the_suite_is_an_answer(text):
    assert parse_tool_call(_text(text), _SUITE) == ("answer", text)
```

**`tests/substrate_tools/test_edit_file.py`**, new:

```python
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
```

**`tests/substrate_tools/test_tool_context.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests a tool that is run without a context, and one whose context cannot pass its output on."""

from substrate_tools.calculator import CALCULATOR
from substrate_tools.shell_tool import Bash, bash
from substrate_tools.tool import ToolContext
from substrate_tools.tool_arguments import decode_arguments
from tests.support.tool_argument_suite import OWNER, TASKS


def test_a_tool_runs_with_no_context():
    add = CALCULATOR["add"]

    assert add.run(decode_arguments(add, [2, 3])) == 5
    assert add.run(decode_arguments(add, [2, 3]), None) == 5


def test_a_report_that_fails_ends_the_reports_and_not_the_command(tmp_path):
    reported = []

    def fail(chunk, *, offset, eof):
        reported.append((chunk, offset, eof))
        raise RuntimeError("nobody listens")

    context = ToolContext(
        runtime=None,
        record_root=None,
        call_id="c0",
        report_progress=fail,
        on_cancel=lambda hook: None,
    )

    answer = bash(tmp_path, OWNER, TASKS, Bash(cmd="echo a; echo b; echo c"), context)

    assert (answer["stdout"], answer["exit"]) == ("a\nb\nc\n", 0)
    assert reported == [("a\n", 0, False)]


def test_a_command_runs_with_no_context(tmp_path):
    answer = bash(tmp_path, OWNER, TASKS, Bash(cmd="echo a; echo b; echo c"))

    assert answer["stdout"] == "a\nb\nc\n"
```

What goes from the loop's folder:

- **`test_tool_loop.py`**: `test_edit_file_replace_all_is_the_explicit_opt_out_for_renames` and `test_edit_file_stringified_false_does_not_enable_replace_all`
- **`test_tool_context.py`**: `test_run_without_ctx_is_unchanged`
- **`test_tool_output_caps.py`**: `test_glob_caps_and_reports_a_huge_match`
- **`test_tool_progress.py`**: `test_broken_report_progress_silences_the_rest_of_the_run_and_keeps_the_result`, whose `TaskTable` and `substrate_home` the rest of the file still uses

The format:

```
uv run --locked --extra dev --python 3.12 ruff format tests/substrate_tools tests/example_topologies/tool_loop
```

### Content assertions

- `sh -c '! grep -rnE "def test_(edit_file_(replace_all_is_the_explicit_opt_out_for_renames|stringified_false_does_not_enable_replace_all)|glob_caps|parse_tool_call|run_without|broken)" tests/example_topologies/tool_loop'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_tools tests/example_topologies/tool_loop` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,RUF006,PT011 tests/substrate_tools/test_parse_tool_call.py tests/substrate_tools/test_edit_file.py tests/substrate_tools/test_tool_context.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_tools tests/example_topologies/tool_loop` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel" tests/substrate_tools tests/example_topologies/tool_loop tests/test_structure.py` returns 0

## observation contract

None; the tests are the check. Each runs the real tool on real files or a real command.

## rules

- 10: a test stands in the folder of what it tests.
- 12: `file_and_shell_tools`, `OWNER` and `TASKS` are the suite the tests of the tools share.
- 21: one case, one name, where one test asked seven things of the parser.

## done criteria

Every test left in the loop's folder runs the loop, a step of it or its command.

## notes

E5 correction, 2026-12-20: the first content check matched the retained loop integration `test_edit_file_rejects_ambiguous_match_instead_of_mis_splicing`. The absence check now names only the two edit-file tests moved by this card. The retained integration remains for 182. The corrected check was run on the pre-card tree and failed there, finding the old tests.

Where the old tests are now. The seven messages of `test_parse_tool_call_handles_native_toolcalls_and_json_in_content` are the seven cases of the two new ones. The glob over 250 files is `test_a_glob_over_more_files_than_the_cap_stops_at_the_cap`, which card 084 writes: the cap, and the line that says there are more.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Tests moved to the folder of what they test, one concept.
