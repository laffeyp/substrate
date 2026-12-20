---
id: 882
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 882 — a changed file has a type

*Committed in substrate-ui.*

## scope

In `check_code_unchanged.py` a file that differs from the base revision is a `Change`, with its status and its two paths, and each way a change can fail is found in a function of its own. What the check prints and returns stays.

## prerequisites

- 851, 876

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/checks/check_code_unchanged.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The check takes one revision, prints the same lines in the same order, and exits 0, 1 or 2 as before.
- One `node` process compares every pair of TypeScript texts.

## artifact contract

### Files created

- none

### Files modified

- `scripts/checks/check_code_unchanged.py`
- `scripts/checks/baselines/names.json`, one line

### Edits

1. The imports. Old:

```python
import ast
import json
import os
import subprocess
import sys
```

New:

```python
import ast
import json
import subprocess
import sys
from pathlib import Path, PurePosixPath
from typing import NamedTuple
```

2. From `DEF_NODES` to the end of `work_text`, whole. New:

```python
DOCUMENTED = (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)


class Change(NamedTuple):
    status: str
    old_path: str
    path: str

    @property
    def is_renamed(self) -> bool:
        return self.old_path != self.path


def git(*arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *arguments], capture_output=True, text=True, check=False)


def revision_known(base: str) -> bool:
    if base.startswith("-"):
        return False
    return git("rev-parse", "--verify", "--quiet", f"{base}^{{commit}}").returncode == 0


def source_changes(base: str) -> list[Change]:
    changes = []
    for line in git("diff", "--name-status", "-M", base).stdout.splitlines():
        status, *paths = line.split("\t")
        if any(path.endswith(SUFFIXES) for path in paths):
            changes.append(Change(status[0], old_path=paths[0], path=paths[-1]))
    return changes


def base_text(base: str, change: Change) -> str:
    return git("show", f"{base}:{change.old_path}").stdout


def work_text(change: Change) -> str:
    return Path(change.path).read_text(encoding="utf-8")
```

3. In `python_code_dump`, the name of the constant follows. Old:

```python
        if isinstance(node, DEF_NODES):
```

New:

```python
        if isinstance(node, DOCUMENTED):
```

4. From `python_failure` to the end of `main`, whole. New:

```python
def failure_by_path(change: Change) -> str | None:
    if change.status in STATUS_REASONS:
        return STATUS_REASONS[change.status]
    if PurePosixPath(change.old_path).suffix != PurePosixPath(change.path).suffix:
        return RENAMED_CHANGED
    return None


def python_failure(base: str, change: Change) -> str | None:
    try:
        before = python_code_dump(base_text(base, change))
        after = python_code_dump(work_text(change))
    except SyntaxError as error:
        return f"parse error: {error}"
    return None if before == after else CODE_CHANGED


def typescript_failures(base: str, changes: list[Change]) -> dict[str, str]:
    if not changes:
        return {}
    pairs = [
        {"path": change.path, "base": base_text(base, change), "work": work_text(change)}
        for change in changes
    ]
    run = subprocess.run(
        ["node", "-e", NODE_PROGRAM],
        input=json.dumps(pairs),
        capture_output=True,
        text=True,
        check=False,
    )
    if run.returncode != 0:
        return {change.path: f"node failed: {run.stderr.strip()}" for change in changes}
    return dict.fromkeys(json.loads(run.stdout), CODE_CHANGED)


def failures_by_code(base: str, changes: list[Change]) -> dict[str, str]:
    python = [change for change in changes if change.path.endswith(".py")]
    typescript = [change for change in changes if not change.path.endswith(".py")]
    found = {
        change.path: failure
        for change in python
        if (failure := python_failure(base, change)) is not None
    }
    found |= typescript_failures(base, typescript)
    renamed = {change.path for change in changes if change.is_renamed}
    return {
        path: RENAMED_CHANGED if path in renamed and failure == CODE_CHANGED else failure
        for path, failure in found.items()
    }


def collect_failures(base: str, changes: list[Change]) -> dict[str, str]:
    by_path = {
        change.path: failure
        for change in changes
        if (failure := failure_by_path(change)) is not None
    }
    comparable = [change for change in changes if change.path not in by_path]
    return by_path | failures_by_code(base, comparable)


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: check_code_unchanged.py <base-revision>")
        return 2
    base = sys.argv[1]
    if not revision_known(base):
        print(f"unknown git revision: {base}")
        return 2
    changes = source_changes(base)
    failures = collect_failures(base, changes)
    if failures:
        for path, failure in sorted(failures.items()):
            print(f"{path}: {failure}")
        return 1
    print(f"code unchanged in {len(changes)} file(s)")
    return 0
```

5. The constants. Old:

```python
RENAMED_CHANGED = "renamed with changed code"
```

New:

```python
CODE_CHANGED = "code changed"
RENAMED_CHANGED = "renamed with changed code"
```

6. **`scripts/checks/baselines/names.json`**. No name of the file is abbreviated now, so its line goes:

```json
  "substrate-ui/scripts/checks/check_code_unchanged.py": 2,
```

7. The format:

```
uv run --project . ruff format scripts/checks/check_code_unchanged.py
```

### Content assertions

- The old check and the new one say the same with the same exit code for the last commits, for an unknown revision, for an option and for no argument:

```
bash -c '
set -eu
kept=$(mktemp -d)
git show HEAD:scripts/checks/check_code_unchanged.py > "$kept/before.py"
compare() {
  (set +e; uv run --project . python "$kept/before.py" "$@"; echo "exit $?") > "$kept/old" 2>&1
  (set +e; uv run --project . python scripts/checks/check_code_unchanged.py "$@"; echo "exit $?") > "$kept/new" 2>&1
  cmp "$kept/old" "$kept/new"
}
compare; compare --all; compare no-such-revision
for base in HEAD HEAD~1 HEAD~5 HEAD~20 HEAD~60; do compare "$base"; done
'
```

- Each kind of change is found, in a small repository made for it. Both checks run there, and `node` finds the same `typescript`:

```
bash -c '
set -eu
here=$PWD; kept=$(mktemp -d); tree=$(mktemp -d)
git show HEAD:scripts/checks/check_code_unchanged.py > "$kept/before.py"
cd "$tree"; git init -q; ln -s "$here/node_modules" node_modules; printf "node_modules\n" > .gitignore
text() { printf "def $1():\n    \"\"\"$2\"\"\"\n    first = 1\n    second = 2\n    third = 3\n    return first + second + third\n"; }
text same old > commented.py; text same old > changed.py; text same old > moved.py; text moved_and_changed old > moving.py; text gone old > gone.py; text broken old > broken.py
printf "// old\nexport const kept = 1;\n" > commented.ts; printf "export const kept = 1;\n" > changed.ts
git add -A; git -c user.name=probe -c user.email=probe@example.com commit -qm first
text same new > commented.py; text other old > changed.py; git mv moved.py moved_to.py; git mv moving.py moving_to.py
sed -i.bak "s/third = 3/third = 4/" moving_to.py; rm moving_to.py.bak gone.py; printf "def (:\n" > broken.py; printf "value = 1\n" > added.py
printf "// new\nexport const kept = 1;\n" > commented.ts; printf "export const kept = 2;\n" > changed.ts
git add -A
for check in "$kept/before.py" "$here/scripts/checks/check_code_unchanged.py"; do (set +e; python3 "$check" HEAD; echo "exit $?") > "$kept/$(basename "$check").out" 2>&1; done
cmp "$kept/before.py.out" "$kept/check_code_unchanged.py.out"
for line in "added.py: added" "gone.py: deleted" "changed.py: code changed" "changed.ts: code changed" "moving_to.py: renamed with changed code" "broken.py: parse error" "exit 1"; do grep -qF "$line" "$kept/before.py.out" || { echo "no line: $line"; cat "$kept/before.py.out"; exit 1; }; done
! grep -qE "^(commented|moved_to)" "$kept/before.py.out"
'
```

### Command exit codes

- `uv run --project . ruff check scripts/checks` returns 0
- `uv run --project . ruff format --check scripts/checks` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/checks/check_code_unchanged.py` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0

## observation contract

None; the card changes no behavior. No test covers this check, so the two comparisons stand in for one.

## rules

- 12: existing parts used: `Path.read_text`, `dict.fromkeys`.
- 14: one function decides by the paths, one by the code, and `main` prints.
- 16: a change was a letter and a list whose first and last items had meanings; it has named fields.

## done criteria

Both comparisons pass.

## notes

git names a file with two paths only for a rename, because the check asks for `-M` and not for `-C`; so a change whose two paths differ is a rename, as the old check judged TypeScript.

The line of `names.json` may stand at the end of its group, so the comma is that of the line as it stands; the file parses afterwards, or `check_names.py` fails.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file and its line in a baseline, one concept.
