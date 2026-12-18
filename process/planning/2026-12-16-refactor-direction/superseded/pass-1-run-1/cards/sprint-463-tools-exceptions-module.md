# Sprint 463 — `ToolCancelled` moves to `tools/exceptions.py`; `tool.py` re-exports it

```yaml
---
id: 463
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `fbddbee4`, as card 459 leaves `src/substrate/tools/tool.py`.

## scope

Create `src/substrate/tools/exceptions.py`, the tools package's exceptions module, holding `ToolCancelled`, and reduce `src/substrate/tools/tool.py` to a re-export of it (`from substrate.tools.exceptions import ToolCancelled as ToolCancelled`), so every current importer keeps working. The property to check: `substrate.tools.tool.ToolCancelled is substrate.tools.exceptions.ToolCancelled`, no `class` statement for it remains in `tool.py`, and the tool tests pass.

## prerequisites

- 459 (`tool.py` has its docstring on line 3, so the lines below are one lower than at `fbddbee4`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/tools/tool.py` (101 lines, as card 459 leaves it)
- `src/substrate/topology/exceptions.py` (the form this module follows)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- `ToolCancelled` keeps its name, its base (`Exception`) and its empty body.
- No test is removed, skipped or renamed.

## artifact contract

### Files created

- `src/substrate/tools/exceptions.py`

### Files modified

- `src/substrate/tools/tool.py`

### Steps

1. Check that `src/substrate/tools/exceptions.py` does not exist (`test ! -e src/substrate/tools/exceptions.py`). Create it with exactly these seven lines:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The exceptions the tools package raises."""


class ToolCancelled(Exception):
    pass
```

   (Lines 1–3 as shown, blank lines 4 and 5, the class on line 6 and `    pass` on line 7; the file ends with a newline after `pass`.)

2. In `src/substrate/tools/tool.py`, after line 11, `from msgspec import UNSET, Struct`, insert a blank line and the import, so lines 11–14 read:

```python
from msgspec import UNSET, Struct

from substrate.tools.exceptions import ToolCancelled as ToolCancelled

```

   Line 13 of the old file, `TOOL_NAME_READ_FILE: Final[str] = "read_file"`, is now line 15.

3. In `src/substrate/tools/tool.py`, delete the class and the two blank lines after it. After step 2 these are lines 72–75:

   Old (lines 69–76 after step 2, for context; delete lines 72–75):

```python
    workspace: Path | None = None


class ToolCancelled(Exception):
    pass


def positive_integer(value: Any, name: str, default: int) -> int:
```

   New:

```python
    workspace: Path | None = None


def positive_integer(value: Any, name: str, default: int) -> int:
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/tools/exceptions.py src/substrate/tools/tool.py`.

### Content assertions

- `grep -c '^class ToolCancelled(Exception):$' src/substrate/tools/exceptions.py` prints `1`.
- `grep -c '^from substrate.tools.exceptions import ToolCancelled as ToolCancelled$' src/substrate/tools/tool.py` prints `1`.
- `sh -c "! grep -q '^class ToolCancelled' src/substrate/tools/tool.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.tools.tool as t, substrate.tools.exceptions as e; assert t.ToolCancelled is e.ToolCancelled and e.ToolCancelled.__bases__ == (Exception,)"` returns 0.
- `test "$(wc -l < src/substrate/tools/tool.py | tr -d ' ')" = 99` returns 0; `test "$(wc -l < src/substrate/tools/exceptions.py | tr -d ' ')" = 7` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/tools/exceptions.py src/substrate/tools/tool.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/tools/exceptions.py src/substrate/tools/tool.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/tools/exceptions.py src/substrate/tools/tool.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tools tests/agents/tool_loop -q`

## observation contract

- No record changes by design: no record names the exception's module, and the class object raised by `walk_files` is the same object. The run records, the full suite, `lint-imports` and the project-wide gates run at chunk close (checklist G), not here (direction 25).

## done criteria

`ToolCancelled` is declared once, in `substrate/tools/exceptions.py`, `tool.py` re-exports it, and every command returns 0.

## notes

- The re-export form `import X as X` is chunk 1's Settled 6 (PEP 484 explicit re-export, which mypy `--strict` applies). Ruff does not report F401 on a redundant alias (probe: `ruff check --stdin-filename` on the edited text).
- `ToolCancelled` keeps its name: PEP 8 asks for the suffix `Error` "if the exception actually is an error", and a cancellation is not (deck, Settled T3).
- The new module imports nothing; `pyproject.toml` lists `substrate.tools` as one layer, so the module sits inside it and no import-linter contract changes.
- Card 464 retargets the two importers; card 465 removes the re-export.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
