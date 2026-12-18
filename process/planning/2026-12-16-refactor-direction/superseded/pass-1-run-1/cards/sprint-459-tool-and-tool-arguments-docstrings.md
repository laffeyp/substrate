# Sprint 459 — `tools/tool.py` and `tools/tool_arguments.py` open with one sentence

```yaml
---
id: 459
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold (docstring). Written against substrate `fbddbee4`.

## scope

Give `src/substrate/tools/tool.py` and `src/substrate/tools/tool_arguments.py`, which have no module docstring, a one-sentence module docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and the tool tests pass.

## prerequisites

- none (the first card of the tools chunk; cards 001–228 are carried out)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/tools/tool.py` (100 lines)
- `src/substrate/tools/tool_arguments.py` (155 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Each file gains exactly one line (101 and 156 lines after); no other line changes.
- No test is removed, skipped or renamed.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/tools/tool.py`
- `src/substrate/tools/tool_arguments.py`

### Steps

1. In `src/substrate/tools/tool.py`, insert one new line between line 2, `# Copyright (C) 2026 Peter Laffey`, and line 3, which is blank. Line 3 stays blank and becomes line 4; line 4, `from __future__ import annotations`, becomes line 5.

   New line 3:

```python
"""What a tool is to a model's loop, the context of one call, and the shared argument helpers."""
```

2. In `src/substrate/tools/tool_arguments.py`, insert one new line in the same place (after line 2, `# Copyright (C) 2026 Peter Laffey`; the blank line 3 becomes line 4).

   New line 3:

```python
"""How a model's tool call becomes a tool's arguments, and the schema each tool shows a model."""
```

### Content assertions

- `grep -c 'the context of one call, and the shared argument helpers\."""$' src/substrate/tools/tool.py` prints `1`.
- `grep -c 'and the schema each tool shows a model\."""$' src/substrate/tools/tool_arguments.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import ast; [ast.get_docstring(ast.parse(open(f).read())).count(chr(10)) == 0 or exit(1) for f in ('src/substrate/tools/tool.py', 'src/substrate/tools/tool_arguments.py')]"` returns 0.
- `test "$(wc -l < src/substrate/tools/tool.py | tr -d ' ')" = 101` returns 0; `test "$(wc -l < src/substrate/tools/tool_arguments.py | tr -d ' ')" = 156` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/tools/tool.py src/substrate/tools/tool_arguments.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/tools/tool.py src/substrate/tools/tool_arguments.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/tools/tool.py src/substrate/tools/tool_arguments.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tools tests/agents/tool_loop -q`

## observation contract

- No record changes by design: a module docstring is not read by any code path. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not here (direction 25).

## done criteria

Both modules open with the one sentence above, and every command returns 0.

## notes

- Each sentence is 97 characters, under ruff's W505 limit of 100 (`pyproject.toml` `[tool.ruff.lint.pycodestyle] max-doc-length = 100`; probe: a 150-character line fails W505).
- The two test folders hold every test that imports either module (deck, inventory "Tests covering the tools files"); together 315 tests at `fbddbee4`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
