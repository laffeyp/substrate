---
id: 410
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 410 — the app imports the command-line package

*Committed in substrate-ui.*

## scope

The three files that import `substrate.cli.interpreter` import `substrate_command_line.interpreter`. The two contracts of `.importlinter` that name `substrate.cli` name the new package, which becomes one of the root packages, so that both check something again.

## prerequisites

- 1145 (completes the installation checks for the substrate that has the package)
- 409 (changes `.importlinter`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `.importlinter`
- `daemon/app_state.py`
- `../substrate/src/substrate/cli/__init__.py`, the old path

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `own_interpreter_env` and `release_python_home` are the same objects at both paths.
- No contract loses a source or a forbidden module but for its name.

## artifact contract

### Files created

- none

### Files modified

- `.importlinter`, three lines
- `daemon/app_state.py`, `substrate_boundary.py` and `tests/test_language_in_child_722.py`, by the command

### Edits

```
perl -pi -e 's/\bsubstrate\.cli\.interpreter\b/substrate_command_line.interpreter/g' daemon/app_state.py substrate_boundary.py tests/test_language_in_child_722.py
```

**`.importlinter`**, lines 7–8, in `root_packages`. Old:

```ini
	substrate
	launch
```

New:

```ini
	substrate
	substrate_command_line
	launch
```

Line 53, in `public-names-only`. Old:

```ini
	substrate.cli.utils
```

New:

```ini
	substrate_command_line.utils
```

Line 74, in `session-below-daemon`. Old:

```ini
	substrate.cli
```

New:

```ini
	substrate_command_line
```

### Content assertions

- `sh -c '! git grep -nP "\bsubstrate\.cli\b" -- "*.py" .importlinter ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" ":(exclude)harness/fixtures"'`
- Both contracts fail on a planted import, so each checks what it names. Each command puts the file back, and exits 0 only when `lint-imports` exits 1:

```
sh -c 'printf "from substrate_command_line.utils import rendered\n" >> daemon/waits.py; uv run --project . lint-imports >/dev/null; code=$?; git checkout HEAD -- daemon/waits.py; test "$code" -eq 1'
sh -c 'printf "from substrate_command_line import interpreter\n" >> topologies/session/termination.py; uv run --project . lint-imports >/dev/null; code=$?; git checkout HEAD -- topologies/session/termination.py; test "$code" -eq 1'
```

### Command exit codes

- `uv run --project . ruff check daemon/app_state.py substrate_boundary.py tests/test_language_in_child_722.py` returns 0
- `uv run --project . ruff format --check daemon/app_state.py substrate_boundary.py tests/test_language_in_child_722.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python -m pytest tests/test_language_in_child_722.py tests/test_server.py tests/test_substrate_import_boundary.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_language_in_child_722.py` starts a child with the environment `own_interpreter_env` gives.

## rules

- 9: the contracts read the package where it is.

## done criteria

No file of the app names `substrate.cli`, and both contracts refuse the command line.

## notes

import-linter skips a forbidden module it cannot find, as long as its package is one of the roots (`DECK-testing-and-commands.md`), so since card 113 the line `substrate.cli.utils` has checked nothing. A planted import is the proof that the new line does. The graph is built from the source, so the name `rendered` need not exist.

`substrate_command_line.utils` is a module inside an installed package. import-linter refuses a submodule of an external package as a forbidden module, so the package is a root.

Card 420 adds the contract that closes the rest of the package to the whole app.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Three imports and the setting that names them, one concept.
