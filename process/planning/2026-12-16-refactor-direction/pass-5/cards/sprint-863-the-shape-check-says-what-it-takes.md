---
id: 863
status: pending
phase: 5
pass_kind: functional
---

# Sprint 863 — the shape check says what it takes

*Committed in substrate-ui.*

## scope

Every function of `check_shape.py` names the types it takes and gives, and its options are read apart from the counting.

## prerequisites

- 602, 821 (change the file)
- 851 (moves it)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `scripts/archive/check_shape.py`

## signal contract

### Emits

- none; no tag of the trace changes

### Consumes

- the files under `context_files`

### Invariants

- The checks, their names, their counts, the two options, the text of the usage and the exit codes stay.

## artifact contract

### Files created

- none

### Files modified

- `scripts/archive/check_shape.py`

### Edits

1. The counts as they stand, for the assertion below:

```
uv run --project . python scripts/archive/check_shape.py > "$TMPDIR/shape.before"
```

2. The imports. Old:

```python
import re
import subprocess
import sys
from pathlib import Path
```

New:

```python
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path
```

3. The class `Check`. Old:

```python
    pattern: re.Pattern
    suffix: str | None = None
    excluded: tuple = ()
    within: tuple = ()
    roots: tuple = HARNESS
    on_name: bool = False
    allowed_lines: tuple = ()
    allowed_file: str | None = None
```

New:

```python
    pattern: re.Pattern[str]
    suffix: str | None = None
    excluded: tuple[str, ...] = ()
    within: tuple[str, ...] = ()
    roots: tuple[str, ...] = HARNESS
    on_name: bool = False
    allowed_lines: tuple[tuple[str, re.Pattern[str]], ...] = ()
    allowed_file: str | None = None
```

4. The signatures, each by its line:

| Old | New |
| --- | --- |
| `def tracked_files(roots=HARNESS):` | `def tracked_files(roots: tuple[str, ...] = HARNESS) -> list[str]:` |
| `def in_scope(path, check):` | `def in_scope(path: str, check: Check) -> bool:` |
| `def allowed_paths(check):` | `def allowed_paths(check: Check) -> set[str]:` |
| `def text_without_allowed_lines(path, check):` | `def text_without_allowed_lines(path: str, check: Check) -> str:` |
| `def count_of(check, part):` | `def count_of(check: Check, part: set[str] \| None) -> int:` |
| `def lines_at_columns(path):` | `def lines_at_columns(path: str) -> int:` |
| `def files_at_the_size_limit(part):` | `def files_at_the_size_limit(part: set[str] \| None) -> int:` |
| `def files_with_abbreviated_names(part):` | `def files_with_abbreviated_names(part: set[str] \| None) -> int:` |
| `def harness_extras(part):` | `def harness_extras(part: set[str] \| None) -> list[tuple[str, int]]:` |

The backslash before `|` belongs to the table, and not to the code.

5. `main`, to the end of the file. New:

```python
class Options(NamedTuple):
    layers: list[str]
    part: set[str] | None


def options_of(arguments: list[str]) -> Options | None:
    layers, part = list(LAYERS), None
    while arguments:
        option, values = arguments[0], arguments[1:2]
        if option == "--layer" and values and values[0] in LAYERS:
            layers = values
        elif option == "--part" and values:
            listed = Path(values[0]).read_text().split()
            part = {line.removeprefix("substrate-ui/") for line in listed}
        else:
            return None
        arguments = arguments[2:]
    return Options(layers, part)


def main(arguments: list[str]) -> int:
    options = options_of(arguments)
    if options is None:
        print(f"usage: check_shape.py [--layer {'|'.join(LAYERS)}] [--part <reading list>]")
        return 2
    for name in options.layers:
        checks, extras = LAYERS[name]
        for check in checks:
            print(f"{check.name} {count_of(check, options.part)}")
        for label, count in extras(options.part):
            print(f"{label} {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
```

6. `uv run --project . ruff format scripts/archive/check_shape.py`

### Content assertions

- The counts are the same, in the shell that ran step 1: `uv run --project . python scripts/archive/check_shape.py | diff "$TMPDIR/shape.before" -`
- A layer and a part narrow the counts, and a word it does not know is refused:

```
bash -c '
set -eu
shape() { uv run --project . python scripts/archive/check_shape.py "$@"; }
test "$(shape --layer window-editor | wc -l)" -eq 6
printf "substrate-ui/harness/pixel/png.ts" > "$TMPDIR/part"
shape --layer harness --part "$TMPDIR/part" | grep -qx "solid_png_copies 0"
for wrong in "--layer nowhere" "--layer" "--other x"; do
  code=0; shape $wrong > "$TMPDIR/usage.out" || code=$?
  test "$code" -eq 2
  grep -qF "usage: check_shape.py [--layer harness|window-editor] [--part <reading list>]" "$TMPDIR/usage.out"
done
'
```

- Every function says what it takes and gives: `uv run --project . ruff check --isolated --select ANN001,ANN201,ANN202,ANN204 scripts/archive/check_shape.py`

### Command exit codes

- `uv run --project . ruff check scripts/archive` returns 0
- `uv run --project . ruff format --check scripts/archive` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 scripts/archive/check_shape.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/archive/check_shape.py` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0

## observation contract

None; nothing runs the script but a person, and the assertions run it.

## rules

- 14: `main` read the options and counted.
- 16: no function of the file had a type.

## done criteria

The counts are the same, and each function can be read by its first line.

## notes

Among several options of one kind the last still holds. An unknown layer is refused as soon as it is read, where it was refused after the rest; the message and the code are the same. A `--part` file before it, if it cannot be read, stops the script in both.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
