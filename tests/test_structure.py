"""Checks the installed packages against the form file and the rules of python-form.md."""

from __future__ import annotations

import ast
import builtins
import re
from collections.abc import Iterable
from itertools import takewhile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "substrate"
FORM_FILE = ROOT / "process/planning/2026-12-16-refactor-direction/FORM-substrate.md"
ERROR_BASE = "SubstrateError"
OUTSIDE_LIBRARY: frozenset[str] = frozenset(
    {
        "cli",
        "conformance",
        "evaluation",
        "installation",
        "models",
        "testing_support",
        "tools",
        "topologies",
    }
)

PACKAGE_DIR = ROOT / "src" / PACKAGE
EXAMPLES_DIR = ROOT / "examples"
IN_SOURCE = sorted(path for path in ROOT.glob("src/*/") if any(path.rglob("*.py")))
BESIDE_THE_CORE = [path for path in IN_SOURCE if path != PACKAGE_DIR]
PACKAGES = (PACKAGE_DIR, *BESIDE_THE_CORE, EXAMPLES_DIR)
TESTS_DIR = ROOT / "tests"
DATA_FOLDERS = {"records", "templates", "tokenizers", "harness_streams"}
OTHER_TEST_FOLDERS = {"support", "scripts"}
CATCH_ALLS = {"names", "limits", "constants", "common", "misc", "support"}
ERROR_MODULES = {"exceptions.py", "exc.py"}
EMPTY_BY_STANDARD = {"py.typed"}
HISTORY = re.compile(
    r"(?i:\b(?:stage|sprint|round|wave) ?[0-9]|decision #|amendment)"
    r"|§|\br[0-9]+:|\b[Cc]ard [A-Z]?[0-9]|\bK[0-9]+\b|\b[A-Z]-[A-Z]+-[0-9]+|\bD-[0-9]+|\(\)\."
)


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
        depth = (len(line) - len(line.lstrip())) // 2 - 1
        name = line.split()[0]
        del folders[depth:]
        if name.endswith("/"):
            folders.append(name.rstrip("/"))
        else:
            files.add("/".join([*folders, name]))
    return files


def _base_names(node: ast.ClassDef) -> set[str]:
    return {b.id if isinstance(b, ast.Name) else getattr(b, "attr", "") for b in node.bases}


def _classes(package: Path) -> list[tuple[str, ast.ClassDef]]:
    return [
        (_relative(path), node)
        for path in _modules(package)
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
        if isinstance(node, ast.ClassDef)
    ]


def _descendants(classes: list[tuple[str, ast.ClassDef]], roots: set[str]) -> set[str]:
    known = set(roots)
    while True:
        grown = known | {node.name for _, node in classes if _base_names(node) & known}
        if grown == known:
            return known
        known = grown


BUILTIN_ERRORS = {
    name
    for name, value in vars(builtins).items()
    if isinstance(value, type) and issubclass(value, BaseException)
}


def test_library_tree_is_the_target_tree() -> None:
    target = _target_tree("## The target tree")
    actual = {_relative(path) for path in _files(PACKAGE_DIR)}
    expected = {f for f in target if _area(f) not in OUTSIDE_LIBRARY}
    library = {f for f in actual if _area(f) not in OUTSIDE_LIBRARY}
    missing = sorted((expected - library) | (target - expected - actual))
    assert not missing, f"missing: {missing}"
    assert not library - expected, f"not in the form: {sorted(library - expected)}"


def test_examples_tree_is_the_target_tree() -> None:
    assert _files_but_data(EXAMPLES_DIR) == _target_tree("## The examples")


@pytest.mark.parametrize("package", BESIDE_THE_CORE, ids=_from_root)
def test_tree_beside_the_core_is_the_target_tree(package: Path) -> None:
    assert _files_but_data(package) == _tree_beside_the_core(package.name)


def test_test_folders_mirror_the_packages() -> None:
    parts = {path.name for path in PACKAGE_DIR.iterdir() if path.is_dir()}
    areas = parts | {package.name for package in PACKAGES}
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
    errors = _descendants(classes, BUILTIN_ERRORS)
    stray = [
        f"{where}: {node.name}"
        for where, node in classes
        if node.name in errors and Path(where).name not in ERROR_MODULES
    ]
    assert stray == []


def test_library_errors_share_the_base_class() -> None:
    classes = _classes(PACKAGE_DIR)
    errors = _descendants(classes, BUILTIN_ERRORS)
    based = _descendants(classes, {ERROR_BASE})
    unbased = [
        f"{where}: {node.name}"
        for where, node in classes
        if _area(where) not in OUTSIDE_LIBRARY and node.name in errors - based
    ]
    assert unbased == []


def _lists_only_submodules(init: Path, tree: ast.Module) -> bool:
    for node in tree.body:
        if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "__all__":
            names = ast.literal_eval(node.value)
            return bool(names) and all(
                (init.parent / f"{name}.py").is_file()
                or (init.parent / name / "__init__.py").is_file()
                for name in names
            )
    return False


@pytest.mark.parametrize(
    "module", [module for package in PACKAGES for module in _modules(package)], ids=_from_root
)
def test_module_follows_the_rules(module: Path) -> None:
    for part in Path(_relative(module)).parts:
        name = part.removesuffix(".py")
        assert name.strip("_") not in CATCH_ALLS, f"{part} is a catch-all name (rule 7)"
        assert not name.startswith("_") or name.startswith("__"), f"{part} is underscored (rule 2)"
    tree = ast.parse(module.read_text(encoding="utf-8"))
    docstring = ast.get_docstring(tree)
    assert docstring, "no module docstring (rule 8)"
    assert not HISTORY.search(docstring), "the docstring cites history (rule 8)"
    if module.name == "__init__.py":
        assigned = {
            target.id
            for node in tree.body
            if isinstance(node, ast.Assign | ast.AnnAssign)
            for target in (node.targets if isinstance(node, ast.Assign) else [node.target])
            if isinstance(target, ast.Name)
        }
        imports = [n for n in tree.body if isinstance(n, ast.Import | ast.ImportFrom)]
        assert "__all__" in assigned, "the package does not state its names (rule 5)"
        assert imports or _lists_only_submodules(module, tree), (
            "the package neither imports its names nor lists only submodules (rule 5)"
        )
        submodules = {p.stem for p in module.parent.iterdir() if p.name != "__init__.py"}
        hidden = {
            alias.asname or alias.name
            for node in imports
            if isinstance(node, ast.ImportFrom) and node.module
            for alias in node.names
        } & submodules
        assert not hidden, f"the package hides its own modules {sorted(hidden)} (rule 5)"
