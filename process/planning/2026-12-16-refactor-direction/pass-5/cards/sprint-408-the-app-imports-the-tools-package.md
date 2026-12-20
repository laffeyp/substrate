---
id: 408
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 408 — the app imports the tools package

*Committed in substrate-ui.*

## scope

Every import of `substrate.tools` in the app, its scripts and its tests becomes one of `substrate_tools`. The two helpers that the old `tool.py` passed on, `positive_integer` and `require_argument`, come from their home, `substrate_tools.utils`.

## prerequisites

- 386–388 (change four of the files)
- 407 (changes the same files)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/session_tools/listings.py`
- `topologies/session/session_tools/run_topology.py`
- `../substrate/src/substrate/tools/tool.py`, the old path
- `../substrate/src/substrate_tools/utils.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every name is the same object at both paths.
- No line changes but the imports.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/session_tools/listings.py` and `run_topology.py`, by hand
- every other `.py` file that names `substrate.tools`, by the command: 54 in all at `c8944615`

### Edits

1. By hand. **`topologies/session/session_tools/listings.py`**, line 14. Old:

```python
from substrate.tools.tool import Tool, ToolContext, positive_integer
```

New:

```python
from substrate_tools.tool import Tool, ToolContext
from substrate_tools.utils import positive_integer
```

**`topologies/session/session_tools/run_topology.py`**, line 15. Old:

```python
from substrate.tools.tool import Tool, ToolContext, require_argument
```

New:

```python
from substrate_tools.tool import Tool, ToolContext
from substrate_tools.utils import require_argument
```

2. The rest:

```
git grep -lzP '\bsubstrate\.tools\b' -- '*.py' ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)harness/fixtures' |
  xargs -0 perl -pi -e 's/\bsubstrate\.tools\b/substrate_tools/g'
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --project . ruff format
```

### Content assertions

- `sh -c '! git grep -nP "\bsubstrate\.tools\b" -- "*.py" "*.sh" "*.ts" ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)harness/fixtures"'`
- `sh -c '! git grep -nP "from substrate_tools\.tool import .*(positive_integer|require_argument|as_boolean|resolve_path|ToolCancelled)" -- "*.py"'`

### Command exit codes

- `uv run --project . ruff check .` returns 0
- `uv run --project . ruff format --check .` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/gen_kinds.py --check` returns 0
- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `sh -c 'git diff HEAD --name-only -z -- "tests/*test_*.py" | xargs -0 uv run --project . python -m pytest tests/orchestration/tools tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider'` returns 0

## observation contract

None; the card changes no behavior. `test_count_arguments.py` and `test_run_topology.py` call the two tools with a missing and a wrong argument, and read the text each helper raises.

## rules

- 11: a helper is imported from the module that holds it.
- 12: `positive_integer` and `require_argument` stay the ones of the tools; the app writes no second.

## done criteria

No file of the app names `substrate.tools`.

## notes

`DECK-tools.md` names the two files a plain rename breaks: `substrate_tools/tool.py` gives no helper any more. No file of the app imports `ToolCancelled`, `as_boolean` or `resolve_path` from there.

`tests/orchestration/background_work/test_task_table_owner.py` and `tests/orchestration/tools/test_substrate_tool_arguments.py` import a module from the package, `from substrate.tools import background_tasks` and `record_tools`. The command turns both into the same form on the new package, whose submodules they are.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files by hand, one concept.
