---
id: 301
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 301 — the gate of package names names its steps

## scope

`main` of `scripts/check_package_names.py` lists the files, reads the imports and compares them with the baseline through one function each. What the gate reads, prints and returns stays.

## prerequisites

- 011 (changes the folder the gate reads)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/check_package_names.py`, as card 011 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The gate reads the git index, prints the same lines in the same order, exits 1 when it prints any and 0 otherwise.
- Its name and place stay: the commit hook and CI run it by path.

## artifact contract

### Files created

- none

### Files modified

- `scripts/check_package_names.py`

### Edits

The imports stay unchanged.

Old:

```python
BASELINE: frozenset[tuple[str, str]] = frozenset()


def _run_git(*arguments: str) -> str:
```

New:

```python
BASELINE: frozenset[tuple[str, str]] = frozenset()


class ForbiddenImport:
    def __init__(self, path: str, line: int, module: str) -> None:
        self._path = path
        self._line = line
        self._module = module

    @property
    def path(self) -> str:
        return self._path

    @property
    def line(self) -> int:
        return self._line

    @property
    def module(self) -> str:
        return self._module


def _run_git(*arguments: str) -> str:
```

The whole of `main`, from `def main() -> int:` to `return 1 if failures else 0`, as card 011 leaves it. Old:

```python
def main() -> int:
    root = _run_git("rev-parse", "--show-toplevel").strip()
    tracked = [
        name
        for name in _run_git("-C", root, "ls-files", "-z", "--", PACKAGE_DIR).split("\0")
        if name.endswith(".py")
    ]
    if not tracked:
        print(f"check_package_names: no tracked .py file under {PACKAGE_DIR}")
        return 1
    known = frozenset(_module_name(name) for name in tracked)
    seen: set[tuple[str, str]] = set()
    failures: list[str] = []
    for name in tracked:
        source = _indexed_source(root, name)
        for lineno, dotted in _imported_modules(ast.parse(source, name), name, known):
            if not _has_forbidden_part(dotted):
                continue
            seen.add((name, dotted))
            if (name, dotted) not in BASELINE:
                failures.append(f"{name}:{lineno}: imports {dotted}")
    failures.extend(
        f"BASELINE entry matches no import: {name} -> {dotted}"
        for name, dotted in sorted(BASELINE - seen)
    )
    for line in failures:
        print(line)
    if failures:
        print("  ^^ nothing in src imports a name containing daemon, pane or substrate-ui.")
    return 1 if failures else 0
```

New:

```python
def _tracked_modules(root: str) -> list[str]:
    listed = _run_git("-C", root, "ls-files", "-z", "--", PACKAGE_DIR)
    return [path for path in listed.split("\0") if path.endswith(".py")]


def _forbidden_imports(root: str, paths: list[str]) -> list[ForbiddenImport]:
    known = frozenset(_module_name(path) for path in paths)
    return [
        ForbiddenImport(path, line, module)
        for path in paths
        for line, module in _imported_modules(
            ast.parse(_indexed_source(root, path), path), path, known
        )
        if _has_forbidden_part(module)
    ]


def _problems(found: list[ForbiddenImport]) -> list[str]:
    seen = {(each.path, each.module) for each in found}
    return [
        *(
            f"{each.path}:{each.line}: imports {each.module}"
            for each in found
            if (each.path, each.module) not in BASELINE
        ),
        *(
            f"BASELINE entry matches no import: {path} -> {module}"
            for path, module in sorted(BASELINE - seen)
        ),
    ]


def main() -> int:
    root = _run_git("rev-parse", "--show-toplevel").strip()
    paths = _tracked_modules(root)
    if not paths:
        print(f"check_package_names: no tracked .py file under {PACKAGE_DIR}")
        return 1
    problems = _problems(_forbidden_imports(root, paths))
    if not problems:
        return 0
    for problem in problems:
        print(problem)
    print("  ^^ nothing in src imports a name containing daemon, pane or substrate-ui.")
    return 1
```

Last, the format: `uv run --locked --extra dev --python 3.12 ruff format scripts/check_package_names.py`.

### Content assertions

- The gate still finds an import it forbids, and a baseline entry that matches none:

```
uv run --locked --extra dev --python 3.12 python -c '
import ast
from scripts import check_package_names as gate
tree = ast.parse("import daemon.paths\nfrom . import pane_rules")
known = frozenset({"substrate.pane_rules"})
found = gate._imported_modules(tree, "src/substrate/a.py", known)
assert [module for _, module in found] == ["daemon.paths", "substrate", "substrate.pane_rules"]
gate.BASELINE = frozenset({("src/b.py", "gone.pane")})
assert gate._problems([gate.ForbiddenImport("src/a.py", 3, "daemon.paths")]) == [
    "src/a.py:3: imports daemon.paths",
    "BASELINE entry matches no import: src/b.py -> gone.pane",
]
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check scripts/check_package_names.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/check_package_names.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/check_package_names.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 14: `main` names the steps and prints; each step answers one question.
- 16: an import that breaks the rule is a `ForbiddenImport`, where it was a pair and a string.
- 12: it uses `_run_git`, `_indexed_source`, `_module_name`, `_imported_modules` and `_has_forbidden_part` as they stand.

## done criteria

What the gate finds is worked out by functions that print nothing.

## notes

E5 correction, 2026-12-20: the first stop found a new NamedTuple without a visible constructor. `ForbiddenImport` is an ordinary class with an explicit constructor and read-only properties under rule 15. Its only consumers read those three fields; none unpacks, indexes or compares the object as a tuple. The gate's printed lines and exit codes are unchanged.

`_imported_modules` and the four small helpers were read and break no rule.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
