---
id: 261
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 261 — the errors of a benchmark run say they are errors

## scope

Four exception classes of `research/swebench/` gain the suffix `Error`: `ContainerCrashedError`, `GitOperationFailedError`, `HarnessTimeoutError` and `FirewallViolationError`. Their reasons, texts and bases do not change.

## prerequisites

- 013, 014, 163, 164 (change the imports of these files)

## context_files

- `../standards/python-form.md`, rules 6 and 17
- `../sdd-kit-3/AGENTS.md`
- `research/swebench/errors.py`
- `research/swebench/solver/firewall.py`
- `research/swebench/harness.py`, whose event names must stay

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The events `HarnessTimeout` and `HarnessError`, and the word `ContainerCrashed` in the field `error_class`, stay as they are: they are names on the stderr log, not classes.
- `SwebenchRunnerError`, `DockerDaemonError` and `HarnessError` keep their names.
- No committed record names one of the four classes.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/errors.py`, `research/swebench/solver/firewall.py`
- every file of `research/` that names `FirewallViolation`, by the second command

### Edits

From the root of the repository:

```
perl -pi -e 's/\b(ContainerCrashed|GitOperationFailed|HarnessTimeout)\b/${1}Error/g' research/swebench/errors.py
git grep -lzw 'FirewallViolation' -- research |
  xargs -0 perl -pi -e 's/\bFirewallViolation\b/FirewallViolationError/g'
git diff HEAD --name-only -z --diff-filter=AM -- '*.py' | xargs -0 uv run --locked --extra dev --python 3.12 ruff format
```

### Content assertions

- `sh -c '! git grep -nw "FirewallViolation" -- research'`
- `sh -c 'test "$(grep -cE "\"(HarnessTimeout|ContainerCrashed)\"" research/swebench/harness.py)" -eq 2'`
- The classes keep their reasons and their bases:

```
uv run --locked --extra dev --python 3.12 python -c '
from research.swebench import errors
from research.swebench.solver.firewall import FirewallViolationError
reasons = {name: getattr(errors, name).reason for name in errors.__all__}
assert reasons == {"ContainerCrashedError": "container_crashed", "DockerDaemonError": "docker_error",
                   "GitOperationFailedError": "git_error", "HarnessError": "harness_error",
                   "HarnessTimeoutError": "timed_out", "SwebenchRunnerError": ""}
assert issubclass(FirewallViolationError, ValueError)
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --select N818 research/swebench` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 6, 17: an error's name ends in `Error`.

## done criteria

`N818` finds nothing in `research/swebench/`.

## notes

One text changes with a name: `shape_row` writes the name of an error's class into `detail`, so a cell the firewall refuses now reads `FirewallViolationError`. Its `reason`, which the report counts, is the same.

No class keeps its old name beside the new one, because nothing outside `research/` imports them. The modules stay where they are; the deck reports the standard's name for a module of errors.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One rename, made by commands.
