---
id: 111
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 111 — the calculator comes from the tools

## scope

The last two tests that import the calculator through `substrate.testing_support.calculator` import it from `substrate_tools.calculator`, its home.

## prerequisites

- 061 (makes `substrate_tools`, and changes other imports of both files)
- 077, 079 (take the old import out of the tests of the tools)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/topologies/tool_loop/test_tool_context.py`
- `tests/topologies/tool_loop/test_tool_loop.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- No assertion changes.
- `src/substrate/testing_support/calculator.py` stays, because substrate-ui imports it.

## artifact contract

### Files created

- none

### Files modified

- `tests/topologies/tool_loop/test_tool_context.py`
- `tests/topologies/tool_loop/test_tool_loop.py`

### Edits

Line numbers are those of the files at `de6c351f`.

**`test_tool_context.py`**, line 62. Old:

```python
    from substrate.testing_support.calculator import CALCULATOR
```

New:

```python
    from substrate_tools.calculator import CALCULATOR
```

**`test_tool_loop.py`**, line 7. Old:

```python
from substrate.testing_support.calculator import CALCULATOR
```

New:

```python
from substrate_tools.calculator import CALCULATOR
```

### Content assertions

- `sh -c '! git grep -n "testing_support.calculator" -- "*.py"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/topologies/tool_loop` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/topologies/tool_loop` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topologies/tool_loop/test_tool_context.py tests/topologies/tool_loop/test_tool_loop.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 12: there is one calculator, and its users name it where it is.

## done criteria

Nothing in substrate reads the old path of the calculator.

## notes

The import of line 62 stands inside its test. The group `example-topologies` owns the file and brings it to rule 9.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
