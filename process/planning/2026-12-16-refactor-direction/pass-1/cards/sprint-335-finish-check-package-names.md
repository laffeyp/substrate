# Sprint 335 — finish `scripts/check_package_names.py`

---
id: 335
status: pending
phase: 1
pass_kind: architecture
---

## scope

`scripts/check_package_names.py` opens with one sentence saying what it checks, with its usage below and no plan section number.

## prerequisites

- none

## context_files

- `scripts/check_package_names.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `scripts/check_package_names.py`

### Invariants

- No line below the docstring changes.

## artifact contract

### Files created

- none

### Files modified

- `scripts/check_package_names.py`

### Edits

Lines 1–14, old:

```python
"""Plan section 7: nothing in src/substrate imports a name containing daemon, pane or substrate-ui.

import-linter cannot say this: its wildcards replace a whole module name, and `foo*` is not a
valid expression (import-linter 2.11, docs/contract_types/index.md, "Wildcards"). So the rule is
this script, which parses every tracked .py file under src/substrate (listed by `git ls-files`,
read from the index with `git show :<path>`, never from the working tree) and reports each import
whose dotted name has a part containing one of the names.
`from pkg import name` counts as an import of `pkg.name` when `pkg.name` is a tracked module.

BASELINE holds the imports that exist today; it is empty. An entry that no longer matches an
import fails the check, so the baseline can only shrink.

Usage: check_package_names.py   (exit 1 and print file:line for each import not in the baseline)
"""
```

New:

```python
"""Checks that nothing in src/substrate imports a name containing daemon, pane or substrate-ui.

Usage:
    uv run python scripts/check_package_names.py

It takes no arguments. It reads every .py file tracked under src/substrate as the git index holds
it, not as the working tree does, prints the file and line of each such import that `BASELINE` does
not list and each `BASELINE` entry that matches no import, and exits 1 when it prints any.
"""
```

### Content assertions

- `grep -qxF '"""Checks that nothing in src/substrate imports a name containing daemon, pane or substrate-ui.' scripts/check_package_names.py` returns 0
- `grep -qxF '    uv run python scripts/check_package_names.py' scripts/check_package_names.py` returns 0
- `sh -c '! grep -q "Plan section" scripts/check_package_names.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check scripts/check_package_names.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/check_package_names.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml scripts/check_package_names.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/check_package_names.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The script opens with its sentence and still passes on the repository.

## notes

No test covers the script. The commit hook and CI run it, so the card runs it in place of `py_compile`. It exits 0 today.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
