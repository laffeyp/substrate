---
id: 1081
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1081 — the old paths of the packages are gone

## scope

The re-exports that stood at the old module paths go: `cli/`, `evaluation/`, `installation/`, `models/`, `testing_support/`, `tools/` and `topologies/` of `src/substrate/`, and `examples/`. Every setting that names one of them follows in the same commit. `src/substrate/` then holds exactly the core, and the structure test compares the whole of it with the form.

## prerequisites

- 1143–1145 and 402 to 420, and every later card of substrate-ui that changes an import (nothing there names an old path)
- 178 (leaves the last old paths, and the contracts)
- 315 (leaves `tests/test_structure.py`)
- 324, 349 (the last cards that change `pyproject.toml`)

## context_files

- `../standards/python-form.md`, "The structure test"
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The package", "The target tree" and "Tooling, as installed"
- `pyproject.toml`, as card 349 leaves it
- `tests/test_structure.py`, as card 315 leaves it
- `tests/test_installed_public_examples.py`, as card 171 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every name an old path gave is at its new home, which no edit touches.
- `src/substrate/runtime/` and the other deprecated forms of pass 3 stay for pass 6, `producer/failure.py` and the `definition.py` modules among them.
- No contract forbids less than it did: where it named an old package it names the package that took its place.
- The extra `examples` of the distribution, the command `substrate` and `python -m substrate` stay.

## artifact contract

### Files created

- none

### Files modified

- removed: the seven folders of `src/substrate/` and the folder `examples/` named in the scope
- `pyproject.toml`
- `tests/test_structure.py`, `tests/test_installed_public_examples.py`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` (checklist F4)

### Edits

Run from the root of the repository, in this order.

1. The search. Both commands exit 0, and a line that either prints stops the card (E4): an importer is left.

```
sh -c '! git grep -nP "\bsubstrate\.(cli|evaluation|installation|models|testing_support|tools|topologies)\b|^\s*(from|import) examples\b|[\x22\x27]examples\." -- "*.py" "*.sh" "*.yml" ".githooks" "Dockerfile.arena" ":(exclude)process" ":(exclude)src/substrate" ":(exclude)examples" ":(exclude)tests/test_installed_public_examples.py"'
sh -c '! git -C ../substrate-ui grep -nP "\bsubstrate\.(cli|evaluation|installation|models|testing_support|tools|topologies)\b|^\s*(from|import) examples\b|[\x22\x27]examples\." -- "*.py" "*.sh" "*.ts" "*.tsx" "*.yml" "*.yaml" ".importlinter" ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)harness/fixtures"'
```

2. The removal. The second command takes away the folders of old bytecode that git does not hold, because Python finds a folder without an `__init__.py` as a package:

```
git rm -rq examples src/substrate/cli src/substrate/evaluation src/substrate/installation src/substrate/models src/substrate/testing_support src/substrate/tools src/substrate/topologies
rm -rf examples src/substrate/cli src/substrate/evaluation src/substrate/installation src/substrate/models src/substrate/testing_support src/substrate/tools src/substrate/topologies
```

3. **`pyproject.toml`**, quoted as card 349 leaves it.

The wheel's `packages` and mypy's `files`. The old text stands once in each of the two. Old:

```toml
  "example_topologies",
  "examples",
]
```

New, in both:

```toml
  "example_topologies",
]
```

The source distribution; the line goes:

```toml
  "/examples",
```

"core implementations remain closed to helpers and higher layers", the end of its `forbidden_modules`. Old:

```toml
  "substrate.testing_support",
  "substrate.cli",
  "substrate.models",
  "substrate.tools",
  "substrate.topologies",
  "research",
]
```

New:

```toml
  "substrate_testing",
  "substrate_command_line",
  "substrate_language_models",
  "substrate_tools",
  "example_topologies",
  "research",
]
```

"general computation imports no adapters, concrete topologies, examples or research". Old:

```toml
forbidden_modules = ["substrate.models", "substrate.tools", "substrate.topologies", "example_topologies", "research"]
```

New:

```toml
forbidden_modules = ["substrate_language_models", "substrate_tools", "example_topologies", "research"]
```

"production code imports no test support", in its `forbidden_modules`; the line goes:

```toml
  "substrate.testing_support",
```

"adapters import no product topology, examples or CLI". Old:

```toml
forbidden_modules = ["substrate.topologies", "example_topologies", "substrate_command_line", "research"]
```

New:

```toml
forbidden_modules = ["example_topologies", "substrate_command_line", "research"]
```

"public package does not import the examples, private UI or research"; the line goes:

```toml
ignore_imports = ["substrate.topologies.** -> example_topologies.**"]
```

"the packages beside the core stand in layers, and the core imports none of them", its whole `ignore_imports`. Old:

```toml
ignore_imports = [
  "substrate.evaluation.* -> substrate_assays.*",
  "substrate.models.** -> substrate_language_models.**",
  "substrate.__main__ -> substrate_command_line",
  "substrate.cli.* -> substrate_command_line.*",
  "substrate.testing_support.* -> substrate_testing.*",
  "substrate.testing_support.calculator -> substrate_tools.calculator",
  "substrate.tools.* -> substrate_tools.*",
  "substrate.topologies.** -> example_topologies.**",
  "substrate.topologies.** -> substrate_tools.*",
]
```

New:

```toml
ignore_imports = ["substrate.__main__ -> substrate_command_line"]
```

4. **`tests/test_structure.py`**. `OUTSIDE_LIBRARY` goes. Old:

```python
ERROR_BASE = "SubstrateError"
OUTSIDE_LIBRARY: frozenset[str] = frozenset(
    {
        "cli",
        "evaluation",
        "installation",
        "models",
        "testing_support",
        "tools",
        "topologies",
    }
)
```

New:

```python
ERROR_BASE = "SubstrateError"
```

`_area` goes with it, because only `OUTSIDE_LIBRARY` was asked of it:

```python
def _area(relative: str) -> str:
    return relative.split("/", 1)[0]
```

Old:

```python
def test_library_tree_is_the_target_tree() -> None:
    target = _target_tree("## The target tree")
    actual = {_relative(path) for path in _files(PACKAGE_DIR)}
    expected = {f for f in target if _area(f) not in OUTSIDE_LIBRARY}
    library = {f for f in actual if _area(f) not in OUTSIDE_LIBRARY}
    missing = sorted((expected - library) | (target - expected - actual))
    assert not missing, f"missing: {missing}"
    assert not library - expected, f"not in the form: {sorted(library - expected)}"
```

New:

```python
def test_library_tree_is_the_target_tree() -> None:
    assert {_relative(path) for path in _files(PACKAGE_DIR)} == _target_tree("## The target tree")
```

In `test_library_errors_share_the_base_class`. Old:

```python
        if _area(where) not in OUTSIDE_LIBRARY and node.name in errors - based
```

New:

```python
        if node.name in errors - based
```

5. **`tests/test_installed_public_examples.py`**, in `_PROBE`. Old:

```python
assert importlib.util.find_spec("substrate.examples") is None
```

New:

```python
assert importlib.util.find_spec("examples") is None
for name in ("cli", "evaluation", "examples", "installation", "models", "testing_support", "tools", "topologies"):
    assert importlib.util.find_spec(f"substrate.{name}") is None, name
```

6. **`FORM-substrate.md`**. Under "The package". Old:

```
- Not the library, and leaving in pass 5: `cli/`, `conformance/`, `evaluation/`, `installation/`, `models/`, `testing_support/`, `tools/` and `topologies/`. Where each goes is under "What pass 5 changes".
```

New:

```
- Not the library: the five packages beside it in `src/`, whose trees are under "The packages that leave", and `example_topologies/` at the root of the repository.
```

Under "The target tree". Old:

```
Every folder and module of the library, by name. The structure test reads this block. The packages that leave in pass 5 are listed as folders, with only the modules the structure test asks for.
```

New:

```
Every folder and module of the library, by name. The structure test reads this block.
```

At the end of the tree. Old:

```
    lifecycle_events.py
    run_result.py
  cli/
  evaluation/
  installation/
  models/
    exceptions.py
  testing_support/
  tools/
  topologies/
```

New:

```
    lifecycle_events.py
    run_result.py
```

Under "Tooling, as installed". Old:

```
- `tests/test_structure.py` runs in the commit hook. Until pass 5 it does not ask the packages that leave for an error base, nor for a top level that holds only the library.
```

New:

```
- `tests/test_structure.py` runs in the commit hook.
```

7. The format: `uv run --locked --extra dev --python 3.12 ruff format tests/test_structure.py tests/test_installed_public_examples.py`.

### Content assertions

- `sh -c 'for name in cli evaluation installation models testing_support tools topologies; do test ! -e "src/substrate/$name" || exit 1; done; test ! -e examples'`
- `sh -c '! grep -nE "substrate\.(cli|evaluation|installation|models|testing_support|tools|topologies)\b|\"/?examples\"" pyproject.toml'`
- `sh -c '! grep -n "OUTSIDE_LIBRARY\|_area" tests/test_structure.py'`
- The structure test fails for a folder beside the core's. The command puts the tree back and exits 0 only when pytest exits 1:

```
sh -c 'mkdir src/substrate/cli; echo "x = 1" > src/substrate/cli/stray.py; uv run --locked --extra dev --python 3.12 pytest -q tests/test_structure.py -k library_tree; code=$?; rm -r src/substrate/cli; test "$code" -eq 1'
```

### Command exit codes

- `uv lock --check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/check_package_names.py` returns 0
- `bash scripts/check_string_loads.sh` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py tests/test_public_api.py tests/test_guides_import.py tests/test_installed_public_examples.py tests/substrate_command_line/test_main_module.py` returns 0

## observation contract

`tests/test_installed_public_examples.py` builds the wheel, installs it in an empty environment, finds none of the old packages there, and runs the command `substrate`.

## rules

- 11: code nobody uses is deleted.
- 12: each module has one path.
- "The structure test" of the standard: the package's top level holds exactly the names in the project's target tree.

## done criteria

`src/substrate/` holds the core, `__main__.py` and nothing else, and no setting names a folder that is gone.

## notes

The two functions at old paths go with their folders: `tool_loop_topology`, which returned the class, and `prompt_environment` of `examples/`, which turned an old package's name into the new one.

`general computation imports no adapters` named the old packages alone since cards 014 and 061 moved them, so it forbade nothing that was left. It names the new ones now, and no module it lists imports one.

`OPEN_REASON`, which the plan's gate of pass 1 speaks of, left the structure test in that pass.

After this card substrate-ui installs substrate again: `bash scripts/release/install-local-substrate.sh` there, where card 851 has moved it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One change, the removal of the old paths, with what names them; one concept.
