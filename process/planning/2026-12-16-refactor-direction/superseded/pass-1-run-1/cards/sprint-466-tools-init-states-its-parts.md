# Sprint 466 — `tools/__init__.py` states the package's parts

```yaml
---
id: 466
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold (package statement). Written against substrate `fbddbee4`.

## scope

Replace the docstring-only body of `src/substrate/tools/__init__.py`, whose one line names `substrate.agents.tools`, a path that does not exist, with a one-sentence docstring, imports of the package's public parts and an `__all__` listing them: `LIBRARY_TOOL_NAMES`, `Tool`, `ToolCancelled`, `ToolContext`, `file_and_shell_suite`. The property to check: `substrate.tools.__all__` is that list, each name is the object its module declares, and the tool tests pass.

## prerequisites

- 463 (`substrate.tools.exceptions` exists)
- 465 (deck order: `ToolCancelled` has its one home)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/tools/__init__.py` (3 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1 and 2 (the licence header) stay.
- No test is removed, skipped or renamed.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/tools/__init__.py`

### Steps

1. In `src/substrate/tools/__init__.py`, replace line 3.

   Old (line 3):

```python
"""substrate.agents.tools: what a tool is to the loop, and the tools a model acts with."""
```

   New (lines 3–9):

```python
"""What a tool is to a model's loop, and the file, shell, image and web tools a model acts with."""

from substrate.tools.exceptions import ToolCancelled
from substrate.tools.suite import file_and_shell_suite
from substrate.tools.tool import LIBRARY_TOOL_NAMES, Tool, ToolContext

__all__ = ["LIBRARY_TOOL_NAMES", "Tool", "ToolCancelled", "ToolContext", "file_and_shell_suite"]
```

### Content assertions

- `sh -c "! grep -q 'substrate.agents' src/substrate/tools/__init__.py"` returns 0.
- `grep -c '^__all__ = \["LIBRARY_TOOL_NAMES", "Tool", "ToolCancelled", "ToolContext", "file_and_shell_suite"\]$' src/substrate/tools/__init__.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.tools as p, substrate.tools.tool as t, substrate.tools.exceptions as e, substrate.tools.suite as s; assert p.Tool is t.Tool and p.ToolContext is t.ToolContext and p.LIBRARY_TOOL_NAMES is t.LIBRARY_TOOL_NAMES and p.ToolCancelled is e.ToolCancelled and p.file_and_shell_suite is s.file_and_shell_suite"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.topologies.tool_loop.topology, substrate.testing_support.tool_arguments, substrate.tools.record_tools"` returns 0 (the package's importers still load).
- `test "$(wc -l < src/substrate/tools/__init__.py | tr -d ' ')" = 9` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/tools/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/tools/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/tools/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tools tests/agents/tool_loop -q`

## observation contract

- No record changes by design: the package now loads `suite.py` and its five modules (`background_tasks`, `file_tools`, `image_tools`, `shell_tool`, `web_tools`, each importing only the standard library, msgspec and `substrate.tools.tool`) on first import; no module's behavior changes. The run records, the full suite, `lint-imports` and the project-wide gates run at chunk close (checklist G), not here (direction 25).

## done criteria

`substrate/tools/__init__.py` imports and lists the package's five public names, names no missing path, and every command returns 0.

## notes

- Which names, and why `record_tools` is left out: deck, Settled T1.
- The seven new lines pass `ruff check` and `ruff format --check` (probe: `ruff ... --stdin-filename src/substrate/tools/__init__.py -` on the typed text, recorded in the deck inventory). The docstring is 99 characters.
- `import substrate.tools.suite, substrate.tools.tool, substrate.tools.record_tools, substrate.topologies.tool_loop.topology, substrate.testing_support.tool_arguments` loads in one fresh interpreter at `fbddbee4`; none of the five suite modules imports `substrate.tools` itself, so no cycle forms.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
