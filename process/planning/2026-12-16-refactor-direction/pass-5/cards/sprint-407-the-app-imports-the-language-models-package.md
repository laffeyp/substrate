---
id: 407
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 407 — the app imports the language-models package

*Committed in substrate-ui.*

## scope

Every import of `substrate.models` in the app, its scripts and its tests becomes one of `substrate_language_models`.

## prerequisites

- 388, 389 (change two of the files)
- 1145 (completes the installation checks for the substrate that has the package)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/src/substrate/models/__init__.py`, the old path and its modules

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every name is the same object at both paths.
- No line changes but for the name of the package.

## artifact contract

### Files created

- none

### Files modified

- every `.py` file that names `substrate.models`, by the command: 97 at `c8944615`, and `tests/orchestration/session/test_tool_progress.py`, which card 389 writes

### Edits

```
git grep -lzP '\bsubstrate\.models\b' -- '*.py' ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process' ':(exclude)harness/fixtures' |
  xargs -0 perl -pi -e 's/\bsubstrate\.models\b/substrate_language_models/g'
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --project . ruff format
```

### Content assertions

- `sh -c '! git grep -nP "\bsubstrate\.models\b" -- "*.py" "*.sh" "*.ts" ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)harness/fixtures"'`

### Command exit codes

- `uv run --project . ruff check .` returns 0
- `uv run --project . ruff format --check .` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/gen_kinds.py --check` returns 0
- `uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider` returns 0
- `sh -c 'git diff HEAD --name-only -z -- "tests/*test_*.py" | xargs -0 uv run --project . python -m pytest tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider'` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: the app imports each module where it is defined.

## done criteria

No file of the app names `substrate.models`.

## notes

The shell scripts lost the name in cards 402 and 403. `harness/fixtures/code/` holds frozen files the editor's gates open as they are.

`--collect-only` imports every test file. The last command runs the changed ones before the commit, while `git diff HEAD` lists them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One command, one concept.
