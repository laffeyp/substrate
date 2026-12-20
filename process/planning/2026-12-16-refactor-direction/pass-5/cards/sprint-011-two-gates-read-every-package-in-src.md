---
id: 011
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 011 — two gates read every package in `src/`

## scope

`scripts/check_package_names.py` and `scripts/check_string_loads.sh` read every Python file under `src/`, so a package that leaves `src/substrate/` for a place beside it is still checked.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/check_package_names.py`
- `scripts/check_string_loads.sh`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Both scripts still exit 1 when they find no file, and still read the git index.
- `src/substrate/cli/` is still the one place where a module may be loaded by a name in a string.

## artifact contract

### Files created

- none

### Files modified

- `scripts/check_package_names.py`
- `scripts/check_string_loads.sh`

### Edits

Line numbers are those of the files at `de6c351f`.

**`scripts/check_package_names.py`**, lines 1–8. Old:

```python
"""Checks that nothing in src/substrate imports a name containing daemon, pane or substrate-ui.

Usage:
    uv run python scripts/check_package_names.py

It takes no arguments. It reads every .py file tracked under src/substrate as the git index holds
it, not as the working tree does, prints the file and line of each such import that `BASELINE` does
not list and each `BASELINE` entry that matches no import, and exits 1 when it prints any.
```

New:

```python
"""Checks that nothing in src imports a name containing daemon, pane or substrate-ui.

Usage:
    uv run python scripts/check_package_names.py

It takes no arguments. It reads every .py file tracked under src as the git index holds it, not as
the working tree does, prints the file and line of each such import that `BASELINE` does not list
and each `BASELINE` entry that matches no import, and exits 1 when it prints any.
```

**`scripts/check_package_names.py`**, line 18. Old:

```python
PACKAGE_DIR = "src/substrate"
```

New:

```python
PACKAGE_DIR = "src"
```

**`scripts/check_package_names.py`**, lines 87–89. Old:

```python
        print(
            "  ^^ nothing in src/substrate imports a name containing daemon, pane or substrate-ui."
        )
```

New:

```python
        print("  ^^ nothing in src imports a name containing daemon, pane or substrate-ui.")
```

**`scripts/check_string_loads.sh`**, lines 10–14. Old:

```bash
FILES="$(git ls-files -- 'src/substrate/*.py' ':(exclude)src/substrate/cli')"
if [ -z "$FILES" ]; then
  echo "check_string_loads: no tracked .py file under src/substrate outside cli/"
  exit 1
fi
```

New:

```bash
FILES="$(git ls-files -- 'src/*.py' ':(exclude)src/substrate/cli')"
if [ -z "$FILES" ]; then
  echo "check_string_loads: no tracked .py file under src outside src/substrate/cli/"
  exit 1
fi
```

**`scripts/check_string_loads.sh`**, line 16. Old:

```bash
HITS="$(git grep --cached -nE "$RE" -- 'src/substrate/*.py' ':(exclude)src/substrate/cli')"
```

New:

```bash
HITS="$(git grep --cached -nE "$RE" -- 'src/*.py' ':(exclude)src/substrate/cli')"
```

### Content assertions

- `sh -c '! grep -n "src/substrate" scripts/check_package_names.py'`
- `sh -c '! grep -n "src/substrate/\*" scripts/check_string_loads.sh'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check scripts/check_package_names.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/check_package_names.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/check_package_names.py` returns 0
- `bash scripts/check_string_loads.sh` returns 0

## observation contract

None; the card changes no behavior of the library.

## rules

- 11: the two gates know one folder, `src/`, and not which packages are in it.

## done criteria

No later move of a package changes either gate, but the one that moves the command line, which changes the folder left out.

## notes

`_module_name` drops the first part of a path, which is `src` for every package, so it needs no change. At `de6c351f` `src/` holds `substrate/` alone, so both gates read the same files as before. The other steps of the commit hook and of CI name `src/` or no path, and do not change.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
