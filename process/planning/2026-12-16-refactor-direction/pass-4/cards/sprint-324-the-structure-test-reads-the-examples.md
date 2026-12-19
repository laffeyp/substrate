---
id: 324
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 324 — the structure test reads the examples

## scope

`tests/test_structure.py` compares `examples/` with its tree in the form, and applies to its modules the rules it applies to the library's.

## prerequisites

- 321, 322, 323 (the list, the guide and the tree)
- 261 (removes `tests/examples/spec_references/`, which is named for no example)

## context_files

- `../standards/python-form.md`, "The structure test"
- `../sdd-kit-3/AGENTS.md`
- `tests/test_structure.py`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, as card 323 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The library is checked for everything it was checked for.
- `examples/` is not asked for `SubstrateError`, the library's error base.

## artifact contract

### Files created

- none

### Files modified

- `tests/test_structure.py`

### Edits

Line numbers are those of the file at `2a33cd0b`. No earlier card of the pass changes it.

**`tests/test_structure.py`**, line 3. Old:

```python
"""Checks the shape of a package against its form file and the rules of python-form.md."""
```

New:

```python
"""Checks the library and the examples against the form file and the rules of python-form.md."""
```

**`tests/test_structure.py`**, line 31. Old:

```python
TESTS_DIR = ROOT / "tests"
```

New:

```python
EXAMPLES_DIR = ROOT / "examples"
PACKAGES = (PACKAGE_DIR, EXAMPLES_DIR)
TESTS_DIR = ROOT / "tests"
DATA_FOLDERS = {"records", "templates"}
```

**`tests/test_structure.py`**, lines 42–61. Old:

```python
def _relative(path: Path) -> str:
    return path.relative_to(PACKAGE_DIR).as_posix()


def _files() -> list[Path]:
    found = (p for p in PACKAGE_DIR.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    return sorted(found)


def _modules() -> list[Path]:
    return [p for p in _files() if p.suffix == ".py"]


def _area(relative: str) -> str:
    return relative.split("/", 1)[0]


def _target_tree() -> set[str]:
    section = FORM_FILE.read_text(encoding="utf-8").split("## The target tree", 1)[1]
```

New:

```python
def _relative(path: Path) -> str:
    package = next(package for package in PACKAGES if path.is_relative_to(package))
    return path.relative_to(package).as_posix()


def _from_root(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def _files(package: Path) -> list[Path]:
    found = (p for p in package.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    return sorted(found)


def _modules(package: Path) -> list[Path]:
    return [p for p in _files(package) if p.suffix == ".py"]


def _area(relative: str) -> str:
    return relative.split("/", 1)[0]


def _target_tree(heading: str) -> set[str]:
    section = FORM_FILE.read_text(encoding="utf-8").split(f"\n{heading}\n", 1)[1]
```

**`tests/test_structure.py`**, the start of `_classes`. Old:

```python
def _classes() -> list[tuple[str, ast.ClassDef]]:
    return [
        (_relative(path), node)
        for path in _modules()
```

New:

```python
def _classes(package: Path) -> list[tuple[str, ast.ClassDef]]:
    return [
        (_relative(path), node)
        for path in _modules(package)
```

**`tests/test_structure.py`**, the first two lines of `test_library_tree_is_the_target_tree`. Old:

```python
    target = _target_tree()
    actual = {_relative(path) for path in _files()}
```

New:

```python
    target = _target_tree("## The target tree")
    actual = {_relative(path) for path in _files(PACKAGE_DIR)}
```

**`tests/test_structure.py`**, from `test_test_folders_mirror_the_package` to the first line of `test_errors_live_in_errors_modules`. Old:

```python
def test_test_folders_mirror_the_package() -> None:
    areas = {path.name for path in PACKAGE_DIR.iterdir() if path.is_dir()}
    folders = {path.relative_to(TESTS_DIR).parts[0] for path in TESTS_DIR.glob("*/**/test_*.py")}
    assert sorted(folders - areas - OTHER_TEST_FOLDERS) == []


def test_no_file_is_empty() -> None:
    empty = [_relative(p) for p in _files() if not p.stat().st_size]
    assert [f for f in empty if f not in EMPTY_BY_STANDARD] == []


def test_errors_live_in_errors_modules() -> None:
    classes = _classes()
```

New:

```python
def test_examples_tree_is_the_target_tree() -> None:
    files = (Path(_relative(path)) for path in _files(EXAMPLES_DIR))
    actual = {file.as_posix() for file in files if DATA_FOLDERS.isdisjoint(file.parts)}
    assert actual == _target_tree("## The examples")


def test_test_folders_mirror_the_packages() -> None:
    areas = {path.name for path in PACKAGE_DIR.iterdir() if path.is_dir()} | {EXAMPLES_DIR.name}
    folders = {path.relative_to(TESTS_DIR).parts[0] for path in TESTS_DIR.glob("*/**/test_*.py")}
    assert sorted(folders - areas - OTHER_TEST_FOLDERS) == []


def test_the_tests_of_an_example_are_in_the_folder_of_its_name() -> None:
    examples = {path.name for path in EXAMPLES_DIR.iterdir() if path.is_dir()}
    folders = {path.parent.name for path in (TESTS_DIR / "examples").glob("*/test_*.py")}
    assert sorted(folders - examples) == []


@pytest.mark.parametrize("package", PACKAGES, ids=_from_root)
def test_no_file_is_empty(package: Path) -> None:
    empty = [_relative(p) for p in _files(package) if not p.stat().st_size]
    assert [f for f in empty if f not in EMPTY_BY_STANDARD] == []


@pytest.mark.parametrize("package", PACKAGES, ids=_from_root)
def test_errors_live_in_errors_modules(package: Path) -> None:
    classes = _classes(package)
```

**`tests/test_structure.py`**, the start of `test_library_errors_share_the_base_class`. Old:

```python
def test_library_errors_share_the_base_class() -> None:
    classes = _classes()
```

New:

```python
def test_library_errors_share_the_base_class() -> None:
    classes = _classes(PACKAGE_DIR)
```

**`tests/test_structure.py`**, the decorator of `test_module_follows_the_rules`. Old:

```python
@pytest.mark.parametrize("module", _modules(), ids=_relative)
```

New:

```python
@pytest.mark.parametrize(
    "module", [module for package in PACKAGES for module in _modules(package)], ids=_from_root
)
```

### Content assertions

- `sh -c 'uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --collect-only -q | grep -q "test_module_follows_the_rules.examples/debate/topology.py"'`
- A module the form does not name is refused:

```
sh -c 'cp examples/debate/topology.py examples/debate/stray.py
uv run --locked --extra dev --python 3.12 pytest -q tests/test_structure.py -k examples_tree; code=$?
rm examples/debate/stray.py; test "$code" -eq 1'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/test_structure.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/test_structure.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

The second assertion is the observation: the test fails on a module that is in no tree.

## rules

- 4, 5, 6, 7, 8 and 10 are checked for `examples/` as for the library.
- 12: one reader of a tree serves both, and one check of a module.
- 14: the functions take the package they read; none has a flag for which it is.

## done criteria

The structure test, which the commit hook runs, holds `examples/` to the form.

## notes

The library's error base is not asked of the examples: the form says that of "the packages that leave", and an example's error, `ScoringError`, is its own.

`test_test_folders_mirror_the_packages` names `examples` itself, because pass 5 deletes `src/substrate/examples/` and `tests/examples/` stays.

The test was typed in the scratchpad and run there over the files the cards quote, with the tree of card 323: the 114 checks of `examples/` pass.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is the second assertion.
- [x] One file, one concept.
