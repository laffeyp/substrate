---
id: 317
status: pending
phase: 1
pass_kind: docs
---

# Sprint 317 — finish the fetch, calculator and tool-schema tests

## scope

Finish `tests/agents/tools/test_fetch_and_calculator_arguments.py` and `tests/agents/tools/test_tool_schemas.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/agents/tools/test_fetch_and_calculator_arguments.py`
- `tests/agents/tools/test_tool_schemas.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test, import or assertion changes.
- Both files stay in their folder.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/tools/test_fetch_and_calculator_arguments.py`
- `tests/agents/tools/test_tool_schemas.py`

### Edits

**`tests/agents/tools/test_fetch_and_calculator_arguments.py`**, lines 3–8. Old:

```
"""Sprint 433: edit_file, write_file, bash, bash_output, bash_stop, bash_tasks, web_fetch, add and
mul read typed args Structs decoded from the UNCHANGED recorded positional list. For each, the
tables pin what the pre-seam list body produced: the recorded ToolCall.args, the ToolResult payload,
the error type and text; and arguments_schema(Struct) equals the tool's pre-437 schema literal entry
(tests/fixtures/tool_schemas_437.json). Bodies that write or start tasks run against a fresh fixture
per call and pin the resulting file tree as well as the return value."""
```

New:

```
"""Tests the recorded calls of web_fetch, add and mul, and the calculator schemas."""
```

**`tests/agents/tools/test_tool_schemas.py`**, lines 3–8. Old:

```
"""Sprint 437: the module-level tool schema literal is gone; `schema_for` returns
`arguments_schema(args_type)` for a migrated non-passthrough tool and the Tool's own `schema`
otherwise. The model-facing schema of the 15 built-in tools is the byte sequence the literal
held at sprint 436 (tests/fixtures/tool_schemas_437.json, captured from HEAD before the
literal was deleted), through `schema_for`, `ollama_tools` and
`required_parameters`; the recorded positional list and the passthrough path are unchanged."""
```

New:

```
"""Tests that schema_for, ollama_tools and required_parameters give the pinned tool schemas."""
```

### Content assertions

- `grep -qxF '"""Tests the recorded calls of web_fetch, add and mul, and the calculator schemas."""' tests/agents/tools/test_fetch_and_calculator_arguments.py`
- `grep -qxF '"""Tests that schema_for, ollama_tools and required_parameters give the pinned tool schemas."""' tests/agents/tools/test_tool_schemas.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/tools/test_fetch_and_calculator_arguments.py tests/agents/tools/test_tool_schemas.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/tools/test_fetch_and_calculator_arguments.py tests/agents/tools/test_tool_schemas.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/tools/test_fetch_and_calculator_arguments.py tests/agents/tools/test_tool_schemas.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/tools/test_fetch_and_calculator_arguments.py tests/agents/tools/test_tool_schemas.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/tools/test_fetch_and_calculator_arguments.py tests/agents/tools/test_tool_schemas.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

`mypy` covers only `src/substrate`, so it does not run here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
