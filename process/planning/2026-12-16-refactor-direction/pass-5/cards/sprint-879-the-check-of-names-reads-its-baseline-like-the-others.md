---
id: 879
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 879 — the checks of names and of sizes read their baselines like the third

*Committed in substrate-ui.*

## scope

`check_names.py` and `check_file_size.py` read and write their baselines through `baselines/entries.py`, and each finds its problems in functions that return them. What they find, print and return stays.

## prerequisites

- 877, 878

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/checks/check_names.py`
- `scripts/checks/check_file_size.py`
- `scripts/checks/baselines/entries.py`, as card 878 leaves it
- `tests/test_check_baseline_gates.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Both checks, their `--update`, and `check_names.py --retired WORDS FOLDER...` keep their output, on both streams, its order and their exit codes.
- `BASELINE`, `main`, `findings`, `abbreviated` and `file_size` keep their names, which the tests use.

## artifact contract

### Files created

- none

### Files modified

- `scripts/checks/check_names.py`
- `scripts/checks/check_file_size.py`

### Edits

1. **`scripts/checks/check_names.py`**. Old:

```python
from baselines.entries import entries_without_files, merged
from source_files import absolute, source_files
```

New:

```python
from baselines.entries import (
    entries_without_files,
    files_over_baseline,
    merged,
    read_counts,
    write_baseline,
)
from source_files import absolute, source_files
```

After the line of `NAME`, a new one:

```python
OWN_REPOSITORY = "substrate-ui"
```

The functions `report_retired` and `main`, whole. New:

```python
def stands_in(relative: str, folders: list[str]) -> bool:
    return any(
        relative == folder or relative.startswith(f"{folder.rstrip('/')}/") for folder in folders
    )


def names_with_retired_words(retired: frozenset[str], folders: list[str]) -> list[str]:
    found = []
    for path in source_files():
        relative = Path(*path.parts[1:]).as_posix()
        if path.parts[0] == OWN_REPOSITORY and stands_in(relative, folders):
            found += [f"{relative}:{line} {name}" for line, name in retired_findings(path, retired)]
    return found


def report_retired(words: str, folders: list[str]) -> None:
    retired = frozenset(word.lower() for word in words.split(",") if word)
    found = names_with_retired_words(retired, folders)
    for line in found:
        print(line)
    print(f"check_names: {len(found)} names hold a retired word", file=sys.stderr)


def main(arguments: list[str]) -> int:
    if "--retired" in arguments:
        position = arguments.index("--retired")
        report_retired(arguments[position + 1], arguments[position + 2 :])
        return 0
    found = {path.as_posix(): findings(path) for path in source_files()}
    if "--update" in arguments:
        write_baseline(BASELINE, {path: len(names) for path, names in found.items() if names})
    held = merged(NAME, read_counts(BASELINE))
    problems = entries_without_files(held) + files_over_baseline(held, found, "abbreviated names")
    for problem in problems:
        print(problem)
    if not problems:
        print(f"check_names: {sum(held.values())} findings in {len(held)} files held")
    return 1 if problems else 0
```

2. **`scripts/checks/check_file_size.py`**, its imports. Old:

```python
import json
import math
import sys
from pathlib import Path

from baselines.entries import entries_without_files, merged
from source_files import absolute, source_files
```

New:

```python
import math
import sys
from pathlib import Path

from baselines.entries import entries_without_files, merged, read_counts, write_baseline
from source_files import absolute, source_files
```

The line `def stale(held: dict[str, int], current: dict[str, int]) -> list[str]:` becomes:

```python
def held_too_high(held: dict[str, int], current: dict[str, int]) -> list[str]:
```

The function `main`, whole, with one function before it. New:

```python
def over_the_limit(held: dict[str, int], current: dict[str, int]) -> list[str]:
    problems = []
    for path, size in sorted(current.items()):
        if path not in held:
            problems.append(f"{path}: {size} lines at {COLUMNS} columns, over {LIMIT}")
        elif size > held[path]:
            problems.append(f"{path}: {size} lines at {COLUMNS} columns, baseline {held[path]}")
    return problems


def main(arguments: list[str]) -> int:
    current = oversized()
    if "--update" in arguments:
        write_baseline(BASELINE, current)
    held = merged(NAME, read_counts(BASELINE))
    problems = [
        *entries_without_files(held),
        *held_too_high(held, current),
        *over_the_limit(held, current),
    ]
    for problem in problems:
        print(problem)
    if not problems:
        print(f"check_file_size: {len(held)} files over {LIMIT} held in the baseline")
    return 1 if problems else 0
```

3. The format:

```
uv run --project . ruff format scripts/checks/check_names.py scripts/checks/check_file_size.py
```

### Content assertions

- For each check, the old and the new say and write the same with the same exit code over both repositories: with the baseline as it is, with one that holds nothing, and after `--update`. `check_names.py` also agrees on retired words:

```
bash -c '
set -eu
kept=$(mktemp -d)
trap "rm -f scripts/checks/before.py; git checkout HEAD -- scripts/checks/baselines" EXIT
for pair in names:names file_size:file_size; do
  check="scripts/checks/check_${pair%%:*}.py"
  baseline="scripts/checks/baselines/${pair##*:}.json"
  git show "HEAD:$check" > scripts/checks/before.py
  compare() {
    (set +e; uv run --project . python scripts/checks/before.py "$@"; echo "exit $?") > "$kept/old" 2>&1
    cp "$baseline" "$kept/old.json"
    (set +e; uv run --project . python "$check" "$@"; echo "exit $?") > "$kept/new" 2>&1
    cmp "$kept/old" "$kept/new"; cmp "$kept/old.json" "$baseline"
  }
  compare
  if [ "$check" = scripts/checks/check_names.py ]; then
    compare --retired daemon,legacy backend harness/
    compare --retired none backend
  fi
  printf "{}\n" > "$baseline"
  compare
  grep -q "exit 1" "$kept/new"
  compare --update
done
'
```

### Command exit codes

- `uv run --project . ruff check scripts/checks` returns 0
- `uv run --project . ruff format --check scripts/checks` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/checks/check_names.py scripts/checks/check_file_size.py` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `bash -c 'set +e; out=$(uv run --project . python scripts/checks/check_file_size.py); code=$?; set -e; test "$code" -eq 1; test "$out" = "substrate/research/scripts/assay_swebench_confirmatory.py: 517 lines at 100 columns, over 500"'` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/test_check_baseline_gates.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: existing parts used: `read_counts`, `write_baseline`, `files_over_baseline`, `merged`, `entries_without_files`.
- 14 and 18: each rule is a function that takes values and returns its problems; `main` reads and prints.
- 17: `stale` named the state of an entry and not what is wrong with it.

## done criteria

The assertion passes: the old checks and the new ones agree in every case.

## notes

`before.py` is never added to git, so neither check reads it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
