---
id: 055
status: pending
phase: 4
pass_kind: functional
---

# Sprint 055 — the command says what it is for

## scope

`cli/__init__.py` imports the commands at its top and declares them in the group, reads the version from `substrate.__version__`, and says in its docstring and its help what the command line is for. The comment of 2026-12-16 that asked (comment 16) is answered and goes. `tests/cli/test_version.py` covers the version.

## prerequisites

- 045, 046, 047, 048, 049, 050, 051, 052, 053 (no command's module imports `main` any more)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 4, "The CLI's place"
- `src/substrate/cli/__init__.py`
- `src/substrate/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The ten commands keep their names. `substrate` alone prints the help and exits 0.
- The command that reads a damaged record gives one line of error and exit 1.

## artifact contract

### Files created

- `tests/cli/test_version.py`

### Files modified

- `src/substrate/cli/__init__.py`

### Edits

**`src/substrate/cli/__init__.py`**, line 3 to the end of the file, as card 044 leaves it. Old:

```python
"""The `substrate` command: the kernel's verbs over a run record."""

# NOTE: what is the cli used for? I think this may be stalled out. Thats why substrate needs be
# become a much better more legible version of itself.
from __future__ import annotations

from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _dist_version

import click

from ..exceptions import CRCMismatchError, RecordGapError
from .interpreter import own_interpreter_env, release_python_home


def _resolve_version() -> str:
    try:
        return _dist_version("substrate-kernel")
    except PackageNotFoundError:  # pragma: no cover — bare source tree, no installed metadata
        return "0.0.0"


class RecordReadingGroup(click.Group):
    def invoke(self, context: click.Context) -> object:
        try:
            return super().invoke(context)
        except (CRCMismatchError, RecordGapError) as exc:
            raise click.ClickException(str(exc)) from exc


@click.group(
    cls=RecordReadingGroup,
    invoke_without_command=True,
    help="Substrate — a concurrent streaming dataflow runtime. Read the run record; never the "
    "runtime's mind. Every command cites sequence numbers.",
)
@click.pass_context
@click.version_option(version=_resolve_version(), message="substrate %(version)s")
def main(ctx: click.Context) -> None:
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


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

New:

```python
"""The `substrate` command: it runs a topology from a module and reads the record a run leaves."""

from __future__ import annotations

import click

from .. import __version__
from ..exceptions import CRCMismatchError, RecordGapError
from . import (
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
from .interpreter import own_interpreter_env, release_python_home


class RecordReadingGroup(click.Group):
    def invoke(self, context: click.Context) -> object:
        try:
            return super().invoke(context)
        except (CRCMismatchError, RecordGapError) as error:
            raise click.ClickException(str(error)) from error


@click.group(
    cls=RecordReadingGroup,
    commands=(
        conformance.conformance,
        inspect.inspect,
        install.install_command,
        narrate.narrate,
        replay.replay,
        resume.resume,
        run.run,
        stats.stats,
        tail.tail,
        validate.validate,
    ),
    invoke_without_command=True,
    help="Run a topology from a module into a run record, and read a record: what happened, what "
    "caused it, and whether it replays.",
)
@click.pass_context
@click.version_option(version=__version__, message="substrate %(version)s")
def main(context: click.Context) -> None:
    if context.invoked_subcommand is None:
        click.echo(context.get_help())


__all__ = ["main", "own_interpreter_env", "release_python_home"]
```

**`tests/cli/test_version.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command line gives the version of the library it belongs to."""

from click.testing import CliRunner

import substrate
from substrate.cli import main


def test_the_command_gives_the_version_of_the_library() -> None:
    result = CliRunner().invoke(main, ["--version"])

    assert result.exit_code == 0
    assert result.stdout == f"substrate {substrate.__version__}\n"
```

### Content assertions

- `sh -c '! grep -nE "NOTE:|noqa|add_command|importlib" src/substrate/cli/__init__.py'`
- `sh -c '! grep -rnE "from \. import main" src/substrate/cli'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/__init__.py tests/cli/test_version.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/__init__.py tests/cli/test_version.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select E402,ANN401,SLF001,FBT001 src/substrate/cli src/substrate/__main__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/cli tests/test_structure.py` returns 0

## observation contract

### Expected log substrings

- `substrate --version`: `substrate <version>`, as today.
- `substrate --help`: the sentence above and the ten commands.

## rules

- 9: the imports sit at the top, and the `noqa` that allowed them at the bottom goes.
- 12: the version is computed once, in `substrate/__init__.py`; click's `commands` takes the list.
- 8: the docstring is one sentence that says what the module does.

## done criteria

The command line reads from top to bottom, and its first sentence says what it is for.

## notes

**Comment 16.** "what is the cli used for?" The plan answers it: `python -m` runs an example, and the commands read the records it leaves. `substrate run` also runs a topology from any module, which is how a topology outside the repository gets its record.

**`lint-imports`** runs here because the command line now imports the package itself, `substrate`, and the contracts follow imports through it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
