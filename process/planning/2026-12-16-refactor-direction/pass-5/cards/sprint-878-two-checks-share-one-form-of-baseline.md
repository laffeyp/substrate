---
id: 878
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 878 — a file is held to its baseline by one rule

*Committed in substrate-ui.*

## scope

The rule that a file holds no more findings than its baseline allows stands in `baselines/entries.py`, and `check_private_imports.py` uses it and reads and writes its baseline there. What the check finds, prints and returns stays. Card 879 brings `check_names.py` to the same rule.

## prerequisites

- 877

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/checks/check_private_imports.py`
- `scripts/checks/check_names.py`, its `main`, which holds the same rule
- `scripts/checks/baselines/entries.py`, as card 877 leaves it
- `tests/test_check_baseline_gates.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The check and its `--update` keep their output, its order and their exit codes.
- `BASELINE`, `main`, `findings` and `private` keep their names, which the tests use.

## artifact contract

### Files created

- none

### Files modified

- `scripts/checks/baselines/entries.py`
- `scripts/checks/check_private_imports.py`

### Edits

1. **`scripts/checks/baselines/entries.py`**, its docstring. Old:

```python
"""The baselines of the checks: each shared file, with the changes of `entries/<card>.json` applied
over it."""
```

New:

```python
"""The baselines of the checks: each shared file, with the changes of `entries/<card>.json` applied
over it, and the rule that holds a file to its count."""
```

At its end, a new function:

```python
def files_over_baseline(
    held: dict[str, int], found: dict[str, list[tuple[int, str]]], what: str
) -> list[str]:
    problems = []
    for path, findings in sorted(found.items()):
        allowed = held.get(path, 0)
        if len(findings) > allowed:
            problems.append(f"{path}: {len(findings)} {what}, baseline {allowed}")
            problems.extend(f"  {path}:{line} {text}" for line, text in findings)
    return problems
```

2. **`scripts/checks/check_private_imports.py`**, its imports. Old:

```python
import ast
import json
import sys
from pathlib import Path

from baselines.entries import entries_without_files, merged
from source_files import absolute, source_files
```

New:

```python
import ast
import sys
from pathlib import Path

from baselines.entries import (
    entries_without_files,
    files_over_baseline,
    merged,
    read_counts,
    write_baseline,
)
from source_files import absolute, source_files
```

The function `main`, whole. New:

```python
def main(arguments: list[str]) -> int:
    found = {path.as_posix(): findings(path) for path in source_files() if path.suffix == ".py"}
    if "--update" in arguments:
        write_baseline(BASELINE, {path: len(uses) for path, uses in found.items() if uses})
    held = merged(NAME, read_counts(BASELINE))
    problems = entries_without_files(held) + files_over_baseline(held, found, "private imports")
    for problem in problems:
        print(problem)
    if not problems:
        print(f"check_private_imports: {sum(held.values())} findings in {len(held)} files held")
    return 1 if problems else 0
```

3. The format:

```
uv run --project . ruff format scripts/checks/baselines/entries.py scripts/checks/check_private_imports.py
```

### Content assertions

- The old check and the new one say and write the same with the same exit code over both repositories: with the baseline as it is, with one that holds nothing, and after `--update`:

```
bash -c '
set -eu
kept=$(mktemp -d)
baseline=scripts/checks/baselines/private_imports.json
git show HEAD:scripts/checks/check_private_imports.py > scripts/checks/before.py
trap "rm -f scripts/checks/before.py; git checkout HEAD -- $baseline" EXIT
compare() {
  (set +e; uv run --project . python scripts/checks/before.py "$@"; echo "exit $?") > "$kept/old" 2>&1
  cp "$baseline" "$kept/old.json"
  (set +e; uv run --project . python scripts/checks/check_private_imports.py "$@"; echo "exit $?") > "$kept/new" 2>&1
  cmp "$kept/old" "$kept/new"; cmp "$kept/old.json" "$baseline"
}
compare
printf "{}\n" > "$baseline"
compare
grep -q "exit 1" "$kept/new"
compare --update
'
```

### Command exit codes

- `uv run --project . ruff check scripts/checks` returns 0
- `uv run --project . ruff format --check scripts/checks` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/checks/baselines/entries.py scripts/checks/check_private_imports.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/test_check_baseline_gates.py tests/test_fold_entries.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: two checks hold a file to its count by the same rule, so it is written once. Existing parts used: `read_counts`, `write_baseline`, `merged`, `entries_without_files`.
- 18: the rule takes two tables and returns its problems; `main` reads and prints.

## done criteria

The assertion passes: the old check and the new one agree in every case.

## notes

`before.py` is never added to git, so no check reads it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
