---
id: 113
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 113 — the command line is a package of its own

## scope

`src/substrate/cli/` becomes `src/substrate_command_line/`, with its modules unchanged, and `tests/cli/` becomes `tests/substrate_command_line/`. The console script `substrate` and `src/substrate/__main__.py` call the new package. Every import in this repository and every setting that names the folder follow in the same commit. `substrate.cli.interpreter`, the one module substrate-ui imports, stays as a re-export.

## prerequisites

- 011, 012 (the gates read the new package, and the structure test compares it with its tree)
- 112 (makes `substrate_testing`, which the command line imports, and changes `pyproject.toml`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The target tree" and "The packages that leave"
- `pyproject.toml`, as card 112 leaves it
- `scripts/check_string_loads.sh`, as card 011 leaves it
- `src/substrate/cli/__init__.py` and `interpreter.py`
- `src/substrate/__main__.py`
- `tests/cli/test_main_module.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every verb, option, exit code and printed text of `substrate` and of `python -m substrate` stays.
- `substrate run --topology-module` still makes the package of a module importable, and still runs the examples by name.
- No import on the path of `substrate_command_line.interpreter` reaches pytest.
- `src/substrate/__main__.py` is the one module of the core that imports the command line.

## artifact contract

### Files created

- `src/substrate_command_line/`, by `git mv`
- `src/substrate_command_line/py.typed`, empty (PEP 561)
- `tests/substrate_command_line/`, by `git mv`
- `src/substrate/cli/__init__.py` and `src/substrate/cli/interpreter.py`, the old path

### Files modified

- `pyproject.toml`
- `scripts/check_string_loads.sh`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the target tree (checklist F4)
- `src/substrate/__main__.py`, its import
- every file that imports `substrate.cli`, by the commands of step 2

### Edits

Run from the root of the repository, in this order.

1. The move:

```
git mv src/substrate/cli src/substrate_command_line
git mv tests/cli tests/substrate_command_line
touch src/substrate_command_line/py.typed
```

2. The imports, and the folder the string-load gate leaves out:

```
git grep -lz 'substrate\.cli' -- '*.py' |
  xargs -0 perl -pi -e 's/\bsubstrate\.cli\b/substrate_command_line/g'
perl -pi -e 's/^    from substrate import cli$/    import substrate_command_line as cli/' tests/substrate_command_line/test_main_module.py
perl -pi -e 's#src/substrate/cli\b#src/substrate_command_line#g' scripts/check_string_loads.sh
```

3. **`src/substrate_command_line/__init__.py`**, lines 9–10. Old:

```python
from .. import __version__
from ..exceptions import CRCMismatchError, RecordGapError
```

New:

```python
from substrate import __version__
from substrate.exceptions import CRCMismatchError, RecordGapError
```

4. **`FORM-substrate.md`**, in "The target tree". Old:

```
  cli/
    utils.py
```

New:

```
  cli/
```

5. The old path, two new files.

**`src/substrate/cli/__init__.py`**:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The old path of `substrate_command_line`, kept for the modules that still import it."""

__all__ = ["interpreter"]
```

**`src/substrate/cli/interpreter.py`**:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The old path of `substrate_command_line.interpreter`."""

from substrate_command_line.interpreter import (
    OWN_PYTHONHOME,
    own_interpreter_env,
    release_python_home,
)

__all__ = ["OWN_PYTHONHOME", "own_interpreter_env", "release_python_home"]
```

6. **`pyproject.toml`**, quoted as card 112 leaves it.

The console script. Old:

```toml
substrate = "substrate.cli:main"
```

New:

```toml
substrate = "substrate_command_line:main"
```

The wheel's `packages`, the sdist's `include` and mypy's `files`. The old text stands once in each of the three. Old:

```toml
  "src/substrate_assays",
  "src/substrate_language_models",
```

New, in all three:

```toml
  "src/substrate_assays",
  "src/substrate_command_line",
  "src/substrate_language_models",
```

The import contracts. The old text stands twice: in `root_packages`, and in the `source_modules` of "public package does not import the examples, private UI or research". Old:

```toml
  "substrate_assays",
  "substrate_language_models",
```

New, in both:

```toml
  "substrate_assays",
  "substrate_command_line",
  "substrate_language_models",
```

"building blocks: preserve the mapped dependency layers", its first layer. Old:

```toml
layers = [
  "substrate.cli",
  "substrate.record.projections | substrate.record.replay",
```

New:

```toml
layers = [
  "substrate.record.projections | substrate.record.replay",
```

"production code imports no test support", the end of its `source_modules`. Old:

```
"substrate.topologies", "substrate.cli"]
```

New:

```
"substrate.topologies", "substrate_command_line"]
```

"adapters import no product topology, examples or CLI". Old:

```toml
forbidden_modules = ["substrate.topologies", "examples", "substrate.cli", "research"]
```

New:

```toml
forbidden_modules = ["substrate.topologies", "examples", "substrate_command_line", "research"]
```

"reusable topologies import no examples, research or CLI". Old:

```toml
forbidden_modules = ["examples", "research", "substrate.cli"]
```

New:

```toml
forbidden_modules = ["examples", "research", "substrate_command_line"]
```

"examples do not import CLI". Old:

```toml
forbidden_modules = ["substrate.cli"]
```

New:

```toml
forbidden_modules = ["substrate_command_line"]
```

"the packages beside the core stand in layers, and the core imports none of them". Old:

```toml
  "examples",
  "substrate_testing",
```

New:

```toml
  "examples | substrate_command_line",
  "substrate_testing",
```

In its `ignore_imports`. Old:

```toml
  "substrate.cli.conformance -> substrate_testing.conformance.*",
```

New:

```toml
  "substrate.__main__ -> substrate_command_line",
  "substrate.cli.* -> substrate_command_line.*",
```

`"substrate.cli"` stays in the `forbidden_modules` of the second contract as long as the old path stands.

7. The format, because the new name changes where a line breaks:

```
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --locked --extra dev --python 3.12 ruff format
```

### Content assertions

- `sh -c '! git grep -nE "substrate\.cli|from substrate import cli" -- "*.py"'`
- `sh -c '! grep -n "substrate/cli" scripts/check_string_loads.sh'`
- `test ! -e tests/cli`
- `grep -q "^from substrate_command_line import main$" src/substrate/__main__.py`
- The old path gives the objects of the new one, and both load where pytest is not installed:

```
uv run --locked --extra dev --python 3.12 python -c '
import sys
sys.modules["pytest"] = None
import substrate.cli.interpreter as old, substrate_command_line.interpreter as new
assert all(getattr(old, name) is getattr(new, name) for name in old.__all__)
'
```

- The package is compared with its tree in the form, and passes:

```
uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py -k "beside_the_core and substrate_command_line"
```

- `sh -c 'uv run --locked --extra dev --python 3.12 substrate --help >/dev/null && uv run --locked --extra dev --python 3.12 python -m substrate --version'`

### Command exit codes

- `uv lock --check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `bash scripts/check_string_loads.sh` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_command_line tests/examples/test_examples_as_commands.py tests/topologies/code_review/test_code_review_quorum.py tests/topologies/coding_flow/test_coding_gate_python_home.py tests/substrate_tools/test_bash_environment.py tests/test_structure.py tests/test_installed_public_examples.py research/tests/assay/test_assay_coding.py` returns 0

## observation contract

`tests/examples/test_examples_as_commands.py` runs every example by name with `python -m substrate run --topology-module`. `tests/test_installed_public_examples.py` builds the wheel, installs it in an environment without pytest, and runs the console script there.

## rules

- 5: the old face lists its one module and imports nothing.
- 9: the package stands in the top layer, beside the examples, and neither imports the other.
- 10: the folder of its tests bears its name.

## done criteria

The package holds exactly the files of its tree in the form. The command is defined once, there, and the core names it in `__main__.py` alone, beside the old path.

## notes

A folder that moves whole moves in one card (`CHUNKS.md`). Every module but the face already imported the core by its full name.

`git grep` finds `substrate.cli.interpreter` alone imported in substrate-ui at `c8944615`.

`check_string_loads.sh` still leaves out one folder, because the command line loads the module a person names.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One folder moves whole, one concept.
