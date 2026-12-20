---
id: 1126
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1126 — install is tested through the installed command

## scope

Add the three install tests from corrected 134 to `tests/substrate_command_line/test_install.py`. They exercise the installed script through `main`. The old combined test remains in `test_main_module.py` until 1127, so every original assertion remains covered at this commit.

## prerequisites

- 113, which moves the file.
- 133, the preceding build step. Run 1126 then 1127 in place of 134, before 135.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_command_line/test_install.py`
- `tests/substrate_command_line/test_main_module.py`
- `src/substrate_command_line/install.py`
- `src/substrate_command_line/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- The files under `context_files`.

### Invariants

- The three existing install tests and every assertion in them remain unchanged.
- The combined install test remains unchanged in this card.
- Test writes stay within the temporary home.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_command_line/test_install.py`

### Edits

Line numbers name the file at `0eab1695`, after 133.

At line 3 replace:

```python
"""Tests what `substrate install` does with a file, a link and a profile that are already there."""
```

with:

```python
"""Tests what `substrate install` links and writes, and what it does with what is already there."""
```

At line 5 replace:

```python
from pathlib import Path
```

with:

```python
import sysconfig
from pathlib import Path
```

At line 22 replace this function header alone:

```python
def test_a_file_in_the_way_is_left_as_it_is(home: Path) -> None:
```

with the following block. Keep the existing function body and all following tests unchanged.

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

- `grep -q '^def test_the_command_is_linked_to_the_installed_script' tests/substrate_command_line/test_install.py` returns 0.
- `grep -q '^def test_substrate_install_links_the_command_and_adds_it_to_path_once' tests/substrate_command_line/test_main_module.py` returns 0.

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_command_line/test_install.py` returns 0.
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_command_line/test_install.py` returns 0.
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_command_line/test_install.py` returns 0.
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_command_line/test_install.py tests/substrate_command_line/test_main_module.py` returns 0.
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0.

## observation contract

The scoped tests invoke the public command in temporary homes. No app operation or new runtime signal is required.

## rules

Rules 11–21: each new test checks one install behavior through `main`; only the environment is replaced. Reuse the existing `home` fixture, `CliRunner`, `main`, `Path` and standard-library `sysconfig`. No new helper, class, dependency or production interface is introduced.

## done criteria

The three new tests pass alongside the unchanged original tests, including the combined test in the other file.

## notes

This is the first half of the E5 recut of 134. The private-reference absence assertion belongs to 1127, after that reference is removed. The environment supplied by `uv run` installs the console script. Both invocations in the second-install test retain their exit-code assertions; the second output retains the new-terminal message. The existing-PATH case remains zsh and asserts `.zshrc` is absent.

Commit only the changed test file through the normal hook: `git -c core.hooksPath=.githooks commit -m "pass 5, card 1126: install is tested through the installed command"`. Never skip the hook.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Context names the source and existing parts used.
- [x] Emits names no new signal.
- [x] Assertions and commands are runnable and require exit 0.
- [x] The tests supply the observation contract.
- [x] One file, one concept.
