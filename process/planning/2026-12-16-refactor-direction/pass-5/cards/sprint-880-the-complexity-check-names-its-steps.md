---
id: 880
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 880 — the complexity check names its steps

*Committed in substrate-ui.*

## scope

`check_complexity.py` lists its files, runs ruff and rewrites its baseline in a function each, and its description tells no history. What it reads, finds, prints, writes and returns stays.

## prerequisites

- 601, 602, 851, 852 (set the files it reads)
- 877

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/checks/check_complexity.py`, as card 852 leaves it
- `tests/test_check_complexity.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- ruff gets the same arguments and the same files, in the same order.
- `--prune` never adds or raises an entry, and writes every finding when there is no baseline.
- `ROOT`, `BASELINE`, `LIMIT`, `MODULES`, `run_ruff`, `qualified_names`, `current_findings`, `load_baseline`, `write_baseline`, `failures`, `pruned` and `main` keep their names and arguments, which the tests and `fold_entries.py` use.

## artifact contract

### Files created

- none

### Files modified

- `scripts/checks/check_complexity.py`

### Edits

1. Its docstring. The first line loses its sprint. Old:

```
"""Fail when a Python function is more complex than the limit allows (Sprint 610).
```

New:

```
"""Fail when a Python function is more complex than the limit allows.
```

The paragraph that begins "Ruff's `C901`" and ends before "It exits 1 on:", whole. New:

```
Ruff's `C901` (McCabe complexity) reports every function over `lint.mccabe.max-complexity`, and has
no baseline. This script supplies one. It runs ruff with `--select C901` and the limit on the command
line over the modules at the root, the app's packages and the scripts, then compares the findings
with `scripts/checks/complexity_baseline.json`, keyed by file path and qualified function name
(`Class.method`, `outer.inner`) with the complexity number.
```

The rest of the docstring stays.

2. `run_ruff`, whole, with two functions before it. The folders are those the function reads before this edit, in their order: `backend`, `topologies`, `command_line`, and the scripts one folder down. New:

```python
def python_files(folder: str, pattern: str) -> list[str]:
    return sorted(path.relative_to(ROOT).as_posix() for path in (ROOT / folder).glob(pattern))


def checked_files() -> list[str]:
    return [
        *MODULES,
        *python_files("backend", "**/*.py"),
        *python_files("topologies", "**/*.py"),
        *python_files("command_line", "**/*.py"),
        *python_files("scripts", "*/*.py"),
    ]


def run_ruff() -> list[dict]:
    command = [
        sys.executable,
        "-m",
        "ruff",
        "check",
        "--select",
        "C901",
        "--config",
        f"lint.mccabe.max-complexity = {LIMIT}",
        "--output-format",
        "json",
        "--no-cache",
        "--force-exclude",
        "--exit-zero",
        *checked_files(),
    ]
    done = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        sys.exit(f"check_complexity: ruff exited {done.returncode}: {done.stderr.strip()}")
    return json.loads(done.stdout)
```

3. `load_baseline`, whole. New:

```python
def load_baseline() -> dict[Key, int]:
    if not BASELINE.exists():
        return {}
    document = json.loads(BASELINE.read_text(encoding="utf-8"))
    shared = {(e["path"], e["function"]): int(e["complexity"]) for e in document["functions"]}
    return {
        (path, name): complexity
        for (path, name), complexity in merged_keyed("complexity", shared, parts=2).items()
    }
```

4. `main`, whole, with one function before it. New:

```python
def rewrite_baseline(found: dict[Key, tuple[int, int]]) -> None:
    if BASELINE.exists():
        write_baseline(pruned(found, load_baseline()))
    else:
        write_baseline({key: complexity for key, (complexity, _line) in found.items()})


def main(argv: list[str]) -> int:
    found = current_findings()
    if "--prune" in argv:
        rewrite_baseline(found)
        print(f"check_complexity: wrote {BASELINE.relative_to(ROOT)}")
    problems = failures(found, load_baseline())
    for problem in problems:
        print(problem)
    return 1 if problems else 0
```

5. The format:

```
uv run --project . ruff format scripts/checks/check_complexity.py
```

### Content assertions

- `sh -c '! grep -niE "sprint|today|first run" scripts/checks/check_complexity.py'`
- The old check and the new one give ruff the same command, and say and write the same with the baseline as it is, with one entry gone, with one that no function has, and without a file:

```
bash -c '
set -eu
kept=$(mktemp -d)
baseline=scripts/checks/complexity_baseline.json
git show HEAD:scripts/checks/check_complexity.py > "$kept/before.py"
trap "rm -f scripts/checks/before.py; git checkout HEAD -- $baseline" EXIT
commands() { PYTHONPATH=scripts/checks uv run --project . python -c "
import subprocess, sys, importlib
from types import SimpleNamespace
subprocess.run = lambda command, **kept: print(command) or SimpleNamespace(returncode=0, stdout=\"[]\", stderr=\"\")
importlib.import_module(sys.argv[1]).run_ruff()" "$1"; }
cp "$kept/before.py" scripts/checks/before.py
commands before > "$kept/old"; commands check_complexity > "$kept/new"; cmp "$kept/old" "$kept/new"
compare() {
  for name in before check_complexity; do
    cp "$kept/start.json" "$baseline" 2>/dev/null || rm -f "$baseline"
    (set +e; uv run --project . python "scripts/checks/$name.py" "$@"; echo "exit $?") > "$kept/$name" 2>&1
    cat "$baseline" >> "$kept/$name" 2>/dev/null || true
  done
  cmp "$kept/before" "$kept/check_complexity"
}
cp "$baseline" "$kept/start.json"; compare; compare --prune
python3 -c "
import json, sys
held = json.load(open(sys.argv[1])); held[\"functions\"] = held[\"functions\"][1:] + [{\"path\": \"server.py\", \"function\": \"made_up\", \"complexity\": 12}]
json.dump(held, open(sys.argv[1], \"w\"))" "$kept/start.json"
compare; compare --prune
rm "$kept/start.json"; compare; compare --prune
'
```

### Command exit codes

- `uv run --project . ruff check scripts/checks` returns 0
- `uv run --project . ruff format --check scripts/checks` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_complexity.py` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/test_check_complexity.py tests/test_fold_entries.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 8: the description says what the check does.
- 12: existing part used: `merged_keyed`, whose values keep their type since card 877.
- 14: listing the files, running ruff and rewriting the baseline are three functions.

## done criteria

The second assertion passes: the old check and the new one agree in every case.

## notes

A finding stays a pair of its number and its line, because the tests build it so; they are the work of `app-tests-daemon`.

The old script sits in `scripts/checks/` while the two are compared, and both read it, so the comparison is fair. The copy is removed before the other commands run.

If `run_ruff` reads another folder than the four named here, card 851 or 852 set it: the builder stops and reports it, because the first comparison would fail.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
