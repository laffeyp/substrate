---
id: 966
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 966 — a yes or no in a test is given by its name

*Committed in substrate-ui.*

## scope

No function under `tests/` takes a `bool` by its place. Each one that did takes it, and what follows it, by name.

## prerequisites

- 604 (the app gives `await_completion` by name, and so do the tests)
- 613, 618 (change `test_program_stop.py`)
- 941–957 (the places of the files)

## context_files

- `../standards/python-form.md`, rule 14
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-app-tests-repeated.md`, "Searches", S1
- `tests/backend/sessions/test_language_in_child.py`, `tests/backend/application_services/test_program_stop.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name and by case. It gives a test its cases by name already.
- A stand-in still answers to the call the app makes. The app gives `await_completion`, `timeout_seconds`, `ignore_errors` and `resolve_blobs` by name.

## artifact contract

### Files created

- none

### Files modified

- by the program: the files ruff's `FBT001` names, 18 with 24 findings at `c8944615`
- by two commands: the three calls that gave such a value by its place, in `tests/backend/sessions/test_language_in_child.py` and `tests/backend/application_services/test_program_stop.py`

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The names and cases of the tests, before anything changes:

```
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-966.txt"
test -s "${TMPDIR:-/tmp}/tests-before-966.txt"
```

2. The calls:

```
perl -pi -e 's/\b(_hang_up\(\w+), reset\)/$1, reset=reset)/' tests/backend/sessions/test_language_in_child.py
perl -pi -e 's/\bNoRuns\(flying, ending\)/NoRuns(flying=flying, ending=ending)/' tests/backend/application_services/test_program_stop.py
```

3. The functions. The program is run once and not kept:

```
uv run --project . python - <<'PY'
import ast
import subprocess
from pathlib import Path


def first_flag(function):
    given = function.args
    flags = [a for a in given.args if a.annotation and ast.unparse(a.annotation) == "bool"]
    if not flags:
        return None
    assert given.vararg is None and not given.kwonlyargs, (function.name, function.lineno)
    return flags[0].lineno, flags[0].col_offset


def rewritten(text):
    lines = text.splitlines(keepends=True)
    functions = [
        node
        for node in ast.walk(ast.parse(text))
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    places = {place for function in functions if (place := first_flag(function))}
    for number, start in sorted(places, reverse=True):
        line = lines[number - 1].encode()
        lines[number - 1] = (line[:start] + b"*, " + line[start:]).decode()
    return "".join(lines)


files = subprocess.run(["git", "ls-files", "tests/*.py"], capture_output=True, text=True, check=True)
for path in map(Path, files.stdout.splitlines()):
    old = path.read_text(encoding="utf-8")
    if (new := rewritten(old)) != old:
        path.write_text(new, encoding="utf-8")
PY
git diff --name-only -z -- tests | xargs -0 uv run --project . ruff format
```

### Content assertions

- `uv run --project . ruff check --isolated --select FBT001 tests` returns 0
- `test "$(grep -c '_hang_up(.*reset=reset)' tests/backend/sessions/test_language_in_child.py)" -eq 2`
- `grep -q 'NoRuns(flying=flying, ending=ending)' tests/backend/application_services/test_program_stop.py`
- The same tests and cases are collected:

```
bash -c 'uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-966.txt" -'
```

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `sh -c 'git diff HEAD --name-only -z --diff-filter=AMR -- "tests/*test_*.py" | xargs -0 uv run --project . python -m pytest -k "not real_model" -q -p no:cacheprovider'` returns 0

## observation contract

None; the card changes no behavior. A call that still gives such a value by its place raises `TypeError`, and the last command runs every file that changed.

## rules

- 14: a `True` in a call says nothing. Its name says what it decides.

## done criteria

Ruff finds no `bool` taken by its place under `tests/`.

## notes

`test_sandboxed_tool_spawn_real_model.py` has a stand-in for the runs of an application. It is collected here, and runs with its model at the close of the pass.

Whether a flag switches a helper between two jobs is for a reader. The deck lists the helpers where one does.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One repeated change, with the three calls it reaches: one concept.
