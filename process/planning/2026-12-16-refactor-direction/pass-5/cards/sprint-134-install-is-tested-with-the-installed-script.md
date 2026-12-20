---
id: 134
status: superseded
phase: 5
pass_kind: architecture
---

# Sprint 134 — `install` is tested with the script that is installed

Superseded under E5 on 2026-12-20 by cards 1126 and 1127 after two build stops. Do not execute this card. `DECK-recut-134.md` records the recut and review.

## scope

The test of `substrate install` in `tests/substrate_command_line/test_main_module.py`, which replaced a private function, becomes three tests in `test_install.py` that link the script the environment holds. `test_main_module.py` keeps the test of `python -m substrate`.

## prerequisites

- 113 (moves both files)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_command_line/test_main_module.py`, as card 113 leaves it
- `tests/substrate_command_line/test_install.py`, as card 113 leaves it
- `src/substrate_command_line/install.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of the moved test is made in `test_install.py`, and the three tests there stay as they are.
- Nothing is written outside the folder of a test.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_command_line/test_main_module.py`
- `tests/substrate_command_line/test_install.py`

### Edits

**`test_main_module.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `python -m substrate` is the command `substrate`."""

import subprocess
import sys
from pathlib import Path

from msgspec import Struct

from substrate.producer.producer import Producer
from substrate.topology.topology import Initial, Topology


class Note(Struct, frozen=True):
    text: str


async def write(topic):
    yield Note(text=topic)


_WRITER = Producer(write, (Note,))
_ESSAY = Topology(producers=(_WRITER,), initial=(Initial(_WRITER, "tides"),))


async def test_python_m_substrate_runs_a_verb(tmp_path: Path) -> None:
    await _ESSAY.run(tmp_path)

    finished = subprocess.run(
        [sys.executable, "-m", "substrate", "replay", str(tmp_path)],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )

    assert finished.returncode == 0, finished.stderr
    assert "replay successful" in finished.stdout
```

**`test_install.py`**. Line numbers are those of `tests/cli/test_install.py` at `de6c351f`.

Line 3. Old:

```python
"""Tests what `substrate install` does with a file, a link and a profile that are already there."""
```

New:

```python
"""Tests what `substrate install` links and writes, and what it does with what is already there."""
```

Line 5. Old:

```python
from pathlib import Path
```

New:

```python
import sysconfig
from pathlib import Path
```

Line 22. Old:

```python
def test_a_file_in_the_way_is_left_as_it_is(home: Path) -> None:
```

New:

```python
def test_the_command_is_linked_to_the_installed_script(home: Path) -> None:
    result = CliRunner().invoke(main, ["install"])

    link = home / ".local" / "bin" / "substrate"
    assert result.exit_code == 0, result.output
    assert link.is_symlink()
    assert link.resolve() == (Path(sysconfig.get_path("scripts")) / "substrate").resolve()


def test_a_second_install_changes_nothing(home: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SHELL", "/bin/zsh")
    first = CliRunner().invoke(main, ["install"])
    assert first.exit_code == 0, first.output
    link = home / ".local" / "bin" / "substrate"
    linked = link.readlink()

    result = CliRunner().invoke(main, ["install"])

    assert result.exit_code == 0, result.output
    assert link.readlink() == linked
    assert "open a new terminal" in result.stdout
    for profile in (".zshrc", ".zprofile"):
        assert (home / profile).read_text().count("substrate install") == 1


def test_a_folder_that_is_on_path_needs_no_line_in_a_profile(
    home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("SHELL", "/bin/zsh")
    monkeypatch.setenv("PATH", f"{home / '.local' / 'bin'}:/usr/bin")

    result = CliRunner().invoke(main, ["install"])

    assert result.exit_code == 0, result.output
    assert "substrate is ready" in result.stdout
    assert not (home / ".zshrc").exists()


def test_a_file_in_the_way_is_left_as_it_is(home: Path) -> None:
```

### Content assertions

- `sh -c '! git grep -n "_installed_script" -- tests'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_command_line/test_main_module.py tests/substrate_command_line/test_install.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_command_line/test_main_module.py tests/substrate_command_line/test_install.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_command_line/test_main_module.py tests/substrate_command_line/test_install.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_command_line/test_main_module.py tests/substrate_command_line/test_install.py` returns 0

## observation contract

None; the tests are the check. Each sets `HOME` to a folder of its own.

## rules

- 9: the two imports inside a test are gone.
- 21: one test installed three times in two homes. Each of the three behaviors has its test, and only the home and the shell are replaced.

## done criteria

No test of the command line replaces a piece of the project.

## notes

Build correction (E5, 2026-12-20): the subprocess keeps its original 120-second timeout. The split install tests retain both successful invocations, the new-terminal message after the second invocation, and the original zsh case whose existing PATH must leave `.zshrc` absent. The earlier card shortened the timeout and changed or omitted these checks.

`uv run` installs the project in its environment, so the console script is beside the interpreter. Two of the three tests already in `test_install.py` link it.

A file `test_a_second_install…` would find broken is one whose line is added twice; the fixture sets `SHELL` to `/bin/sh`, and this test sets it to zsh, which has two profiles.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
