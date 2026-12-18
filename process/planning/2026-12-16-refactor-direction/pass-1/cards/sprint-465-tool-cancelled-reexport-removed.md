# Sprint 465 — `tools/tool.py` stops re-exporting `ToolCancelled`

```yaml
---
id: 465
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove. Written against substrate `fbddbee4`, as cards 459 and 463 leave `src/substrate/tools/tool.py`.

## scope

Delete the re-export `from substrate.tools.exceptions import ToolCancelled as ToolCancelled` and the blank line before it from `src/substrate/tools/tool.py`, now that nothing imports `ToolCancelled` from that module. The property to check: `substrate.tools.tool` has no attribute `ToolCancelled`, and the tool tests pass.

## prerequisites

- 463 (the re-export is at line 13)
- 464 (no importer reads `ToolCancelled` from `tool.py`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/tools/tool.py` (99 lines, as card 463 leaves it)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- `tool.py` goes from 99 to 97 lines; no other line changes.
- No test is removed, skipped or renamed.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/tools/tool.py`

### Steps

1. In `src/substrate/tools/tool.py`, delete lines 12 and 13.

   Old (lines 11–15):

```python
from msgspec import UNSET, Struct

from substrate.tools.exceptions import ToolCancelled as ToolCancelled

TOOL_NAME_READ_FILE: Final[str] = "read_file"
```

   New (lines 11–13):

```python
from msgspec import UNSET, Struct

TOOL_NAME_READ_FILE: Final[str] = "read_file"
```

### Content assertions

- `sh -c "! grep -q 'ToolCancelled' src/substrate/tools/tool.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.tools.tool as t; assert not hasattr(t, 'ToolCancelled')"` returns 0.
- `test "$(wc -l < src/substrate/tools/tool.py | tr -d ' ')" = 97` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/tools/tool.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/tools/tool.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/tools/tool.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tools tests/agents/tool_loop -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not here (direction 25).

## done criteria

`ToolCancelled` has one home, `substrate/tools/exceptions.py`, and every command returns 0.

## notes

- Removed inside pass 1 under chunk 1's Settled 13: substrate-ui does not import the old path. `git grep -n ToolCancelled -- '*.py'` in substrate-ui prints only `harness/fixtures/code/tools.py:249` and `:270`, a fixture with its own `ToolCancelled` class; `git -C ../substrate-ui grep -nE 'from substrate[.a-z_]* import .*ToolCancelled|substrate[.]tools[.]tool[.]ToolCancelled'` prints nothing (card 464's assertion).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
