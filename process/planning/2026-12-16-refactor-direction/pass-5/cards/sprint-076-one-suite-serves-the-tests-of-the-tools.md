---
id: 076
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 076 — one suite serves the tests of the tools

## scope

`tests/support/tool_argument_suite.py` also gives the suite with the calculator, `every_tool`, and the folder of the recorded tables, `TABLE_FOLDER`. `tests/substrate_tools/test_tool_schemas.py` is the first to use them, and its names say the behavior they test.

## prerequisites

- 010, 061 (change the imports of both files)
- 070, 071 (the modules under test)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/support/tool_argument_suite.py`
- `tests/support/tool_schemas.py`
- `tests/substrate_tools/test_tool_schemas.py`
- `src/substrate/testing_support/tool_arguments.py`, `golden_tool_schema`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- `file_and_shell_tools`, `TASKS` and `OWNER` stay as they are.
- Every assertion of `test_tool_schemas.py` stays.

## artifact contract

### Files created

- none

### Files modified

- `tests/support/tool_argument_suite.py`
- `tests/substrate_tools/test_tool_schemas.py`

### Edits

**`tests/support/tool_argument_suite.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool suite, task table, owner and recorded tables the tests of the tools share."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any, Final

from substrate.utils import substrate_home
from substrate_tools.background_tasks import TaskTable
from substrate_tools.calculator import CALCULATOR
from substrate_tools.suite import file_and_shell_suite
from substrate_tools.tool import Tool
from tests.support.shell_exclusions import SHELL_EXCLUSIONS

TASKS: Final[TaskTable] = TaskTable(substrate_home() / "bash")
OWNER: Final[str] = "test:tool_args_433"
TABLE_FOLDER: Final[Path] = Path(__file__).resolve().parents[1] / "fixtures" / "tool_args"


def file_and_shell_tools(
    workspace: Path, *, wrap: dict[str, Callable[[Any], Any]] | None = None
) -> dict[str, Tool]:
    suite = file_and_shell_suite(
        workspace, owner=OWNER, tasks=TASKS, environment_exclusions=SHELL_EXCLUSIONS
    )
    for name, wrapper in (wrap or {}).items():
        suite[name] = suite[name]._replace(run=wrapper)
    return suite


def every_tool(workspace: Path) -> dict[str, Tool]:
    return {**CALCULATOR, **file_and_shell_tools(workspace)}
```

**`tests/substrate_tools/test_tool_schemas.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a model is shown the recorded schema of each tool, and what it must give."""

from __future__ import annotations

import json
from pathlib import Path

import msgspec
import pytest

from substrate.testing_support.tool_arguments import golden_tool_schema
from substrate_tools import tool_arguments
from substrate_tools.tool import Tool
from substrate_tools.tool_arguments import (
    arguments_schema,
    named_to_positional,
    ollama_tools,
    parse_tool_call,
    required_parameters,
    schema_for,
)
from tests.support.tool_argument_suite import every_tool
from tests.support.tool_schemas import GOLDEN_SCHEMAS

_GOLDEN = json.loads(GOLDEN_SCHEMAS.read_text())
_SUITE = every_tool(Path("."))


def test_no_schema_is_written_out_in_the_module() -> None:
    assert not [name for name in dir(tool_arguments) if name.endswith("_SCHEMAS")]


def test_the_library_holds_the_recorded_tools_in_their_order() -> None:
    assert list(_SUITE) == list(_GOLDEN)


@pytest.mark.parametrize("name", _GOLDEN)
def test_a_tools_schema_is_the_recorded_one_byte_for_byte(name: str) -> None:
    args_type = _SUITE[name].args_type
    assert args_type is not None
    golden = msgspec.json.encode(golden_tool_schema(GOLDEN_SCHEMAS, name))

    assert msgspec.json.encode(schema_for(name, _SUITE)) == golden
    assert msgspec.json.encode(arguments_schema(args_type)) == golden


def test_a_model_is_shown_every_tool_with_its_recorded_schema() -> None:
    shown = [tool["function"] for tool in ollama_tools(_SUITE)]

    assert [tool["name"] for tool in shown] == list(_GOLDEN)
    assert [msgspec.json.encode(tool["parameters"]) for tool in shown] == [
        msgspec.json.encode(schema) for schema in _GOLDEN.values()
    ]


@pytest.mark.parametrize("name", _GOLDEN)
def test_the_required_arguments_are_those_of_the_recorded_schema(name: str) -> None:
    assert required_parameters(name, _SUITE) == _GOLDEN[name].get("required", [])


def test_named_arguments_are_recorded_by_place_with_null_for_a_gap() -> None:
    function = {"name": "read_file", "arguments": {"path": "a", "limit": 3}}

    found = parse_tool_call({"tool_calls": [{"function": function}]}, _SUITE)

    assert found == ("tool", ("read_file", ["a", None, 3]))


def test_a_tool_without_args_type_shows_its_own_schema_and_none_without_one() -> None:
    own = {"type": "object", "properties": {"q": {"type": "string"}}, "required": ["q"]}
    suite = {
        "outside": Tool("outside", "o", True, lambda args, ctx=None: args, schema=own),
        "bare": Tool("bare", "b", True, lambda args, ctx=None: args),
    }

    assert schema_for("outside", suite) == own
    assert schema_for("bare", suite) is None
    assert schema_for("read_file", suite) is None
    assert [tool["function"]["name"] for tool in ollama_tools(suite)] == ["outside"]


def test_a_tool_that_takes_names_shows_its_own_schema_and_is_given_the_names() -> None:
    class Options(msgspec.Struct, frozen=True):
        model: str = "m"

    schema = {
        "type": "object",
        "properties": {"model": {"type": "string"}},
        "x-args-passthrough": True,
    }
    tool = Tool("p", "p", True, lambda args, ctx=None: args, schema=schema, args_type=Options)

    assert schema_for("p", {"p": tool}) is schema
    assert named_to_positional("p", {"model": "z"}, {"p": tool}) == [{"model": "z"}]
```

### Content assertions

- `sh -c '! grep -n "437" tests/substrate_tools/test_tool_schemas.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/support/tool_argument_suite.py tests/substrate_tools/test_tool_schemas.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_tools/test_tool_schemas.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/support/tool_argument_suite.py tests/substrate_tools/test_tool_schemas.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools` returns 0

## observation contract

None; the tests are the check.

## rules

- 12: the suite was built by hand, with its four arguments, in eight of the files of the folder; this module built it already.
- 21: each test checks one thing, and a schema that differs is named by its case.

## done criteria

`test_tool_schemas.py` builds no suite of its own.

## notes

Where the old tests are now: the one of the byte-identical schemas is `test_a_tools_schema_is_the_recorded_one_byte_for_byte` and `test_a_model_is_shown_every_tool_with_its_recorded_schema`; the one of the required parameters and the recorded list is the two that follow them.

`tests/support/` belongs to the group `example-topologies`, which then finds this file as the card leaves it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
