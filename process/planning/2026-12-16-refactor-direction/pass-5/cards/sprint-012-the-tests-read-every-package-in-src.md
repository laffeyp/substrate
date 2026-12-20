---
id: 012
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 012 — the tests read every package in `src/`

## scope

`tests/test_structure.py` holds every package in `src/` to the rules for files, and compares each one beside `src/substrate/` with its tree in the form. A folder of `tests/` may be named for any of them. `conftest.py` clears stale bytecode in all of `src/`.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The packages that leave"
- `tests/test_structure.py`
- `conftest.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The two tests that compare `src/substrate/` and `examples/` with the form compare what they compare today.
- No assertion goes.

## artifact contract

### Files created

- none

### Files modified

- `tests/test_structure.py`
- `conftest.py`

### Edits

Line numbers are those of the files at `de6c351f`.

**`tests/test_structure.py`**, line 1. Old:

```python
"""Checks the library and the examples against the form file and the rules of python-form.md."""
```

New:

```python
"""Checks the installed packages against the form file and the rules of python-form.md."""
```

**`tests/test_structure.py`**, lines 5–8. Old:

```python
import ast
import builtins
import re
from pathlib import Path
```

New:

```python
import ast
import builtins
import re
from collections.abc import Iterable
from itertools import takewhile
from pathlib import Path
```

**`tests/test_structure.py`**, lines 29–33. Old:

```python
PACKAGE_DIR = ROOT / "src" / PACKAGE
EXAMPLES_DIR = ROOT / "examples"
PACKAGES = (PACKAGE_DIR, EXAMPLES_DIR)
TESTS_DIR = ROOT / "tests"
DATA_FOLDERS = {"records", "templates"}
```

New:

```python
PACKAGE_DIR = ROOT / "src" / PACKAGE
EXAMPLES_DIR = ROOT / "examples"
IN_SOURCE = sorted(path for path in ROOT.glob("src/*/") if any(path.rglob("*.py")))
BESIDE_THE_CORE = [path for path in IN_SOURCE if path != PACKAGE_DIR]
PACKAGES = (PACKAGE_DIR, *BESIDE_THE_CORE, EXAMPLES_DIR)
TESTS_DIR = ROOT / "tests"
DATA_FOLDERS = {"records", "templates", "tokenizers", "harness_streams"}
```

**`tests/test_structure.py`**, lines 58–80. Old:

```python
def _modules(package: Path) -> list[Path]:
    return [p for p in _files(package) if p.suffix == ".py"]


def _area(relative: str) -> str:
    return relative.split("/", 1)[0]


def _target_tree(heading: str) -> set[str]:
    section = FORM_FILE.read_text(encoding="utf-8").split(f"\n{heading}\n", 1)[1]
    files: set[str] = set()
    folders: list[str] = []
    for line in section.split("```", 2)[1].splitlines()[2:]:
        if not line.strip():
            continue
```

New:

```python
def _modules(package: Path) -> list[Path]:
    return [p for p in _files(package) if p.suffix == ".py"]


def _files_but_data(package: Path) -> set[str]:
    files = (Path(_relative(path)) for path in _files(package))
    return {file.as_posix() for file in files if DATA_FOLDERS.isdisjoint(file.parts)}


def _area(relative: str) -> str:
    return relative.split("/", 1)[0]


def _target_tree(heading: str) -> set[str]:
    section = FORM_FILE.read_text(encoding="utf-8").split(f"\n{heading}\n", 1)[1]
    return _listed_files(section.split("```", 2)[1].splitlines()[2:])


def _tree_beside_the_core(package: str) -> set[str]:
    form = FORM_FILE.read_text(encoding="utf-8")
    section = form.split("\n### The packages that leave\n", 1)[1]
    _, _, tree = section.partition(f"\n{package}/\n")
    return _listed_files(takewhile(lambda line: line.startswith(" "), tree.splitlines()))


def _listed_files(lines: Iterable[str]) -> set[str]:
    files: set[str] = set()
    folders: list[str] = []
    for line in lines:
        if not line.strip():
            continue
```

The rest of the loop, from `depth = …` to `return files`, stays as it is.

**`tests/test_structure.py`**, lines 122–130. Old:

```python
def test_examples_tree_is_the_target_tree() -> None:
    files = (Path(_relative(path)) for path in _files(EXAMPLES_DIR))
    actual = {file.as_posix() for file in files if DATA_FOLDERS.isdisjoint(file.parts)}
    assert actual == _target_tree("## The examples")


def test_test_folders_mirror_the_packages() -> None:
    areas = {path.name for path in PACKAGE_DIR.iterdir() if path.is_dir()} | {EXAMPLES_DIR.name}
    folders = {path.relative_to(TESTS_DIR).parts[0] for path in TESTS_DIR.glob("*/**/test_*.py")}
```

New:

```python
def test_examples_tree_is_the_target_tree() -> None:
    assert _files_but_data(EXAMPLES_DIR) == _target_tree("## The examples")


@pytest.mark.parametrize("package", BESIDE_THE_CORE, ids=_from_root)
def test_tree_beside_the_core_is_the_target_tree(package: Path) -> None:
    assert _files_but_data(package) == _tree_beside_the_core(package.name)


def test_test_folders_mirror_the_packages() -> None:
    parts = {path.name for path in PACKAGE_DIR.iterdir() if path.is_dir()}
    areas = parts | {package.name for package in PACKAGES}
    folders = {path.relative_to(TESTS_DIR).parts[0] for path in TESTS_DIR.glob("*/**/test_*.py")}
```

**`conftest.py`**, lines 22–23. Old:

```python
    pkg = Path(__file__).parent / "src" / "substrate"
    for pycache in pkg.rglob("__pycache__"):
```

New:

```python
    sources = Path(__file__).parent / "src"
    for pycache in sources.rglob("__pycache__"):
```

### Content assertions

- The test finds the packages, and reads a tree for each of the five that leave and none for a name the form does not hold:

```
uv run --locked --extra dev --python 3.12 python -c '
from tests.test_structure import EXAMPLES_DIR, PACKAGE_DIR, PACKAGES, _tree_beside_the_core
assert PACKAGES[0] == PACKAGE_DIR and PACKAGES[-1] == EXAMPLES_DIR
leaving = ("assays", "command_line", "language_models", "testing", "tools")
for name in leaving:
    assert {"__init__.py", "py.typed"} < _tree_beside_the_core(f"substrate_{name}"), name
assert "ollama/connection.py" in _tree_beside_the_core("substrate_language_models")
assert _tree_beside_the_core("substrate_assays") == {"__init__.py", "py.typed", "assay_format.py"}
assert _tree_beside_the_core("substrate_unknown") == set()
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/test_structure.py conftest.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/test_structure.py conftest.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior of the library.

## rules

- 11: the test finds the packages; no card that moves one adds its name.
- 12: the two kinds of block are read by one `_listed_files`, and the examples and the new packages leave out their data by one `_files_but_data`.
- 14: each function finds a block or reads one.

## done criteria

From the commit that makes a package beside `src/substrate/`, the test fails when that package has a file its tree does not list, or lacks one it lists.

## notes

A package counts as there when its folder holds a `.py` file, so one without an `__init__.py` is compared too, and a folder that holds only old bytecode is not. A package the form has no tree for is compared with an empty one, and fails.

Until card 013 makes the first package beside the core, the new test has no case, and pytest reports it as skipped for an empty parameter set. The run still exits 0.

`test_library_errors_share_the_base_class` reads only `src/substrate/`: the form says the errors of the packages that leave have no common base.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
