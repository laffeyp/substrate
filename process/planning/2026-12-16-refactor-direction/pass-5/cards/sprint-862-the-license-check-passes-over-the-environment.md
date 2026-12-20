---
id: 862
status: pending
phase: 5
pass_kind: functional
---

# Sprint 862 — the license check passes over the environment

*Committed in substrate-ui.*

## scope

`add_spdx_headers.py` no longer walks into `.venv`, where it stopped at a file that is not UTF-8 and would have written headers into installed packages. Its `NOTE`, which cards 851 and 852 carried out, goes. `check_layer_plan_rows.py` says what it takes and gives.

## prerequisites

- 851, 852 (move the scripts, as the `NOTE` asks)

## context_files

- `../standards/python-form.md`, rules 11 to 21
- `../sdd-kit-3/AGENTS.md`
- `scripts/archive/add_spdx_headers.py`, `scripts/archive/check_layer_plan_rows.py`

## signal contract

### Emits

- none; no tag of the trace changes

### Consumes

- the files under `context_files`

### Invariants

- Both commands, their output and their exit codes stay, and a header is written as it was.
- Outside `.venv` the same files are in scope.

## artifact contract

### Files created

- none

### Files modified

- `scripts/archive/add_spdx_headers.py`
- `scripts/archive/check_layer_plan_rows.py`

### Edits

1. **`scripts/archive/add_spdx_headers.py`**. The comment that begins `# NOTE: Specifically for this file` goes, all ten lines, with the blank line after it:

```
perl -0pi -e 's/^# NOTE: Specifically for this file.*?\n\n//ms' scripts/archive/add_spdx_headers.py
```

In the docstring. Old:

```
"""Insert SPDX + copyright headers on every source file in substrate-ui/.
```

New:

```
"""Put the license and copyright lines at the head of every source file of substrate-ui.
```

In `EXCLUDE_DIRS`. Old:

```python
    "node_modules",
    "_deprecated",
```

New:

```python
    ".venv",
    "node_modules",
    "_deprecated",
```

In `in_scope`. Old:

```python
    rel = path.relative_to(ROOT).as_posix()
    for part in path.relative_to(ROOT).parts:
        if part in EXCLUDE_DIRS:
            return False
    for s in EXCLUDE_SUBSTRINGS:
        if s.strip("/") in rel:
            return False
    return True
```

New:

```python
    relative = path.relative_to(ROOT)
    if not EXCLUDE_DIRS.isdisjoint(relative.parts):
        return False
    return not any(excluded.strip("/") in relative.as_posix() for excluded in EXCLUDE_SUBSTRINGS)
```

In `insert_header`, which is called only for a file without a header. Old:

```python
def insert_header(path: Path) -> bool:
    text = path.read_text(encoding="utf-8")
    if already_has_header(text):
        return False
    lines = text.splitlines(keepends=True)
```

New:

```python
def insert_header(path: Path) -> None:
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
```

Old:

```python
    path.write_text("".join(new), encoding="utf-8")
    return True
```

New:

```python
    path.write_text("".join(new), encoding="utf-8")
```

From `def iter_files` to the end of `main`. Old:

```python
def iter_files() -> list[Path]:
    out: list[Path] = []
    for p in ROOT.rglob("*"):
        if p.is_file() and in_scope(p):
            out.append(p)
    return sorted(out)


def main() -> int:
    check_only = "--check" in sys.argv
    files = iter_files()
    missing: list[Path] = [
        p for p in files if not already_has_header(p.read_text(encoding="utf-8"))
    ]
    if check_only:
        for p in missing:
            print(p.relative_to(ROOT))
        print(f"[spdx] {len(missing)} / {len(files)} missing", file=sys.stderr)
        return 1 if missing else 0
    changed = 0
    for p in missing:
        if insert_header(p):
            changed += 1
    print(f"[spdx] applied to {changed} / {len(files)} files", file=sys.stderr)
    return 0
```

New:

```python
def files_in_scope() -> list[Path]:
    return sorted(path for path in ROOT.rglob("*") if path.is_file() and in_scope(path))


def main(arguments: list[str]) -> int:
    files = files_in_scope()
    missing = [path for path in files if not already_has_header(path.read_text(encoding="utf-8"))]
    if "--check" in arguments:
        for path in missing:
            print(path.relative_to(ROOT))
        print(f"[spdx] {len(missing)} / {len(files)} missing", file=sys.stderr)
        return 1 if missing else 0
    for path in missing:
        insert_header(path)
    print(f"[spdx] applied to {len(missing)} / {len(files)} files", file=sys.stderr)
    return 0
```

Old:

```python
    sys.exit(main())
```

New:

```python
    sys.exit(main(sys.argv[1:]))
```

2. **`scripts/archive/check_layer_plan_rows.py`**, from `import sys` to the end. New:

```python
from __future__ import annotations

import sys
from pathlib import Path


def main(arguments: list[str]) -> int:
    if len(arguments) != 2:
        print("usage: check_layer_plan_rows.py <reading list> <layer plan>")
        return 2
    reading_list, layer_plan = (Path(argument).read_text() for argument in arguments)
    paths = reading_list.split()
    unmapped = [path for path in paths if f"| `{path}` |" not in layer_plan]
    print(f"{len(paths)} files {len(unmapped)} unmapped")
    for path in unmapped:
        print(path)
    return 1 if unmapped else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
```

3. `uv run --project . ruff format scripts/archive`

### Content assertions

- `sh -c '! grep -n "NOTE" scripts/archive/add_spdx_headers.py'`
- The check reads every file in scope, names none of the environment, and still finds files without a header:

```
sh -c 'uv run --project . python scripts/archive/add_spdx_headers.py --check > "$TMPDIR/spdx.out" 2> "$TMPDIR/spdx.err"; test $? -eq 1 && grep -qE "^\[spdx\] [0-9]+ / [0-9]+ missing$" "$TMPDIR/spdx.err" && ! grep -q "^\.venv/" "$TMPDIR/spdx.out"'
```

- A header goes where it went, and a second run changes nothing:

```
PYTHONPATH=scripts/archive uv run --project . python - <<'PY'
import tempfile
from pathlib import Path

import add_spdx_headers as headers

with tempfile.TemporaryDirectory() as folder:
    root = headers.ROOT = Path(folder).resolve()
    (root / ".venv").mkdir()
    (root / ".venv" / "installed.py").write_bytes(b"\xff")
    (root / "run.sh").write_text("#!/bin/sh\necho\n")
    (root / "page.html").write_text("<!DOCTYPE html>\n<p>\n")
    (root / "part.ts").write_text("export {};\n")
    assert headers.main(["--check"]) == 1
    assert headers.main([]) == 0
    assert (root / "run.sh").read_text().splitlines()[:2] == ["#!/bin/sh", f"# {headers.LINE_SPDX}"]
    assert (root / "page.html").read_text().splitlines()[1] == f"<!-- {headers.LINE_SPDX} -->"
    assert (root / "part.ts").read_text().splitlines()[0] == f"// {headers.LINE_SPDX}"
    assert headers.main(["--check"]) == 0
PY
```

- The other script answers as it did:

```
sh -c 'cd "$TMPDIR" && printf "a.py b.py" > list && printf "| \`a.py\` | x |\n" > plan && cd - >/dev/null && uv run --project . python scripts/archive/check_layer_plan_rows.py "$TMPDIR/list" "$TMPDIR/plan" > "$TMPDIR/rows.out"; test $? -eq 1 && test "$(cat "$TMPDIR/rows.out")" = "$(printf "2 files 1 unmapped\nb.py")"'
sh -c 'uv run --project . python scripts/archive/check_layer_plan_rows.py >/dev/null; test $? -eq 2'
```

### Command exit codes

- `uv run --project . ruff check scripts/archive` returns 0
- `uv run --project . ruff format --check scripts/archive` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 scripts/archive/add_spdx_headers.py scripts/archive/check_layer_plan_rows.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/archive/add_spdx_headers.py scripts/archive/check_layer_plan_rows.py` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0

## observation contract

None; nothing runs either script, and the assertions run both.

## rules

- 14: `insert_header` writes, and no longer answers whether it did.
- 18: `main` is handed the arguments it reads.
- 19: the check stopped with an error about a file of another project.

## done criteria

The license check reads the whole repository and nothing else.

## notes

Outside `.venv` 86 files have no header at `c8944615`. The card writes none of them: the script is run by a person.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two small scripts run by hand.
