---
id: 061
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 061 — the tools are a package of their own

## scope

`src/substrate/tools/` becomes `src/substrate_tools/`, with its modules unchanged, and `tests/tools/` becomes `tests/substrate_tools/`. Every import in this repository and every setting that names the folder follow in the same commit. The module paths substrate-ui imports stay as re-exports.

## prerequisites

- 010 (changes six tests of the folder)
- 011, 012 (the gates read the new package, and the structure test compares it with its tree)
- 014 (changes the imports of `record_tools.py`, and the contracts)
- 020 (changes `pyproject.toml`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The target tree" and "The packages that leave"
- `pyproject.toml`, as card 020 leaves it
- `src/substrate/tools/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No module of the package changes but for the name of the package in its imports.
- Every public name of the eight modules substrate-ui imports is still found at its old path, and is the same object.
- The tools import no topology, and the core imports no tool.

## artifact contract

### Files created

- `src/substrate_tools/`, by `git mv`
- `src/substrate_tools/py.typed`, empty (PEP 561)
- `tests/substrate_tools/`, by `git mv`
- the old path: nine files under `src/substrate/tools/`, step 4

### Files modified

- `pyproject.toml`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, three lines of its trees (checklist F4)
- every file that imports `substrate.tools`, by the command of step 2

### Edits

Run from the root of the repository, in this order.

1. The move:

```
git mv src/substrate/tools src/substrate_tools
git mv tests/tools tests/substrate_tools
touch src/substrate_tools/py.typed
```

2. The imports:

```
git grep -lz 'substrate\.tools' -- ':(exclude)process' ':(exclude)pyproject.toml' |
  xargs -0 perl -pi -e 's/\bsubstrate\.tools\b/substrate_tools/g'
```

3. **`FORM-substrate.md`**. In "The target tree". Old:

```
  tools/
    exceptions.py
    utils.py
```

New:

```
  tools/
```

In the tree `substrate_tools/` of "The packages that leave". Old:

```
  record_tools.py
  runner.py
  shell_tool.py
```

New:

```
  record_tools.py
  shell_tool.py
```

Card 073 writes `runner.py` and puts its line back.

4. The old path. Each file is new and begins with these two lines, which are not repeated below:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
```

**`src/substrate/tools/__init__.py`**:

```python
"""The old path of `substrate_tools`, kept for the modules that still import it."""

__all__ = [
    "background_tasks",
    "calculator",
    "file_tools",
    "record_tools",
    "shell_tool",
    "suite",
    "tool",
    "tool_arguments",
]
```

**`src/substrate/tools/background_tasks.py`**:

```python
"""The old path of `substrate_tools.background_tasks`."""

from substrate_tools.background_tasks import (
    OUTPUT_CAP_BYTES,
    Task,
    TaskStatus,
    TaskTable,
    read_since,
)

__all__ = ["OUTPUT_CAP_BYTES", "Task", "TaskStatus", "TaskTable", "read_since"]
```

**`src/substrate/tools/calculator.py`**:

```python
"""The old path of `substrate_tools.calculator`."""

from substrate_tools.calculator import CALCULATOR, TOOL_NAME_ADD, TOOL_NAME_MUL, Add, Mul

__all__ = ["CALCULATOR", "TOOL_NAME_ADD", "TOOL_NAME_MUL", "Add", "Mul"]
```

**`src/substrate/tools/file_tools.py`**:

```python
"""The old path of `substrate_tools.file_tools`."""

from substrate_tools.file_tools import (
    MAX_GLOB_HITS,
    MAX_GREP_HITS,
    MAX_READ_LINES,
    EditFile,
    Glob,
    Grep,
    ListDir,
    ReadFile,
    WriteFile,
    edit_file,
    glob,
    grep,
    list_dir,
    read_file,
    walk_files,
    write_file,
)

__all__ = [
    "MAX_GLOB_HITS",
    "MAX_GREP_HITS",
    "MAX_READ_LINES",
    "EditFile",
    "Glob",
    "Grep",
    "ListDir",
    "ReadFile",
    "WriteFile",
    "edit_file",
    "glob",
    "grep",
    "list_dir",
    "read_file",
    "walk_files",
    "write_file",
]
```

**`src/substrate/tools/record_tools.py`**:

```python
"""The old path of `substrate_tools.record_tools`."""

from substrate_tools.record_tools import (
    CAP_HEADROOM_FRACTION,
    DEFAULT_CAP_TOKENS,
    INSPECT_RECORD_SCHEMA,
    InspectRecordArgs,
    cap_tokens,
    make_inspect_record,
    sign_cursor,
    verify_cursor,
)

__all__ = [
    "CAP_HEADROOM_FRACTION",
    "DEFAULT_CAP_TOKENS",
    "INSPECT_RECORD_SCHEMA",
    "InspectRecordArgs",
    "cap_tokens",
    "make_inspect_record",
    "sign_cursor",
    "verify_cursor",
]
```

**`src/substrate/tools/shell_tool.py`**:

```python
"""The old path of `substrate_tools.shell_tool`."""

from substrate_tools.shell_tool import (
    BASH_DEFAULT_TIMEOUT_S,
    BASH_MAX_TIMEOUT_S,
    Bash,
    BashOutput,
    BashStop,
    BashTasks,
    bash,
    bash_output,
    bash_stop,
    bash_tasks,
    kill_process_group,
)

__all__ = [
    "BASH_DEFAULT_TIMEOUT_S",
    "BASH_MAX_TIMEOUT_S",
    "Bash",
    "BashOutput",
    "BashStop",
    "BashTasks",
    "bash",
    "bash_output",
    "bash_stop",
    "bash_tasks",
    "kill_process_group",
]
```

**`src/substrate/tools/suite.py`**:

```python
"""The old path of `substrate_tools.suite`."""

from substrate_tools.suite import file_and_shell_suite

__all__ = ["file_and_shell_suite"]
```

**`src/substrate/tools/tool.py`**. The helpers come from their home, `substrate_tools.utils`, because card 064 takes them out of the new `tool.py`:

```python
"""The old path of `substrate_tools.tool`, and of the helpers that were reached through it."""

from substrate_tools.exceptions import ToolCancelled
from substrate_tools.tool import (
    LIBRARY_TOOL_NAMES,
    TOOL_NAME_BASH,
    TOOL_NAME_BASH_OUTPUT,
    TOOL_NAME_BASH_STOP,
    TOOL_NAME_BASH_TASKS,
    TOOL_NAME_EDIT_FILE,
    TOOL_NAME_FETCH_URL_IMAGE,
    TOOL_NAME_GLOB,
    TOOL_NAME_GREP,
    TOOL_NAME_INSPECT_RECORD,
    TOOL_NAME_LIST_DIRECTORY,
    TOOL_NAME_READ_FILE,
    TOOL_NAME_READ_IMAGE,
    TOOL_NAME_WEB_FETCH,
    TOOL_NAME_WRITE_FILE,
    Tool,
    ToolContext,
)
from substrate_tools.utils import as_boolean, positive_integer, require_argument, resolve_path

__all__ = [
    "LIBRARY_TOOL_NAMES",
    "TOOL_NAME_BASH",
    "TOOL_NAME_BASH_OUTPUT",
    "TOOL_NAME_BASH_STOP",
    "TOOL_NAME_BASH_TASKS",
    "TOOL_NAME_EDIT_FILE",
    "TOOL_NAME_FETCH_URL_IMAGE",
    "TOOL_NAME_GLOB",
    "TOOL_NAME_GREP",
    "TOOL_NAME_INSPECT_RECORD",
    "TOOL_NAME_LIST_DIRECTORY",
    "TOOL_NAME_READ_FILE",
    "TOOL_NAME_READ_IMAGE",
    "TOOL_NAME_WEB_FETCH",
    "TOOL_NAME_WRITE_FILE",
    "Tool",
    "ToolCancelled",
    "ToolContext",
    "as_boolean",
    "positive_integer",
    "require_argument",
    "resolve_path",
]
```

**`src/substrate/tools/tool_arguments.py`**:

```python
"""The old path of `substrate_tools.tool_arguments`."""

from substrate_tools.tool_arguments import (
    ARGUMENT_ERROR_KEY,
    arguments_schema,
    decode_arguments,
    describe_suite,
    named_to_positional,
    ollama_tools,
    parse_tool_call,
    required_parameters,
    schema_for,
)

__all__ = [
    "ARGUMENT_ERROR_KEY",
    "arguments_schema",
    "decode_arguments",
    "describe_suite",
    "named_to_positional",
    "ollama_tools",
    "parse_tool_call",
    "required_parameters",
    "schema_for",
]
```

5. **`pyproject.toml`**, quoted as card 020 leaves it.

The wheel. Old:

```toml
packages = ["src/substrate", "src/substrate_assays", "src/substrate_language_models", "examples"]
```

New:

```toml
packages = [
  "src/substrate",
  "src/substrate_assays",
  "src/substrate_language_models",
  "src/substrate_tools",
  "examples",
]
```

The source distribution. Old:

```toml
  "src/substrate_language_models",
  "/examples",
```

New:

```toml
  "src/substrate_language_models",
  "src/substrate_tools",
  "/examples",
```

The ignore. Old:

```toml
"src/substrate/tools/**" = ["ANN401"]
```

New:

```toml
"src/substrate_tools/**" = ["ANN401"]
```

mypy. Old:

```toml
files = ["src/substrate", "src/substrate_assays", "src/substrate_language_models", "examples"]
```

New:

```toml
files = [
  "src/substrate",
  "src/substrate_assays",
  "src/substrate_language_models",
  "src/substrate_tools",
  "examples",
]
```

The import contracts, their packages. Old:

```toml
root_packages = ["substrate", "substrate_assays", "substrate_language_models", "examples"]
```

New:

```toml
root_packages = [
  "substrate",
  "substrate_assays",
  "substrate_language_models",
  "substrate_tools",
  "examples",
]
```

"production code imports no test support", inside its `source_modules`. Replace the following substring within the line; the line continues with ` "substrate.cli"]`, which stays unchanged. The fence's trailing newline is not part of the substring. Old:

```
"substrate_language_models", "substrate.tools", "substrate.topologies",
```

New:

```
"substrate_language_models", "substrate_tools", "substrate.topologies",
```

"adapters import no product topology, examples or CLI". Old:

```toml
source_modules = ["substrate_language_models", "substrate.tools"]
```

New:

```toml
source_modules = ["substrate_language_models", "substrate_tools"]
```

"public package does not import the examples, private UI or research". Old:

```toml
source_modules = ["substrate", "substrate_assays", "substrate_language_models"]
```

New:

```toml
source_modules = ["substrate", "substrate_assays", "substrate_language_models", "substrate_tools"]
```

The contract of the packages beside the core. Old:

```toml
  "examples",
  "substrate_assays | substrate_language_models",
  "substrate",
]
```

New:

```toml
  "examples",
  "substrate_tools",
  "substrate_assays | substrate_language_models",
  "substrate",
]
```

In its `ignore_imports`. Old:

```toml
  "substrate.testing_support.* -> substrate_language_models.**",
  "substrate.tools.* -> substrate_language_models.**",
  "substrate.topologies.** -> substrate_language_models.**",
]
```

New:

```toml
  "substrate.testing_support.* -> substrate_language_models.**",
  "substrate.testing_support.* -> substrate_tools.*",
  "substrate.tools.* -> substrate_tools.*",
  "substrate.topologies.** -> substrate_language_models.**",
  "substrate.topologies.** -> substrate_tools.*",
]
```

`"substrate.tools"` stays in the `forbidden_modules` of the second contract and of "general computation imports no adapters, …" as long as the old path stands.

6. The format, because the shorter name changes where a line breaks:

```
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --locked --extra dev --python 3.12 ruff format
```

### Content assertions

- `sh -c '! git grep -n "substrate\.tools" -- ":(exclude)process" ":(exclude)pyproject.toml"'`
- `test ! -e tests/tools`
- The old paths give the objects of the new ones:

```
uv run --locked --extra dev --python 3.12 python -c '
from importlib import import_module
import substrate.tools as old_face
for path in old_face.__all__:
    old, new = import_module(f"substrate.tools.{path}"), import_module(f"substrate_tools.{path}")
    assert all(getattr(old, name) is getattr(new, name) for name in old.__all__), path
'
```

- The package is compared with its tree in the form, and passes:

```
uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py -k "beside_the_core and substrate_tools"
```

### Command exit codes

- `uv lock --check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel and not swebench_harness" tests/substrate_tools tests/topologies tests/examples/tool_loop tests/scripts/test_run_tool_agent.py tests/test_structure.py tests/test_guides_import.py tests/test_installed_public_examples.py research/tests/assay/test_agency.py` returns 0

## observation contract

`tests/test_installed_public_examples.py` builds the wheel and installs it in an empty environment, and the examples it runs there import `substrate_tools`.

## rules

- 5: the old face lists its modules and imports none.
- 9: the package stands above the language models and the assays, and below the examples.
- 10: the folder of its tests bears its name.

## done criteria

The package holds exactly the files of its tree in the form. Every module is defined once, there, and only `src/substrate/tools/` stands at the old path.

## notes

Build clarification (E5, 2026-12-20): step 5 quotes a substring of the production contract's `source_modules`, not a whole line. The replacement changes only `substrate.tools` to `substrate_tools` within that substring.

A folder that moves whole moves in one card (`CHUNKS.md`). The eight old modules are those `git grep` finds imported in substrate-ui at `a435a978`. Nothing there imports `exceptions.py`, `image_tools.py`, `utils.py` or `web_tools.py`, so they have no old path.

`src/substrate/topologies/tool_loop/tool_runner.py` changes only its imports, by step 2. It goes in the group `example-topologies`, once its two callers use the `ToolRunner` of card 073.

The structure test fails for a file the tree lists that is not there, so the line of `runner.py` waits for its file (checklist F4: a line of a tree changes in the commit that changes the code).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One folder moves whole, one concept.
