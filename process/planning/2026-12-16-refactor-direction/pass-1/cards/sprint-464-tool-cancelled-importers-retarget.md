# Sprint 464 — `file_tools.py` and the walking-tools test take `ToolCancelled` from `tools.exceptions`

```yaml
---
id: 464
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4`, as card 460 leaves `src/substrate/tools/file_tools.py`; `tests/agents/tools/test_walking_tools_bounded.py` is as at `fbddbee4`.

## scope

Change the two importers of `ToolCancelled`, `src/substrate/tools/file_tools.py` and `tests/agents/tools/test_walking_tools_bounded.py`, to import it from `substrate.tools.exceptions` instead of `substrate.tools.tool`. The property to check: no file in either repository imports `ToolCancelled` from `substrate.tools.tool`, and the tool tests pass.

## prerequisites

- 460 (`file_tools.py` has its docstring on line 3)
- 463 (`substrate.tools.exceptions` declares `ToolCancelled`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/tools/file_tools.py` (177 lines, as card 460 leaves it)
- `tests/agents/tools/test_walking_tools_bounded.py` (48 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change. `file_tools.py` goes from 177 to 172 lines; the test keeps 48.
- No test is removed, skipped or renamed.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/tools/file_tools.py`
- `tests/agents/tools/test_walking_tools_bounded.py`

### Steps

1. In `src/substrate/tools/file_tools.py`, replace lines 13–19. Line 12, blank, and line 20, blank, stay; line 11, `from msgspec import Meta, Struct`, stays.

   Old (lines 13–19):

```python
from substrate.tools.tool import (
    ToolCancelled,
    ToolContext,
    as_boolean,
    positive_integer,
    resolve_path,
)
```

   New (lines 13–14):

```python
from substrate.tools.exceptions import ToolCancelled
from substrate.tools.tool import ToolContext, as_boolean, positive_integer, resolve_path
```

2. In `tests/agents/tools/test_walking_tools_bounded.py`, change line 13. Line 12, `from substrate.tools.file_tools import MAX_GLOB_HITS, MAX_GREP_HITS, Glob, Grep, glob, grep`, and line 14, `from substrate.testing_support.tool_arguments import cancel_ctx`, stay.

   Old:

```python
from substrate.tools.tool import ToolCancelled
```

   New:

```python
from substrate.tools.exceptions import ToolCancelled
```

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/tools/file_tools.py tests/agents/tools/test_walking_tools_bounded.py`.

### Content assertions

- `grep -c '^from substrate.tools.exceptions import ToolCancelled$' src/substrate/tools/file_tools.py` prints `1`.
- `grep -c '^from substrate.tools.tool import ToolContext, as_boolean, positive_integer, resolve_path$' src/substrate/tools/file_tools.py` prints `1`.
- `grep -c '^from substrate.tools.exceptions import ToolCancelled$' tests/agents/tools/test_walking_tools_bounded.py` prints `1`.
- `sh -c "! git grep -nE 'tools\.tool import .*ToolCancelled|^    ToolCancelled,' -- '*.py'"` returns 0.
- `sh -c "! git -C ../substrate-ui grep -nE 'from substrate[.a-z_]* import .*ToolCancelled|substrate[.]tools[.]tool[.]ToolCancelled'"` returns 0: no substrate-ui file imports `ToolCancelled` from substrate.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/tools/file_tools.py tests/agents/tools/test_walking_tools_bounded.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/tools/file_tools.py tests/agents/tools/test_walking_tools_bounded.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/tools/file_tools.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tools tests/agents/tool_loop -q`

`mypy` runs on the source file only; the test is not under `src/substrate` (chunk 1 deck, "Edited under direction 25").

## observation contract

- No record changes by design: the raised class is the same object. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not here (direction 25).

## done criteria

Both importers name `substrate.tools.exceptions`, nothing imports `ToolCancelled` from `tool.py`, and every command returns 0.

## notes

- `git grep -n ToolCancelled` at `fbddbee4` finds these two importers in `src/` and `tests/`, and two lines in `process/` (the working agreement's registry, card 467; an archive, not edited). In substrate-ui, `git grep -n ToolCancelled -- '*.py'` prints `harness/fixtures/code/tools.py:249` and `:270`, a fixture that declares and raises its own unrelated `ToolCancelled` class and is not touched; no substrate-ui file imports `ToolCancelled` from substrate (the last assertion, run 2026-12-17, exit 0).
- The one-line import is 88 characters, under the 100-character line length, so `ruff format` keeps it on one line.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
