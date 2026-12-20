---
id: 315
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 315 — each rule of a module has its test

## scope

In `tests/test_structure.py`, `test_module_follows_the_rules` becomes one test for each rule it holds a module to. A failure then names the rule and the module. What is asked of each module stays.

## prerequisites

- 012, 112, 161 (change the file)

## context_files

- `../standards/python-form.md`, "The structure test"
- `../sdd-kit-3/AGENTS.md`
- `tests/test_structure.py`, as card 161 leaves it
- `.githooks/pre-commit`, which runs it

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every assertion stays, and every module of `PACKAGES` is asked all that it was asked.
- `OUTSIDE_LIBRARY`, `PACKAGES`, `DATA_FOLDERS` and the functions that read the form stay as they are: later cards change `OUTSIDE_LIBRARY`.

## artifact contract

### Files created

- none

### Files modified

- `tests/test_structure.py`

### Edits

The imports. Old:

```python
from collections.abc import Iterable
from itertools import takewhile
from pathlib import Path
```

New:

```python
from collections.abc import Iterable
from functools import cache
from itertools import takewhile
from pathlib import Path
```

After `_modules`. Old:

```python
def _modules(package: Path) -> list[Path]:
    return [p for p in _files(package) if p.suffix == ".py"]
```

New:

```python
def _modules(package: Path) -> list[Path]:
    return [p for p in _files(package) if p.suffix == ".py"]


@cache
def _parsed(module: Path) -> ast.Module:
    return ast.parse(module.read_text(encoding="utf-8"))


MODULES = [module for package in PACKAGES for module in _modules(package)]
FACES = [module for module in MODULES if module.name == "__init__.py"]
```

In `_classes`. Old:

```python
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
```

New:

```python
        for node in ast.walk(_parsed(path))
```

From `def _lists_only_submodules(` to the end of the file. New:

```python
def _names_of_parts(module: Path) -> list[str]:
    return [part.removesuffix(".py") for part in Path(_relative(module)).parts]


def _is_submodule(face: Path, name: str) -> bool:
    return (face.parent / f"{name}.py").is_file() or (
        face.parent / name / "__init__.py"
    ).is_file()


def _lists_only_submodules(face: Path) -> bool:
    for node in _parsed(face).body:
        if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "__all__":
            names = ast.literal_eval(node.value)
            return bool(names) and all(_is_submodule(face, name) for name in names)
    return False


def _assigned_names(face: Path) -> set[str]:
    return {
        target.id
        for node in _parsed(face).body
        if isinstance(node, ast.Assign | ast.AnnAssign)
        for target in (node.targets if isinstance(node, ast.Assign) else [node.target])
        if isinstance(target, ast.Name)
    }


def _imports(face: Path) -> list[ast.Import | ast.ImportFrom]:
    return [node for node in _parsed(face).body if isinstance(node, ast.Import | ast.ImportFrom)]


@pytest.mark.parametrize("module", MODULES, ids=_from_root)
def test_no_module_has_a_catch_all_name(module: Path) -> None:
    assert [name for name in _names_of_parts(module) if name.strip("_") in CATCH_ALLS] == []


@pytest.mark.parametrize("module", MODULES, ids=_from_root)
def test_no_module_is_underscored(module: Path) -> None:
    underscored = [name for name in _names_of_parts(module) if name.startswith("_")]
    assert [name for name in underscored if not name.startswith("__")] == []


@pytest.mark.parametrize("module", MODULES, ids=_from_root)
def test_a_module_opens_with_a_description(module: Path) -> None:
    assert ast.get_docstring(_parsed(module))


@pytest.mark.parametrize("module", MODULES, ids=_from_root)
def test_the_description_of_a_module_cites_no_history(module: Path) -> None:
    assert HISTORY.findall(ast.get_docstring(_parsed(module)) or "") == []


@pytest.mark.parametrize("face", FACES, ids=_from_root)
def test_a_package_states_its_names(face: Path) -> None:
    assert "__all__" in _assigned_names(face)


@pytest.mark.parametrize("face", FACES, ids=_from_root)
def test_a_package_imports_its_names_unless_each_is_a_module_of_its_own(face: Path) -> None:
    assert _imports(face) or _lists_only_submodules(face)


@pytest.mark.parametrize("face", FACES, ids=_from_root)
def test_a_package_hides_none_of_its_modules(face: Path) -> None:
    modules = {path.stem for path in face.parent.iterdir() if path != face}
    imported = {
        alias.asname or alias.name
        for node in _imports(face)
        if isinstance(node, ast.ImportFrom) and node.module
        for alias in node.names
    }
    assert sorted(imported & modules) == []
```

Last, the format: `uv run --locked --extra dev --python 3.12 ruff format tests/test_structure.py`.

### Content assertions

- `sh -c '! grep -n "test_module_follows_the_rules" tests/test_structure.py'`
- A face with a type beside its `__all__`, and one whose `__all__` is empty, pass as they do today when they import something:

```
uv run --locked --extra dev --python 3.12 python -c '
import tempfile
from pathlib import Path
import tests.test_structure as structure
for stated in ("__all__: list[str] = [\"b\"]", "__all__ = []", "__all__ = [*a.__all__]"):
    face = Path(tempfile.mkdtemp()) / "__init__.py"
    face.write_text(f"import a\n\n{stated}\n")
    structure.test_a_package_states_its_names(face)
    structure.test_a_package_imports_its_names_unless_each_is_a_module_of_its_own(face)
'
```

- Each test still fails for what it forbids:

```
uv run --locked --extra dev --python 3.12 python -c '
import tempfile
from pathlib import Path
import tests.test_structure as structure
package = Path(tempfile.mkdtemp()) / "package"
package.mkdir()
structure.PACKAGES = (package,)
(package / "graph.py").write_text("x = 1\n")
wrong = {
    "utils/_hidden.py": ("test_no_module_is_underscored", "\"\"\"Says.\"\"\"\n"),
    "names.py": ("test_no_module_has_a_catch_all_name", "\"\"\"Says.\"\"\"\n"),
    "bare.py": ("test_a_module_opens_with_a_description", "x = 1\n"),
    "old.py": ("test_the_description_of_a_module_cites_no_history", "\"\"\"Made in sprint 12.\"\"\"\n"),
    "a/__init__.py": ("test_a_package_states_its_names", "from b import c\n"),
    "b/__init__.py": ("test_a_package_imports_its_names_unless_each_is_a_module_of_its_own", "__all__ = [\"c\"]\n"),
    "__init__.py": ("test_a_package_hides_none_of_its_modules", "from .graph import graph\n"),
}
for name, (test, text) in wrong.items():
    path = package / name
    path.parent.mkdir(exist_ok=True)
    path.write_text(text)
    try:
        getattr(structure, test)(path)
    except AssertionError:
        continue
    raise SystemExit(f"{test} passed {name}")
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/test_structure.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/test_structure.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 12: `cache` keeps one tree for each module, which eight tests now read.
- 14: `_assigned_names`, `_lists_only_submodules`, `_imports` and `_is_submodule` each answer one question.
- 21: the old test held seven rules under one name, and stopped at the first that failed.

## done criteria

A module that breaks two rules gives two failures, each named for its rule.

## notes

The two tests of `__all__` ask what the old one asked: that the name is assigned, with a type beside it or without, and that a face which imports nothing lists its own modules, at least one, in a plain assignment. What stands in the `__all__` of a face that imports something is not read.

The other tests of the file each check one thing, and stay.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
