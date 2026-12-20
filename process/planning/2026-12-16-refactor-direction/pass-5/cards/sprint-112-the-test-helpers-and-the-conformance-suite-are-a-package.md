---
id: 112
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 112 — the test helpers and the conformance suite are a package of their own

## scope

`src/substrate/testing_support/` becomes `src/substrate_testing/`, with `src/substrate/conformance/` inside it as `conformance/`. `tests/conformance/` becomes `tests/substrate_testing/conformance/`. Every import in this repository and every setting that names either folder follow in the same commit. The module paths substrate-ui imports stay as re-exports. `calculator.py` does not move: it is one of them already.

## prerequisites

- 011, 012 (the gates read the new package, and the structure test compares it with its tree)
- 014, 061 (change imports of these folders, and the contracts)
- 075 (changes `pyproject.toml`)
- 076–080, 082–085 (change tests that import the helpers)
- 111 (nothing in substrate reads the old path of the calculator)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The target tree" and "The packages that leave"
- `pyproject.toml`, as card 075 leaves it
- `tests/test_structure.py`, as card 012 leaves it
- `src/substrate/testing_support/__init__.py` and `calculator.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No module changes but for the names of packages in its imports, and the face, which names `conformance` and no `calculator`.
- Every public name of the twelve modules substrate-ui imports is still found at its old path, and is the same object.
- The face imports nothing, so a module of the package that does not import pytest loads without it.

## artifact contract

### Files created

- `src/substrate_testing/`, by `git mv`, with `harness_streams/` and `conformance/`
- `src/substrate_testing/py.typed`, empty (PEP 561)
- `tests/substrate_testing/conformance/`, by `git mv`
- the old path: twelve files under `src/substrate/testing_support/`, step 5

### Files modified

- `pyproject.toml`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the target tree (checklist F4)
- `tests/test_structure.py`, one line
- `CONTRIBUTING.md` and `RUNBOOK-2026-12-19-substrate-r7.md`, the path in one command each
- every file that imports either package, by the commands of step 2

### Edits

Run from the root of the repository, in this order.

1. The move. The calculator goes back to the old path, which is all it is:

```
git mv src/substrate/testing_support src/substrate_testing
git mv src/substrate/conformance src/substrate_testing/conformance
mkdir -p src/substrate/testing_support tests/substrate_testing
git mv src/substrate_testing/calculator.py src/substrate/testing_support/calculator.py
git mv tests/conformance tests/substrate_testing/conformance
touch src/substrate_testing/py.typed
```

2. The imports, the relative imports of what moved, and the path in two documents:

```
git grep -lzE 'substrate\.(testing_support|conformance)' -- '*.py' |
  xargs -0 perl -pi -e 's/\bsubstrate\.testing_support\b/substrate_testing/g; s/\bsubstrate\.conformance\b/substrate_testing.conformance/g'
perl -pi -e 's/^from \.\.(?=[a-z])/from substrate./' src/substrate_testing/assertions.py src/substrate_testing/conformance/*.py
perl -pi -e 's#tests/conformance/#tests/substrate_testing/conformance/#g' CONTRIBUTING.md RUNBOOK-2026-12-19-substrate-r7.md
```

3. **`src/substrate_testing/__init__.py`**, the list. Old:

```python
    "background_task_start",
    "calculator",
    "claude_harness_lines",
    "claude_token_texts",
    "exception_repr_sites",
```

New:

```python
    "background_task_start",
    "claude_harness_lines",
    "claude_token_texts",
    "conformance",
    "exception_repr_sites",
```

4. **`FORM-substrate.md`**, in "The target tree". Old:

```
    utils.py
  conformance/
  evaluation/
```

New:

```
    utils.py
  evaluation/
```

**`tests/test_structure.py`**, in `OUTSIDE_LIBRARY`. The line goes:

```python
        "conformance",
```

5. The old path. Each file but `calculator.py` is new and begins with these two lines, which are not repeated below:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
```

**`src/substrate/testing_support/__init__.py`**:

```python
"""The old path of `substrate_testing`, kept for the modules that still import it."""

__all__ = [
    "assertions",
    "background_task_start",
    "calculator",
    "claude_harness_lines",
    "claude_token_texts",
    "exception_repr_sites",
    "harness_stream_replay",
    "responders",
    "runtime_faults",
    "time_budget",
    "tool_argument_tables",
    "tool_arguments",
]
```

**`src/substrate/testing_support/calculator.py`**, its docstring. Old:

```python
"""The old path of `tools/calculator.py`, deprecated and kept for the modules that import it."""
```

New:

```python
"""An old path of `substrate_tools.calculator`."""
```

**`src/substrate/testing_support/assertions.py`**:

```python
"""The old path of `substrate_testing.assertions`."""

from substrate_testing.assertions import (
    assert_event,
    assert_no_event,
    assert_sequence,
    normalize,
    pin_frames,
)

__all__ = ["assert_event", "assert_no_event", "assert_sequence", "normalize", "pin_frames"]
```

**`src/substrate/testing_support/background_task_start.py`**:

```python
"""The old path of `substrate_testing.background_task_start`."""

from substrate_testing.background_task_start import start_background_task

__all__ = ["start_background_task"]
```

**`src/substrate/testing_support/claude_harness_lines.py`**:

```python
"""The old path of `substrate_testing.claude_harness_lines`."""

from substrate_testing.claude_harness_lines import (
    CLAUDE_LINES,
    FINAL,
    INTERIM,
    THINKING,
    assistant_line,
)

__all__ = ["CLAUDE_LINES", "FINAL", "INTERIM", "THINKING", "assistant_line"]
```

**`src/substrate/testing_support/claude_token_texts.py`**:

```python
"""The old path of `substrate_testing.claude_token_texts`."""

from substrate_testing.claude_token_texts import CODE, PROSE, SEED

__all__ = ["CODE", "PROSE", "SEED"]
```

**`src/substrate/testing_support/exception_repr_sites.py`**:

```python
"""The old path of `substrate_testing.exception_repr_sites`."""

from substrate_testing.exception_repr_sites import sites_writing_a_repr

__all__ = ["sites_writing_a_repr"]
```

**`src/substrate/testing_support/harness_stream_replay.py`**:

```python
"""The old path of `substrate_testing.harness_stream_replay`."""

from substrate_testing.harness_stream_replay import FIXTURES, REPLAY, replaying

__all__ = ["FIXTURES", "REPLAY", "replaying"]
```

**`src/substrate/testing_support/responders.py`**:

```python
"""The old path of `substrate_testing.responders`."""

from substrate_testing.responders import (
    arespond_respond_to,
    channel_respond_to,
    plain_respond_to,
)

__all__ = ["arespond_respond_to", "channel_respond_to", "plain_respond_to"]
```

**`src/substrate/testing_support/runtime_faults.py`**:

```python
"""The old path of `substrate_testing.runtime_faults`."""

from substrate_testing.runtime_faults import cancel_on_creation, hold_resumed_run_start

__all__ = ["cancel_on_creation", "hold_resumed_run_start"]
```

**`src/substrate/testing_support/time_budget.py`**:

```python
"""The old path of `substrate_testing.time_budget`."""

from substrate_testing.time_budget import NO_BUDGET_US, run_as_recorded

__all__ = ["NO_BUDGET_US", "run_as_recorded"]
```

**`src/substrate/testing_support/tool_argument_tables.py`**:

```python
"""The old path of `substrate_testing.tool_argument_tables`."""

from substrate_testing.tool_argument_tables import pair, table_rows

__all__ = ["pair", "table_rows"]
```

**`src/substrate/testing_support/tool_arguments.py`**:

```python
"""The old path of `substrate_testing.tool_arguments`."""

from substrate_testing.tool_arguments import (
    assert_schema_matches_literal,
    at_root,
    cancel_ctx,
    golden_tool_schema,
    mask_root,
    observe,
    outcome,
    positional,
    run_decoded,
)

__all__ = [
    "assert_schema_matches_literal",
    "at_root",
    "cancel_ctx",
    "golden_tool_schema",
    "mask_root",
    "observe",
    "outcome",
    "positional",
    "run_decoded",
]
```

6. **`pyproject.toml`**, quoted as card 075 leaves it.

The wheel's `packages`, the sdist's `include` and mypy's `files`. The old text stands once in each of the three. Old:

```toml
  "src/substrate_language_models",
  "src/substrate_tools",
```

New, in all three:

```toml
  "src/substrate_language_models",
  "src/substrate_testing",
  "src/substrate_tools",
```

The ignores. The first line goes:

```toml
"src/substrate/conformance/**" = ["ANN401"]
```

Old:

```toml
"src/substrate/testing_support/**" = ["S101", "ANN401", "SLF001"]
```

New:

```toml
"src/substrate_testing/**" = ["S101", "ANN401", "SLF001"]
```

The import contracts, their packages. Old:

```toml
  "substrate_language_models",
  "substrate_tools",
  "examples",
]
```

New:

```toml
  "substrate_language_models",
  "substrate_testing",
  "substrate_tools",
  "examples",
]
```

"building blocks: preserve the mapped dependency layers". The line goes:

```toml
  "substrate.conformance | substrate.testing_support.assertions",
```

"core implementations remain closed to helpers and higher layers", in its `forbidden_modules`. The line goes:

```toml
  "substrate.conformance",
```

"general computation imports no adapters, …", the end of its `source_modules`. Old:

```
"substrate.record.replay", "substrate.conformance"]
```

New:

```
"substrate.record.replay", "substrate_testing.conformance"]
```

"production code imports no test support", inside its `source_modules`. Old:

```
"substrate_assays", "substrate.conformance", "substrate_language_models"
```

New:

```
"substrate_assays", "substrate_testing.conformance", "substrate_language_models"
```

In the same contract. Old:

```toml
forbidden_modules = ["substrate.testing_support"]
```

New:

```toml
forbidden_modules = [
  "substrate.testing_support",
  "substrate_testing.assertions",
  "substrate_testing.background_task_start",
  "substrate_testing.claude_harness_lines",
  "substrate_testing.claude_token_texts",
  "substrate_testing.exception_repr_sites",
  "substrate_testing.harness_stream_replay",
  "substrate_testing.responders",
  "substrate_testing.runtime_faults",
  "substrate_testing.time_budget",
  "substrate_testing.tool_argument_tables",
  "substrate_testing.tool_arguments",
]
```

"public package does not import the examples, private UI or research". Old:

```toml
source_modules = ["substrate", "substrate_assays", "substrate_language_models", "substrate_tools"]
```

New:

```toml
source_modules = [
  "substrate",
  "substrate_assays",
  "substrate_language_models",
  "substrate_testing",
  "substrate_tools",
]
```

"the packages beside the core stand in layers, and the core imports none of them". Old:

```toml
  "examples",
  "substrate_tools",
  "substrate_assays | substrate_language_models",
```

New:

```toml
  "examples",
  "substrate_testing",
  "substrate_tools",
  "substrate_assays | substrate_language_models",
```

In its `ignore_imports`. Old:

```toml
  "substrate.testing_support.* -> substrate_language_models.**",
  "substrate.testing_support.* -> substrate_tools.*",
```

New:

```toml
  "substrate.cli.conformance -> substrate_testing.conformance.*",
  "substrate.testing_support.* -> substrate_testing.*",
  "substrate.testing_support.calculator -> substrate_tools.calculator",
```

`"substrate.testing_support"` stays in the `forbidden_modules` of the second contract as long as the old path stands. Card 113 takes the line of `substrate.cli.conformance` out.

7. The format, because the new names change where a line breaks:

```
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --locked --extra dev --python 3.12 ruff format
```

### Content assertions

- `sh -c '! git grep -nE "substrate\.(testing_support|conformance)" -- "*.py"'`
- `sh -c '! git grep -nE "^from \.\.[a-z]" -- src/substrate_testing'`
- `sh -c 'test ! -e src/substrate/conformance && test ! -e tests/conformance && test -f src/substrate_testing/harness_streams/claude.jsonl'`
- The old paths give the objects of the new ones:

```
uv run --locked --extra dev --python 3.12 python -c '
from importlib import import_module
import substrate.testing_support as old_face
for path in old_face.__all__:
    home = "substrate_tools" if path == "calculator" else "substrate_testing"
    old, new = import_module(f"substrate.testing_support.{path}"), import_module(f"{home}.{path}")
    assert all(getattr(old, name) is getattr(new, name) for name in old.__all__), path
'
```

- The suite loads where pytest is not installed:

```
uv run --locked --extra dev --python 3.12 python -c '
import sys
sys.modules["pytest"] = None
import substrate_testing.conformance
'
```

- The package is compared with its tree in the form, `harness_streams/` left out as data, and passes:

```
uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py -k "beside_the_core and substrate_testing"
```

### Command exit codes

- `uv lock --check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel and not swebench_harness" tests/substrate_testing tests/substrate_language_models tests/substrate_tools tests/cli tests/examples tests/producer/test_composition.py tests/route tests/runtime tests/topologies tests/test_structure.py tests/test_guides_import.py tests/test_installed_public_examples.py` returns 0

## observation contract

`tests/substrate_testing/conformance/` runs the seventeen checks from their new place. `tests/test_installed_public_examples.py` builds the wheel and runs the command `substrate`, which imports the suite, in an environment without pytest.

## rules

- 5: both faces that are collections list their modules and import none.
- 9: the package stands above the tools, and below the examples and the command line.
- 10: the folder of its tests bears its name, with one folder for `conformance/`.

## done criteria

The package holds exactly the files of its tree in the form. Every module is defined once, there, and only `src/substrate/testing_support/` stands at the old path.

## notes

A folder that moves whole moves in one card (`CHUNKS.md`). The two move together because the structure test compares the package with one tree, which holds both.

Every one of the twelve old modules is imported in substrate-ui at `c8944615`. Nothing there imports `substrate.conformance`, so it has no old path.

The contract "production code imports no test support" named the whole folder. The command line imports the suite, which is now inside the package, so the contract names the eleven helpers one by one.

The old path of the calculator reads `substrate_tools`, so one line of the old path's two exceptions stays until `closing`; it names the one module.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One package made whole, one concept.
