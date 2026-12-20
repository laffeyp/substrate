---
id: 420
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 420 — two contracts hold what the app may import

*Committed in substrate-ui.*

## scope

`.importlinter` gains the two contracts of the form: nothing in `topologies/` imports `example_topologies`, and no package of the app imports `substrate_testing`, or `substrate_command_line` but for its `interpreter`.

## prerequisites

- 393 (nothing in `topologies/` imports the tool loop)
- 409, 410 (the app imports both packages by their new names; `substrate_command_line` is a root package)
- 411 (the applications are the only importer of `example_topologies` outside `scripts/` and the tests)
- 419 (the boundary, which imported the assertions of the tests, is gone)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Layers"
- `.importlinter`, as card 419 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No other contract changes.
- The tests may import both packages.

## artifact contract

### Files created

- none

### Files modified

- `.importlinter`

### Edits

Between `nothing-imports-command-line` and `analysis-independent-of-session-runtime`. Old:

```ini
forbidden_modules =
	command_line

[importlinter:contract:analysis-independent-of-session-runtime]
```

New:

```ini
forbidden_modules =
	command_line

[importlinter:contract:session-not-example-topologies]
name = the session imports no example topology
type = forbidden
allow_indirect_imports = True
source_modules =
	topologies
forbidden_modules =
	example_topologies

[importlinter:contract:no-test-helpers-or-command-line-of-substrate]
name = the app imports no test helper of substrate, and of its command line only the interpreter
type = forbidden
allow_indirect_imports = True
source_modules =
	command_line
	daemon
	harness
	launch
	scripts
	topologies
forbidden_modules =
	substrate_command_line
	substrate_testing
ignore_imports =
	daemon.app_state -> substrate_command_line.interpreter

[importlinter:contract:analysis-independent-of-session-runtime]
```

### Content assertions

- Each contract fails on a planted import. Each command puts the file back, and exits 0 only when `lint-imports` exits 1:

```
sh -c 'printf "import example_topologies\n" >> topologies/session/termination.py; uv run --project . lint-imports >/dev/null; code=$?; git checkout HEAD -- topologies/session/termination.py; test "$code" -eq 1'
sh -c 'printf "from substrate_testing import assertions\n" >> daemon/waits.py; uv run --project . lint-imports >/dev/null; code=$?; git checkout HEAD -- daemon/waits.py; test "$code" -eq 1'
sh -c 'printf "from substrate_command_line.run import run\n" >> daemon/waits.py; uv run --project . lint-imports >/dev/null; code=$?; git checkout HEAD -- daemon/waits.py; test "$code" -eq 1'
```

### Command exit codes

- `uv run --project . lint-imports` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python -m pytest tests/test_substrate_import_boundary.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 9: one layer does not import a layer above it, and the contracts say which.

## done criteria

`lint-imports` refuses a session that takes an example topology, and an app that ships a test helper.

## notes

The form says "nothing in the app's Python", so `harness/` and `scripts/` stand among the sources beside the four packages the app ships. Neither imports the two packages today.

`server.py` imports `release_python_home` from the interpreter. It is in no package, so import-linter does not see it.

The line of `ignore_imports` fails when it matches nothing, so it cannot outlive the import it allows. The writer saw this form of contract pass, and fail on a planted import, on two small packages typed for it.

`session-below-daemon` forbids `topologies` and `launch` the whole command line, the interpreter too, and stays.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
