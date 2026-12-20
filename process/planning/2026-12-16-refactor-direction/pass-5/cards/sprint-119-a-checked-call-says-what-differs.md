---
id: 119
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 119 — a checked tool call says what differs

## scope

`src/substrate_testing/tool_arguments.py` replaces texts in a value in one function, gives each helper a type, and raises an `AssertionError` that shows both sides where a bare `assert` showed the tool's name. `tests/substrate_testing/test_tool_arguments.py` tests the helpers.

## prerequisites

- 112 (moves the module)
- 064, 070 (type the parts it calls)
- 076–080, 083–085 (the tests that use it)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_testing/tool_arguments.py`, as card 112 leaves it
- `src/substrate_tools/tool.py`, as card 064 leaves it
- `src/substrate_tools/tool_arguments.py`, as card 070 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The nine functions keep their names and the order of their parameters, and give the same values.
- `observe` calls a tool with one argument when it is given no context, and with two when it is.
- Everything that failed an assertion still does.

## artifact contract

### Files created

- `tests/substrate_testing/test_tool_arguments.py`

### Files modified

- `src/substrate_testing/tool_arguments.py`

### Edits

**`tool_arguments.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Helpers that check a tool's typed arguments: schema, decoding, recorded form and outcome."""

from __future__ import annotations

import json
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any, cast

import msgspec
from msgspec import Struct

from substrate_tools.tool import Tool, ToolContext
from substrate_tools.tool_arguments import (
    ARGUMENT_ERROR_KEY,
    arguments_schema,
    decode_arguments,
    ollama_tools,
    parse_tool_call,
)

_ROOT = "<root>"


def _with_texts(value: object, replace: Callable[[str], str]) -> object:
    if isinstance(value, str):
        return replace(value)
    if isinstance(value, list):
        return [_with_texts(item, replace) for item in value]
    if isinstance(value, tuple):
        return tuple(_with_texts(item, replace) for item in value)
    if isinstance(value, dict):
        return {
            _with_texts(key, replace): _with_texts(item, replace) for key, item in value.items()
        }
    return value


def at_root[T](value: T, root: Path) -> T:
    return cast(T, _with_texts(value, lambda text: text.replace(_ROOT, str(root))))


def mask_root[T](value: T, root: Path) -> T:
    def masked(text: str) -> str:
        return text.replace(str(root.resolve()), _ROOT).replace(str(root), _ROOT)

    return cast(T, _with_texts(value, masked))


def golden_tool_schema(fixture: Path, name: str) -> dict[str, Any]:
    schemas: dict[str, dict[str, Any]] = json.loads(fixture.read_text(encoding="utf-8"))
    return schemas[name]


def positional[A: Struct](struct: type[A], given: Sequence[object]) -> A:
    stub = Tool(struct.__name__, "", False, lambda arguments, context: arguments, args_type=struct)
    return cast(A, decode_arguments(stub, list(given)))


def run_decoded(tool: Tool, given: list[Any], context: ToolContext | None = None) -> object:
    return tool.run(decode_arguments(tool, given), context)


def cancel_ctx(hooks: list[Callable[[], None]]) -> ToolContext:
    def report_to_nobody(chunk: str, *, offset: int, eof: bool) -> None:
        return None

    return ToolContext(
        runtime=None,
        record_root=None,
        call_id="c0",
        report_progress=report_to_nobody,
        on_cancel=hooks.append,
    )


def outcome[A](run: Callable[[A], object], given: A) -> tuple[str, str]:
    try:
        return "ok", msgspec.json.encode(run(given)).decode()
    except Exception as error:  # noqa: BLE001 - the loop records str(e); compare the type and text
        return type(error).__name__, str(error)


def _expect(found: object, expected: object, what: str) -> None:
    if found != expected:
        raise AssertionError(f"{what}: found {found!r}, expected {expected!r}")


def _struct_of(suite: dict[str, Tool], name: str) -> type[Struct]:
    struct = suite[name].args_type
    if struct is None:
        raise AssertionError(f"{name} takes no Struct")
    return struct


def assert_schema_matches_literal(fixture: Path, suite: dict[str, Tool], name: str) -> None:
    derived = arguments_schema(_struct_of(suite, name))
    golden = golden_tool_schema(fixture, name)
    _expect(derived, golden, f"the schema of {name}")
    _expect(list(derived["properties"]), list(golden["properties"]), f"the order of {name}")
    written = msgspec.json.encode(derived).decode()
    unwanted = [word for word in ("$ref", "$defs", "title") if word in written]
    _expect(unwanted, [], f"words that stay out of the schema of {name}")
    shown = {tool["function"]["name"]: tool["function"] for tool in ollama_tools(suite)}
    _expect(
        msgspec.json.encode(shown[name]["parameters"]),
        msgspec.json.encode(golden),
        f"the schema of {name} a model is shown",
    )


def observe(
    suite: dict[str, Tool], name: str, named: dict[str, Any], context: ToolContext | None = None
) -> tuple[list[Any], tuple[str, Any] | None]:
    _struct_of(suite, name)
    kind, call = parse_tool_call(
        {"tool_calls": [{"function": {"name": name, "arguments": named}}]}, suite
    )
    _expect(kind, "tool", f"the answer to a call of {name}")
    called, given = call
    _expect(called, name, "the tool called")
    if _is_refused(given):
        _expect(decode_arguments(suite[name], list(given)), given, f"the refusal of {name}")
        return list(given), None
    recorded = msgspec.json.encode(given)
    result = _run(suite[name], given, context)
    _expect(msgspec.json.encode(given), recorded, f"the arguments of {name} after its run")
    return list(given), result


def _is_refused(given: list[Any]) -> bool:
    return len(given) == 1 and isinstance(given[0], dict) and ARGUMENT_ERROR_KEY in given[0]


def _run(tool: Tool, given: list[Any], context: ToolContext | None) -> tuple[str, Any]:
    run = cast(Callable[..., object], tool.run)
    contexts = () if context is None else (context,)
    kind, text = outcome(
        lambda arguments: run(decode_arguments(tool, arguments), *contexts), list(given)
    )
    return (kind, json.loads(text)) if kind == "ok" else (kind, text)
```

**`tests/substrate_testing/test_tool_arguments.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the helpers that check a tool's arguments, on the calculator and on a tool that errs."""

import json

import pytest
from msgspec import Struct

from substrate_testing.tool_arguments import (
    assert_schema_matches_literal,
    at_root,
    cancel_ctx,
    mask_root,
    observe,
    outcome,
    positional,
    run_decoded,
)
from substrate_tools.calculator import CALCULATOR, Add
from substrate_tools.tool import Tool
from substrate_tools.tool_arguments import arguments_schema


class Names(Struct, frozen=True):
    names: list[str]


def _suite(run):
    return {"probe": Tool("probe", "probe(names)", False, run, args_type=Names)}


def _golden(folder, schema):
    fixture = folder / "schemas.json"
    fixture.write_text(json.dumps({"add": schema}), encoding="utf-8")
    return fixture


def test_the_root_is_put_into_a_value_and_taken_out_of_it(tmp_path):
    recorded = {"<root>/a": ["<root>", ("<root>/b", 3, None)]}

    placed = at_root(recorded, tmp_path)

    assert placed == {f"{tmp_path}/a": [str(tmp_path), (f"{tmp_path}/b", 3, None)]}
    assert mask_root(placed, tmp_path) == recorded


def test_arguments_by_place_make_the_struct_of_the_tool():
    assert positional(Add, [2, 3]) == Add(2, 3)


def test_a_decoded_call_gives_the_answer_of_the_tool():
    assert run_decoded(CALCULATOR["add"], [2, 3]) == 5


def test_an_outcome_is_the_answer_or_the_error():
    assert outcome(lambda number: number + 1, 2) == ("ok", "3")
    assert outcome(int, "x")[0] == "ValueError"


def test_an_observed_call_gives_its_arguments_and_its_answer():
    assert observe(CALCULATOR, "add", {"a": 2, "b": 3}) == ([2, 3], ("ok", 5))


def test_an_observed_call_with_an_unknown_argument_is_refused_before_it_runs():
    (refusal,), result = observe(CALCULATOR, "add", {"a": 2, "c": 3})

    assert list(refusal.values()) == ["add: unknown argument(s) ['c']; it takes a, b"]
    assert result is None


def test_a_context_reaches_the_tool():
    suite = _suite(lambda arguments, context: context.call_id)

    assert observe(suite, "probe", {"names": []}, cancel_ctx([])) == ([[]], ("ok", "c0"))


def test_a_tool_that_changes_its_arguments_is_caught():
    suite = _suite(lambda arguments: arguments.names.append("late"))

    with pytest.raises(AssertionError, match="the arguments of probe after its run"):
        observe(suite, "probe", {"names": ["early"]})


def test_a_schema_that_is_the_recorded_one_passes(tmp_path):
    assert_schema_matches_literal(_golden(tmp_path, arguments_schema(Add)), CALCULATOR, "add")


def test_a_schema_that_differs_is_shown_beside_the_recorded_one(tmp_path):
    fixture = _golden(tmp_path, {"type": "object", "properties": {}})

    with pytest.raises(AssertionError, match=r"the schema of add: found \{.*\}, expected \{"):
        assert_schema_matches_literal(fixture, CALCULATOR, "add")


def test_a_tool_without_a_struct_is_named(tmp_path):
    suite = {"bare": Tool("bare", "bare()", False, lambda arguments, context: arguments)}

    with pytest.raises(AssertionError, match="bare takes no Struct"):
        observe(suite, "bare", {})
```

### Content assertions

- `sh -c '! grep -nE "^ *assert " src/substrate_testing/tool_arguments.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_testing/tool_arguments.py tests/substrate_testing/test_tool_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,PT011 src/substrate_testing/tool_arguments.py tests/substrate_testing/test_tool_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select S101 src/substrate_testing/tool_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_testing/tool_arguments.py tests/substrate_testing/test_tool_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_testing` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_testing/test_tool_arguments.py tests/substrate_tools tests/topologies/tool_loop/test_tool_loop.py tests/test_structure.py` returns 0

## observation contract

None; the tests are the check. `tests/substrate_tools/` runs every recorded call through `observe`.

## rules

- 12: the two walks through a value were one walk written twice.
- 14: `observe` parses, refuses or runs; the run and the question of a refusal have their own functions.
- 16: `positional` gives the Struct it is asked for, and the root helpers give back the type they are given.
- 19: a helper that is installed fails by raising. A bare `assert` goes when Python runs with `-O`.

## done criteria

A check that fails says what it found and what it expected.

## notes

`cancel_ctx` keeps its name, because 071 to 085 and substrate-ui call it. The parameters that were `args_type`, `args`, `ctx` and `fn` are given by place in every call of both repositories.

`observe` still refuses a call whose kind is not `tool` before it takes the call apart, where the old one took it apart first.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module and its test, one concept.
