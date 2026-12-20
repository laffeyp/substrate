---
id: 012
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 012 — the tests read every package in `src/`

## scope

`tests/test_structure.py` applies the rules for files to every package in `src/`, and a folder of `tests/` may be named for any of them. `conftest.py` clears stale bytecode in all of `src/`.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/test_structure.py`
- `conftest.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The two tests that compare a tree with the form still read `src/substrate/` and `examples/`.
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

**`tests/test_structure.py`**, lines 29–31. Old:

```python
PACKAGE_DIR = ROOT / "src" / PACKAGE
EXAMPLES_DIR = ROOT / "examples"
PACKAGES = (PACKAGE_DIR, EXAMPLES_DIR)
```

New:

```python
PACKAGE_DIR = ROOT / "src" / PACKAGE
EXAMPLES_DIR = ROOT / "examples"
PACKAGES = (*sorted(init.parent for init in ROOT.glob("src/*/__init__.py")), EXAMPLES_DIR)
```

**`tests/test_structure.py`**, line 129. Old:

```python
    areas = {path.name for path in PACKAGE_DIR.iterdir() if path.is_dir()} | {EXAMPLES_DIR.name}
```

New:

```python
    parts = {path.name for path in PACKAGE_DIR.iterdir() if path.is_dir()}
    areas = parts | {package.name for package in PACKAGES}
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

- `uv run --locked --extra dev --python 3.12 python -c 'from tests.test_structure import PACKAGE_DIR, EXAMPLES_DIR, PACKAGES; assert PACKAGES[0] == PACKAGE_DIR and PACKAGES[-1] == EXAMPLES_DIR'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/test_structure.py conftest.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/test_structure.py conftest.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior of the library.

## rules

- 11: the test finds the packages; no card that moves one adds its name.

## done criteria

A package beside `src/substrate/` is held to the rules from the commit that makes it.

## notes

The form gives the new packages no tree of their own that the test could read; it says that their folders and modules are those of the packages they come from. `test_library_errors_share_the_base_class` reads only `src/substrate/`, and the form says the errors of the packages that leave have no common base.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
