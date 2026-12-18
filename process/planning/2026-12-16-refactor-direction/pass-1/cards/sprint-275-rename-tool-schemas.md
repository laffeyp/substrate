# Sprint 275 — `tests/support/tool_bytes.py` becomes `tests/support/tool_schemas.py`

---
id: 275
status: pending
phase: 1
pass_kind: architecture
---

## scope

Rename `tests/support/tool_bytes.py` to `tests/support/tool_schemas.py`, replace its docstring, which cites a sprint, with one plain sentence, and change the import in its four importers. The module holds one path, that of the pinned tool schemas. The checkable property: no tracked code names `tool_bytes`, and the four test files pass.

## prerequisites

- 313 (finishes `test_argument_decode.py` and `test_read_tool_arguments.py`)
- 317 (finishes `test_fetch_and_calculator_arguments.py` and `test_tool_schemas.py`)

This card has a lower number than both and still runs after them.

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, sections "Tests (rule 10)" and "Docstrings (rule 8)"
- `tests/support/tool_bytes.py`
- the four importers under "Files modified"

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the context files

### Invariants

- `GOLDEN_SCHEMAS` keeps its name and its path, `tests/fixtures/tool_schemas_437.json`.
- In each importer only the module path in one import changes.

## artifact contract

### Files created

- `tests/support/tool_schemas.py` (from `tests/support/tool_bytes.py`)

### Files modified

- `tests/support/tool_bytes.py` (renamed)
- `tests/agents/tools/test_argument_decode.py`
- `tests/agents/tools/test_fetch_and_calculator_arguments.py`
- `tests/agents/tools/test_read_tool_arguments.py`
- `tests/agents/tools/test_tool_schemas.py`

### Edits

1. Rename:

```sh
git mv tests/support/tool_bytes.py tests/support/tool_schemas.py
```

2. `tests/support/tool_schemas.py`, line 3. Old:

```python
"""Where the tool-schema fixture of sprint 437 lies, for the tests that compare schemas with it."""
```

New:

```python
"""Names the tool-schema fixture file that the tool tests compare schemas with."""
```

3. One line in each importer, at the number cards 313 and 317 leave: `tests/agents/tools/test_argument_decode.py`, line 18; `tests/agents/tools/test_fetch_and_calculator_arguments.py`, line 14; `tests/agents/tools/test_read_tool_arguments.py`, line 24; `tests/agents/tools/test_tool_schemas.py`, line 12. Old, in each:

```python
from tests.support.tool_bytes import GOLDEN_SCHEMAS
```

New, in each:

```python
from tests.support.tool_schemas import GOLDEN_SCHEMAS
```

### Content assertions

Each line exits 0.

```sh
test ! -e tests/support/tool_bytes.py
grep -Fxq '"""Names the tool-schema fixture file that the tool tests compare schemas with."""' tests/support/tool_schemas.py
sh -c 'test "$(git grep -lF "from tests.support.tool_schemas import GOLDEN_SCHEMAS" -- "*.py" | wc -l | tr -d " ")" = 4'
sh -c '! git grep -n "tool_bytes" -- "*.py" "*.sh" "*.toml" "*.yml"'
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/support/tool_schemas.py tests/agents/tools/test_argument_decode.py tests/agents/tools/test_fetch_and_calculator_arguments.py tests/agents/tools/test_read_tool_arguments.py tests/agents/tools/test_tool_schemas.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/support/tool_schemas.py tests/agents/tools/test_argument_decode.py tests/agents/tools/test_fetch_and_calculator_arguments.py tests/agents/tools/test_read_tool_arguments.py tests/agents/tools/test_tool_schemas.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/support/tool_schemas.py tests/agents/tools/test_argument_decode.py tests/agents/tools/test_fetch_and_calculator_arguments.py tests/agents/tools/test_read_tool_arguments.py tests/agents/tools/test_tool_schemas.py
uv run --locked --extra dev --python 3.12 pytest tests/agents/tools/test_argument_decode.py tests/agents/tools/test_fetch_and_calculator_arguments.py tests/agents/tools/test_read_tool_arguments.py tests/agents/tools/test_tool_schemas.py
```

## done criteria

The module has its new name and its sentence, its four importers use it, and the four test files pass.

## notes

This card runs before card 453, which moves `tests/agents/tools/` to `tests/tools/`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] One concept; a rename and its importers may exceed two files.
