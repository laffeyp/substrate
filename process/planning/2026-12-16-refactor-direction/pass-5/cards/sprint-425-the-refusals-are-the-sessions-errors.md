---
id: 425
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 425 — the refusals are the session's errors

*Committed in substrate-ui.*

## scope

`topologies/session/session_vocabulary/refusals.py` becomes `topologies/session/exceptions.py`, and each of its seven classes takes a name that ends in `Error`. Every importer follows, and `exceptions` takes the layer of the old module in `session-layers`.

## prerequisites

- 408, 416, 419 (change importers, `WORKING_AGREEMENT.md` and `.importlinter`)
- 420 (changes `.importlinter`)
- 424 (changes `tests/orchestration/test_modules_import_alone.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Errors, internal code, tooling"
- `topologies/session/session_vocabulary/refusals.py`
- `daemon/runs/routes_topology.py`, `launch/one_shot_runs.py`, `topologies/session/session_tools/run_topology.py`
- `.importlinter`, the contracts `session-layers` and `members-topologies-session-session_vocabulary`
- `tests/orchestration/vocabulary/test_refusals.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The text of each refusal is the one of today, and so is the answer of each route and tool.
- `StoppingError` still takes no argument.

## artifact contract

### Files created

- `topologies/session/exceptions.py`, by `git mv`

### Files modified

- `topologies/session/session_vocabulary/refusals.py`, removed by the move
- by the command, every `.py` file that names the old module: `daemon/application_services/shutdown.py`, `daemon/runs/routes_topology.py`, `daemon/sessions/routes_agent.py`, `daemon/sessions/routes_turn.py`, `launch/one_shot_runs.py`, `topologies/session/session_tools/run_topology.py`, and in `tests/` `test_one_shot_runs_report.py`, `test_program_stop.py`, `test_runs_in_their_windows.py`, `test_work_refused_while_stopping.py`, `test_refusals.py`, `test_quit_queued_turn_699.py` and `test_modules_import_alone.py`
- `.importlinter`, two lines
- `WORKING_AGREEMENT.md`, three rows, by the command

### Edits

1. The move and the names:

```
git mv topologies/session/session_vocabulary/refusals.py topologies/session/exceptions.py
{ git grep -lzP '\bsession_vocabulary\.refusals\b' -- '*.py' ':(exclude)_deprecated' ':(exclude)runs' ':(exclude)process'; printf 'topologies/session/exceptions.py\0'; } |
  xargs -0 perl -pi -e 's/\btopologies\.session\.session_vocabulary\.refusals\b/topologies.session.exceptions/g; s/\b(UnknownApplication|SessionApplication|MissingInput|NoBuilder|BuilderFailed|UnknownRun|Stopping)\b/$1Error/g'
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --project . ruff format
```

2. **`topologies/session/exceptions.py`**, its docstring. Old:

```python
"""The refusals a one-shot application run and a turn raise, for a caller to map to its own
answer."""
```

New:

```python
"""The errors a one-shot application run and a turn are refused with, which the server's routes and
the session's tools each map to an answer of their own."""
```

3. **`.importlinter`**, in `session-layers`. Old:

```ini
	events : prompt_assembly.resource_names : session_management.state_folders : session_vocabulary.controls : session_vocabulary.kinds : session_vocabulary.prompt_sources : session_vocabulary.refusals : turn_execution.runtime_setup
```

New:

```ini
	events : exceptions : prompt_assembly.resource_names : session_management.state_folders : session_vocabulary.controls : session_vocabulary.kinds : session_vocabulary.prompt_sources : turn_execution.runtime_setup
```

In `members-topologies-session-session_vocabulary`. Old:

```ini
	controls : kinds : prompt_sources : refusals
```

New:

```ini
	controls : kinds : prompt_sources
```

4. **`WORKING_AGREEMENT.md`**, the rows of the one-shot runs, of the refusals and of `ProgramStop`:

```
perl -pi -e 's#topologies/session/session_vocabulary/refusals\.py#topologies/session/exceptions.py#g; s/`(UnknownApplication|SessionApplication|MissingInput|NoBuilder|BuilderFailed|UnknownRun|Stopping)`/`$1Error`/g' WORKING_AGREEMENT.md
```

### Content assertions

- `test ! -e topologies/session/session_vocabulary/refusals.py`
- `sh -c '! git grep -nP "session_vocabulary[./]refusals|\b(UnknownApplication|SessionApplication|MissingInput|NoBuilder|BuilderFailed|UnknownRun|Stopping)\b" -- "*.py" .importlinter WORKING_AGREEMENT.md ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`
- `sh -c 'test "$(grep -c "^class .*Error(Exception):" topologies/session/exceptions.py)" -eq 7'`

### Command exit codes

- `uv run --project . ruff check daemon launch topologies tests` returns 0
- `uv run --project . ruff format --check daemon launch topologies tests` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400 topologies/session/exceptions.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/exceptions.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `sh -c 'git diff HEAD --name-only -z --diff-filter=AMR -- "tests/*test_*.py" | xargs -0 uv run --project . python -m pytest tests/orchestration/tools/test_run_topology.py tests/test_server_topology_run_225a.py tests/test_server_topology_status_225d.py tests/test_server_agent_compat.py tests/test_server_session_turn.py -q -p no:cacheprovider'` returns 0

## observation contract

`test_refusals.py` reads the words of each refusal, and the tests of the routes read the 400, 404, 501 and 503 they become.

## rules

- 6: the errors that the server and the tools both read stand in one errors module of the session, and each name ends in `Error`.
- 9: `exceptions` imports nothing and stands in the layer the old module had.

## done criteria

Nothing in the app names `refusals` as a module, and the seven classes stand in `topologies/session/exceptions.py`.

## notes

Thirteen importers take one line each, by one command (direction 25). `tests/orchestration/test_modules_import_alone.py` holds the old module as a string in its list, so the same command puts the new one there.

`BLACKBOARD.md` and the records of `process/` are history and stay. `tests/orchestration/vocabulary/test_refusals.py` keeps its name; `app-tests-session` puts it beside the other tests of the session.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module moved, its importers by one command, one concept.
