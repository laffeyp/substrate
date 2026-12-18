---
id: 313
status: pending
phase: 1
pass_kind: docs
---

# Sprint 313 — finish the argument-decode and read-tool tests

## scope

Finish `tests/agents/tools/test_argument_decode.py` and `tests/agents/tools/test_read_tool_arguments.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/agents/tools/test_argument_decode.py`
- `tests/agents/tools/test_read_tool_arguments.py`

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

- `tests/agents/tools/test_argument_decode.py`
- `tests/agents/tools/test_read_tool_arguments.py`

### Edits

**`tests/agents/tools/test_argument_decode.py`**, lines 3–5. Old:

```
"""Sprint 431: the Tool[Args] decode seam. read_file reads a ReadFile Struct decoded from the
UNCHANGED recorded positional list; the recorded ToolCall.args, the ToolResult bytes, the error
text and the model-facing schema are identical to the pre-seam list-taking body."""
```

New:

```
"""Tests that each tool decodes its recorded positional arguments into its argument Struct."""
```

**`tests/agents/tools/test_read_tool_arguments.py`**, lines 3–6. Old:

```
"""Sprint 432: read_image, fetch_url_image, list_dir, glob and grep read typed args Structs decoded
from the UNCHANGED recorded positional list. For each, the tables pin what the pre-seam list body
produced: the recorded ToolCall.args, the ToolResult payload, the error type and text; and
arguments_schema(Struct) equals the tool's pre-437 schema literal entry."""
```

New:

```
"""Tests read_image, fetch_url_image, list_dir, glob and grep against their pinned tables."""
```

### Content assertions

- `grep -qxF '"""Tests that each tool decodes its recorded positional arguments into its argument Struct."""' tests/agents/tools/test_argument_decode.py`
- `grep -qxF '"""Tests read_image, fetch_url_image, list_dir, glob and grep against their pinned tables."""' tests/agents/tools/test_read_tool_arguments.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/tools/test_argument_decode.py tests/agents/tools/test_read_tool_arguments.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/tools/test_argument_decode.py tests/agents/tools/test_read_tool_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/tools/test_argument_decode.py tests/agents/tools/test_read_tool_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/tools/test_argument_decode.py tests/agents/tools/test_read_tool_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/tools/test_argument_decode.py tests/agents/tools/test_read_tool_arguments.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

`mypy` covers only `src/substrate`, so it does not run here. `test_read_tool_arguments.py` finds `tests/fixtures` through `parents[2]` (line 111); the file does not move in this card, so the line stays.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
