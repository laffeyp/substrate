---
id: 071
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 071 — a suite's keys are its tools' names

## scope

`file_and_shell_suite` in `src/substrate_tools/suite.py` and `CALCULATOR` in `src/substrate_tools/calculator.py` take each key from the tool it stands for, so a tool's name is written once.

## prerequisites

- 061 (moves both modules)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_tools/suite.py`
- `src/substrate_tools/calculator.py`
- `src/substrate_tools/tool.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Both suites hold the same tools, with the same descriptions, in the same order.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_tools/suite.py`
- `src/substrate_tools/calculator.py`

### Edits

Line numbers are those of the files at `de6c351f`; card 061 changes only the name of the package.

**`suite.py`**, line 62. Old:

```python
    return {
```

New:

```python
    tools = (
```

**`suite.py`**, the first line of each of the thirteen entries, 63, 70, 77, 84, 91, 98, 105, 112, 123, 131, 141, 149 and 156. Old, with the name of that entry in the place of `TOOL_NAME_READ_FILE`:

```python
        TOOL_NAME_READ_FILE: Tool(
```

New, in all thirteen:

```python
        Tool(
```

The line below it, which names the tool, stays.

**`suite.py`**, line 163, the last of the file. Old:

```python
    }
```

New:

```python
    )
    return {tool.name: tool for tool in tools}
```

**`calculator.py`**, lines 35–38. Old:

```python
CALCULATOR: dict[str, Tool] = {
    "add": Tool(TOOL_NAME_ADD, "add(a, b) -> a+b", True, _add, args_type=Add),
    "mul": Tool(TOOL_NAME_MUL, "mul(a, b) -> a*b", True, _mul, args_type=Mul),
}
```

New:

```python
CALCULATOR: dict[str, Tool] = {
    tool.name: tool
    for tool in (
        Tool(TOOL_NAME_ADD, "add(a, b) -> a+b", True, _add, args_type=Add),
        Tool(TOOL_NAME_MUL, "mul(a, b) -> a*b", True, _mul, args_type=Mul),
    )
}
```

### Content assertions

- `sh -c '! grep -n ": Tool($" src/substrate_tools/suite.py'`
- `sh -c 'test "$(grep -c "^        Tool($" src/substrate_tools/suite.py)" -eq 13'`
- `uv run --locked --extra dev --python 3.12 python -c 'from substrate_tools.calculator import CALCULATOR; assert list(CALCULATOR) == ["add", "mul"]'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_tools/suite.py src/substrate_tools/calculator.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806 src/substrate_tools/suite.py src/substrate_tools/calculator.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_tools/suite.py src/substrate_tools/calculator.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_tools` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools tests/examples/tool_loop tests/test_structure.py` returns 0

## observation contract

None; `test_tool_schemas.py` compares the names and their order with the recorded file.

## rules

- 16: the key is worked out from the tool.

## done criteria

No tool's name is written twice in either module.

## notes

`_add` and `_mul` call `int` on what they are given, because a model may send `"7"` or `2.9`; the recorded tables have both.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
