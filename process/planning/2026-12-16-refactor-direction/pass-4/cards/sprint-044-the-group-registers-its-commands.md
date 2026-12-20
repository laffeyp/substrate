---
id: 044
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 044 — the group registers its commands

## scope

`cli/__init__.py` adds each of the ten commands to `main` itself, so that a command's module no longer has to import `main` to be registered. Cards 045 to 053 then take that import out of each module.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/cli/__init__.py`
- `src/substrate/cli/run.py`
- `src/substrate/cli/install.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `main` has the same ten commands under the same names.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/cli/__init__.py`

### Edits

**`src/substrate/cli/__init__.py`**, lines 46–59, to the end of the file. Old:

```python
from . import (  # noqa: E402, F401
    conformance,
    inspect,
    install,
    narrate,
    replay,
    resume,
    run,
    stats,
    tail,
    validate,
)

__all__ = ["main", "own_interpreter_env", "release_python_home"]
```

New:

```python
from . import (  # noqa: E402
    conformance,
    inspect,
    install,
    narrate,
    replay,
    resume,
    run,
    stats,
    tail,
    validate,
)


def _add_commands() -> None:
    main.add_command(conformance.conformance)
    main.add_command(inspect.inspect)
    main.add_command(install.install_command)
    main.add_command(narrate.narrate)
    main.add_command(replay.replay)
    main.add_command(resume.resume)
    main.add_command(run.run)
    main.add_command(stats.stats)
    main.add_command(tail.tail)
    main.add_command(validate.validate)


_add_commands()

__all__ = ["main", "own_interpreter_env", "release_python_home"]
```

### Content assertions

- `sh -c 'test "$(grep -c "^    main.add_command(" src/substrate/cli/__init__.py)" -eq 10'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/cli/test_command_line.py tests/cli/test_main_module.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the group knows its commands, and a command does not know its group.
- 12: uses click's own `Group.add_command`.

## done criteria

A command's module can stop importing `main` and stay in the command line.

## notes

Until cards 045 to 053 run, each command is added twice, by its decorator and here. `add_command` puts a command in a dict under its name, so the second replaces the first with the same object. Card 055 moves the imports to the top of the file, names the commands in the group's declaration, and takes the function out.

**Why a function.** The commands still get their decorator from `main`, which this file defines. With the ten calls at the level of the module, mypy cannot work out the type of a command and reports `Cannot determine type of "conformance"  [has-type]`, one error for each. It reads the body of a function after the modules, when the types are known.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
