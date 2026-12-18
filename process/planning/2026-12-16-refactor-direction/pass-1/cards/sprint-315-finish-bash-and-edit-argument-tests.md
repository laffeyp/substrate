---
id: 315
status: pending
phase: 1
pass_kind: docs
---

# Sprint 315 — finish the bash, edit and write argument tests

## scope

Finish `tests/agents/tools/test_bash_arguments.py` and `tests/agents/tools/test_edit_and_write_arguments.py`: the docstring of each, the same text in both files, becomes one plain sentence that says what that module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/agents/tools/test_bash_arguments.py`
- `tests/agents/tools/test_edit_and_write_arguments.py`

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

- `tests/agents/tools/test_bash_arguments.py`
- `tests/agents/tools/test_edit_and_write_arguments.py`

### Edits

**`tests/agents/tools/test_bash_arguments.py`**, lines 3–8. Old:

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
"""Tests the recorded arguments and results of bash, bash_output, bash_stop and bash_tasks."""
```

**`tests/agents/tools/test_edit_and_write_arguments.py`**, lines 3–8. Old:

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
"""Tests the recorded arguments, results and file trees of edit_file and write_file."""
```

### Content assertions

- `grep -qxF '"""Tests the recorded arguments and results of bash, bash_output, bash_stop and bash_tasks."""' tests/agents/tools/test_bash_arguments.py`
- `grep -qxF '"""Tests the recorded arguments, results and file trees of edit_file and write_file."""' tests/agents/tools/test_edit_and_write_arguments.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/tools/test_bash_arguments.py tests/agents/tools/test_edit_and_write_arguments.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/tools/test_bash_arguments.py tests/agents/tools/test_edit_and_write_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/tools/test_bash_arguments.py tests/agents/tools/test_edit_and_write_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/tools/test_bash_arguments.py tests/agents/tools/test_edit_and_write_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/tools/test_bash_arguments.py tests/agents/tools/test_edit_and_write_arguments.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

`mypy` covers only `src/substrate`, so it does not run here. Both files find `tests/fixtures/tool_args` through `parents[2]`; neither moves in this card, so those lines stay.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
