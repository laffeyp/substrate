# Sprint 460 — `tools/file_tools.py` and `tools/image_tools.py` open with one sentence

```yaml
---
id: 460
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold (docstring). Written against substrate `fbddbee4`.

## scope

Give `src/substrate/tools/file_tools.py` and `src/substrate/tools/image_tools.py`, which have no module docstring, a one-sentence module docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and the tool tests pass.

## prerequisites

- 459 (deck order only; no shared file)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/tools/file_tools.py` (176 lines)
- `src/substrate/tools/image_tools.py` (129 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Each file gains exactly one line (177 and 130 lines after); no other line changes.
- No test is removed, skipped or renamed.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/tools/file_tools.py`
- `src/substrate/tools/image_tools.py`

### Steps

1. In `src/substrate/tools/file_tools.py`, insert one new line between line 2, `# Copyright (C) 2026 Peter Laffey`, and line 3, which is blank. Line 3 stays blank and becomes line 4; `from __future__ import annotations` becomes line 5.

   New line 3:

```python
"""The file tools: read, list, glob, grep, edit and write files under one root folder."""
```

2. In `src/substrate/tools/image_tools.py`, insert one new line in the same place (after line 2; the blank line 3 becomes line 4).

   New line 3:

```python
"""The image tools: an image file or a web page's screenshot, stored as a blob in the run record."""
```

### Content assertions

- `grep -c '^"""The file tools: read, list, glob, grep, edit and write files under one root folder\."""$' src/substrate/tools/file_tools.py` prints `1`.
- `grep -c 'stored as a blob in the run record\."""$' src/substrate/tools/image_tools.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import ast; [ast.get_docstring(ast.parse(open(f).read())).count(chr(10)) == 0 or exit(1) for f in ('src/substrate/tools/file_tools.py', 'src/substrate/tools/image_tools.py')]"` returns 0.
- `test "$(wc -l < src/substrate/tools/file_tools.py | tr -d ' ')" = 177` returns 0; `test "$(wc -l < src/substrate/tools/image_tools.py | tr -d ' ')" = 130` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/tools/file_tools.py src/substrate/tools/image_tools.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/tools/file_tools.py src/substrate/tools/image_tools.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/tools/file_tools.py src/substrate/tools/image_tools.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tools tests/agents/tool_loop -q`

## observation contract

- No record changes by design: a module docstring is not read by any code path. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not here (direction 25).

## done criteria

Both modules open with the one sentence above, and every command returns 0.

## notes

- The sentences are 89 and 100 characters, within ruff's W505 limit of 100.
- Card 464 later changes the import lines of `file_tools.py` and quotes them as this card leaves them (one line lower).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
