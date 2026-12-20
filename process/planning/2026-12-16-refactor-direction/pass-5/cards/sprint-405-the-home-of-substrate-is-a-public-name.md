---
id: 405
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 405 — the app takes the home of substrate by its public name

*Committed in substrate-ui.*

## scope

The twenty files that import `substrate_home` from `substrate.installation.home` import it from `substrate`.

## prerequisites

- 1145 (completes the installation checks for the substrate whose `substrate_home` stands in `utils.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the row of `installation/home.py`
- `.importlinter`, the contract `public-names-only`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The function is the same object at both paths.
- No line changes but the import.

## artifact contract

### Files created

- none

### Files modified

- twenty files, by the command: four of `command_line/` and sixteen of `tests/orchestration/`

### Edits

```
git grep -lz 'substrate\.installation\.home' -- '*.py' ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)harness/fixtures' |
  xargs -0 perl -pi -e 's/\bfrom substrate\.installation\.home import substrate_home\b/from substrate import substrate_home/'
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --project . ruff format
```

### Content assertions

- `sh -c '! git grep -n "substrate\.installation" -- "*.py" ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`
- `sh -c 'test "$(git diff HEAD --name-only | wc -l)" -eq 20'`

### Command exit codes

- `uv run --project . ruff check .` returns 0
- `uv run --project . ruff format --check .` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `sh -c 'git diff HEAD --name-only -z -- "tests/*test_*.py" | xargs -0 uv run --project . python -m pytest tests/orchestration/command_line tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider'` returns 0

## observation contract

None; the card changes no behavior. The verbs of `command_line/` import the name inside their functions, and their tests run them.

## rules

- 2: the app uses what the library makes public. `substrate.utils`, where the function stands, is closed to it by the contract.
- 12: one function finds the home.

## done criteria

No Python of the app names `substrate.installation`.

## notes

A change that one command makes whole is one card (direction 25). `--collect-only` imports every test file, the ones with live models among them, so a name that does not resolve at the top of a file fails there.

The last command runs the changed tests before the commit, while `git diff HEAD` lists them. The files with a live model among them are collected and not run; G1 runs them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One command, one concept.
