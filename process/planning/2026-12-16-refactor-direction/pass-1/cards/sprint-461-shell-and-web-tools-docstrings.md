# Sprint 461 — `tools/shell_tool.py` and `tools/web_tools.py` open with one sentence

```yaml
---
id: 461
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold (docstring). Written against substrate `fbddbee4`.

## scope

Give `src/substrate/tools/shell_tool.py` and `src/substrate/tools/web_tools.py`, which have no module docstring, a one-sentence module docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and the tool tests pass.

## prerequisites

- 460 (deck order only; no shared file)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/tools/shell_tool.py` (239 lines)
- `src/substrate/tools/web_tools.py` (38 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Each file gains exactly one line (240 and 39 lines after); no other line changes.
- No test is removed, skipped or renamed.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/tools/shell_tool.py`
- `src/substrate/tools/web_tools.py`

### Steps

1. In `src/substrate/tools/shell_tool.py`, insert one new line between line 2, `# Copyright (C) 2026 Peter Laffey`, and line 3, which is blank. Line 3 stays blank and becomes line 4; `from __future__ import annotations` becomes line 5.

   New line 3:

```python
"""The bash tool, and the tools that read, stop and list its background tasks."""
```

2. In `src/substrate/tools/web_tools.py`, insert one new line in the same place (after line 2; the blank line 3 becomes line 4).

   New line 3:

```python
"""The web_fetch tool: the text of an http(s) page, cut at its first 48,000 bytes."""
```

### Content assertions

- `grep -c '^"""The bash tool, and the tools that read, stop and list its background tasks\."""$' src/substrate/tools/shell_tool.py` prints `1`.
- `grep -c '^"""The web_fetch tool: the text of an http(s) page, cut at its first 48,000 bytes\."""$' src/substrate/tools/web_tools.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import ast; [ast.get_docstring(ast.parse(open(f).read())).count(chr(10)) == 0 or exit(1) for f in ('src/substrate/tools/shell_tool.py', 'src/substrate/tools/web_tools.py')]"` returns 0.
- `test "$(wc -l < src/substrate/tools/shell_tool.py | tr -d ' ')" = 240` returns 0; `test "$(wc -l < src/substrate/tools/web_tools.py | tr -d ' ')" = 39` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/tools/shell_tool.py src/substrate/tools/web_tools.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/tools/shell_tool.py src/substrate/tools/web_tools.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/tools/shell_tool.py src/substrate/tools/web_tools.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tools tests/agents/tool_loop -q`

## observation contract

- No record changes by design: a module docstring is not read by any code path. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not here (direction 25).

## done criteria

Both modules open with the one sentence above, and every command returns 0.

## notes

- The sentences are 81 and 85 characters, within ruff's W505 limit of 100. The 48,000 is `WEB_FETCH_MAX_BYTES` (`web_tools.py:13` before this card).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
