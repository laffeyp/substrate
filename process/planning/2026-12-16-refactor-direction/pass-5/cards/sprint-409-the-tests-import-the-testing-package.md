---
id: 409
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 409 — the tests import the testing package

*Committed in substrate-ui.*

## scope

Every import of `substrate.testing_support` becomes one of `substrate_testing`, but for the calculator, which comes from its home, `substrate_tools.calculator`. The contract `session-below-daemon` forbids the package by its new name.

## prerequisites

- 391 (changes one of the files)
- 1145 (completes the installation checks for the substrate that has the package)
- 408 (changes the same files)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `.importlinter`
- `../substrate/src/substrate/testing_support/__init__.py`, the old path and its modules

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every name is the same object at both paths.
- No line of a `.py` file changes but for the name of the package.

## artifact contract

### Files created

- none

### Files modified

- `.importlinter`, one line
- every `.py` file that names `substrate.testing_support`, by the command: 76 at `c8944615`

### Edits

```
git grep -lzP '\bsubstrate\.testing_support\b' -- '*.py' ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)harness/fixtures' |
  xargs -0 perl -pi -e 's/\bsubstrate\.testing_support\.calculator\b/substrate_tools.calculator/g; s/\bsubstrate\.testing_support\b/substrate_testing/g'
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --project . ruff format
```

**`.importlinter`**, line 78, in `session-below-daemon`. Old:

```ini
	substrate.testing_support
```

New:

```ini
	substrate_testing
```

### Content assertions

- `sh -c '! git grep -nP "substrate\.testing_support\b" -- "*.py" .importlinter ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`
- `sh -c '! git grep -nE "substrate_testing(\.| import )calculator" -- "*.py"'`

### Command exit codes

- `uv run --project . ruff check .` returns 0
- `uv run --project . ruff format --check .` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -c 'import runpy; runpy.run_path("scripts/gen_ci_records.py", run_name="read"); runpy.run_path("scripts/gen_parked_session_record.py", run_name="read")'` returns 0
- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `sh -c 'git diff HEAD --name-only -z -- "tests/*test_*.py" | xargs -0 uv run --project . python -m pytest tests/orchestration/applications tests/orchestration/session tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider'` returns 0

## observation contract

The two scripts that write a record of a session load with the calculator from its new path, and write nothing here. `tests/orchestration/applications/test_golden_master.py` runs the session with that calculator and compares it with the committed records.

## rules

- 11: the calculator is imported from the module that defines it.
- 12: the app keeps no copy of a test helper of substrate.

## done criteria

No file of the app names `substrate.testing_support`.

## notes

A command that only changed the name of the package would break every file that takes the calculator: `substrate_testing` has none (`DECK-testing-and-commands.md`). The order of the two substitutions matters.

`substrate_testing` is no root package of `.importlinter`. With `include_external_packages` a forbidden module may be an external package, named at its top, and the contract reads it. The writer saw import-linter accept such a name on two small packages typed for it, and report an import of a forbidden module.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One command and one setting, one concept.
