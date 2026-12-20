---
id: 070
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 070 — the JSON reader finds a call in a model's text

## scope

In `src/substrate_tools/tool_arguments.py` `json.JSONDecoder.raw_decode` reads the first object of a text, in place of a count of braces. Whether a tool takes its arguments by name is asked in one function, and `decode_arguments` says what it gives.

## prerequisites

- 061 (moves the module)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_tools/tool_arguments.py`
- `tests/substrate_tools/test_argument_decode.py`
- `tests/substrate_tools/test_tool_schemas.py`
- `tests/topologies/tool_loop/test_parse_tool_call.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The nine public names and their parameters stay.
- Each text gives the call or the answer it gives today, and each schema is written byte for byte as today.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_tools/tool_arguments.py`

### Edits

Line numbers are those of the file at `de6c351f`; card 061 changes only the name of the package.

Lines 18–33. Old:

```python
def describe_suite(suite: dict[str, Tool]) -> str:
    return "\n".join(f"  {t.describe}" for t in suite.values())


def arguments_schema(args_type: type[Struct]) -> dict[str, Any]:
    root = msgspec.json.schema(args_type)
    schema = dict(root["$defs"][root["$ref"].rsplit("/", 1)[-1]])
    schema.pop("title", None)
    schema.pop("description", None)
    if not schema.get("required"):
        schema.pop("required", None)
    schema["properties"] = {
        k: {pk: pv for pk, pv in v.items() if pk not in ("title", "default")}
        for k, v in schema.get("properties", {}).items()
    }
    return schema
```

New:

```python
def describe_suite(suite: dict[str, Tool]) -> str:
    return "\n".join(f"  {tool.describe}" for tool in suite.values())


def arguments_schema(args_type: type[Struct]) -> dict[str, Any]:
    root = msgspec.json.schema(args_type)
    schema = dict(root["$defs"][root["$ref"].rsplit("/", 1)[-1]])
    schema.pop("title", None)
    schema.pop("description", None)
    if not schema.get("required"):
        schema.pop("required", None)
    schema["properties"] = {
        name: {key: value for key, value in field.items() if key not in ("title", "default")}
        for name, field in schema.get("properties", {}).items()
    }
    return schema


def _takes_names(schema: dict[str, Any] | None) -> bool:
    return bool((schema or {}).get("x-args-passthrough"))
```

Lines 36–112, from `def decode_arguments` to the end of `_loads_obj`. New:

```python
def decode_arguments(tool: Tool, args: list[Any]) -> Struct | list[Any]:
    args_type = tool.args_type
    if args_type is None:
        return args
    if len(args) == 1 and isinstance(args[0], dict):
        if ARGUMENT_ERROR_KEY in args[0]:
            return args
        if _takes_names(tool.schema):
            return msgspec.convert(args[0], args_type)
    fields = args_type.__struct_fields__
    required = len(fields) - len(args_type.__struct_defaults__)
    given = zip(fields, args, strict=False)
    return args_type(
        **{
            name: value
            for place, (name, value) in enumerate(given)
            if value is not None or place < required
        }
    )


def schema_for(name: str, suite: dict[str, Tool] | None = None) -> dict[str, Any] | None:
    tool = (suite or {}).get(name)
    if tool is None:
        return None
    if tool.args_type is None or _takes_names(tool.schema):
        return tool.schema
    return arguments_schema(tool.args_type)


def ollama_tools(suite: dict[str, Tool]) -> list[dict[str, Any]]:
    described = ((tool, schema_for(tool.name, suite)) for tool in suite.values())
    return [
        {
            "type": "function",
            "function": {"name": tool.name, "description": tool.describe, "parameters": schema},
        }
        for tool, schema in described
        if schema is not None
    ]


def _first_object(text: str) -> dict[str, Any] | None:
    start = text.find("{")
    if start == -1:
        return None
    try:
        found: dict[str, Any] = json.JSONDecoder().raw_decode(text, start)[0]
    except ValueError:
        return None
    return found
```

Lines 115–156, from `def required_parameters` to the end. New:

```python
def required_parameters(name: str, suite: dict[str, Tool] | None = None) -> list[str]:
    schema = schema_for(name, suite) or {}
    if _takes_names(schema):
        return ["<args>"] if schema.get("required") else []
    return list(schema.get("required", []))


def named_to_positional(
    name: str, args: dict[str, Any], suite: dict[str, Tool] | None = None
) -> list[Any]:
    schema = schema_for(name, suite) or {}
    if _takes_names(schema):
        return [dict(args)]
    parameters = list(schema.get("properties", {}))
    unknown = sorted(given for given in args if given not in parameters)
    if parameters and unknown:
        message = f"{name}: unknown argument(s) {unknown}; it takes {', '.join(parameters)}"
        return [{ARGUMENT_ERROR_KEY: message}]
    last = max((i for i, parameter in enumerate(parameters) if parameter in args), default=-1)
    return [args.get(parameter) for parameter in parameters[: last + 1]]


def parse_tool_call(message: dict[str, Any], suite: dict[str, Tool]) -> tuple[str, Any]:
    for call in message.get("tool_calls") or []:
        function = call.get("function", {})
        name = str(function.get("name", ""))
        args = function.get("arguments", {})
        if isinstance(args, str):
            args = _first_object(args)
        if name in suite and isinstance(args, dict):
            return "tool", (name, named_to_positional(name, args, suite))
    content = str(message.get("content", "")).strip()
    written = _first_object(content) or {}
    name, args = str(written.get("name", "")), written.get("arguments")
    if name in suite and isinstance(args, dict):
        return "tool", (name, named_to_positional(name, args, suite))
    return "answer", content
```

### Content assertions

- `sh -c 'test "$(grep -c "x-args-passthrough" src/substrate_tools/tool_arguments.py)" -eq 1'`
- `sh -c '! grep -nE "type: ignore|depth" src/substrate_tools/tool_arguments.py'`
- A call is found in the texts a model writes around it, and a broken one is not:

```
uv run --locked --extra dev --python 3.12 python -c '
from substrate_tools.calculator import CALCULATOR
from substrate_tools.tool_arguments import parse_tool_call
call = "{\"name\": \"add\", \"arguments\": {\"a\": 1, \"b\": 2}}"
told = ("tool", ("add", [1, 2]))
for text in (call, f"I will add. {call} Then I stop }}", f"```json\n{call}\n```"):
    assert parse_tool_call({"content": text}, CALCULATOR) == told, text
for text in (call[:-1], "{not json} " + call, "[1, 2]", "no call"):
    assert parse_tool_call({"content": text}, CALCULATOR) == ("answer", text), text
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_tools/tool_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904 src/substrate_tools/tool_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_tools/tool_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools tests/topologies/tool_loop tests/scripts/test_run_tool_agent.py tests/test_structure.py` returns 0

## observation contract

None; the recorded tables and the pinned schemas are the check.

## rules

- 12: the standard library reads the first JSON value of a text. The old function found its end by counting braces outside strings, and then let `json` read it; both end at the brace that closes the first one.
- 14: `schema_for` returns at the first case that settles it, and the `type: ignore` it needed goes.

## done criteria

The module reads JSON in one place, with the JSON reader.

## notes

`parse_tool_call` gives a word and what it found, and its readers are the model step of the tool loop, the session and the tests of both repositories. It keeps that form: those files are other groups', and the form gives it no new one.

`(suite or {}).get(name)` gives `None` for no suite, for an empty one and for a name that is not in it, as the two tests of the old function did.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
