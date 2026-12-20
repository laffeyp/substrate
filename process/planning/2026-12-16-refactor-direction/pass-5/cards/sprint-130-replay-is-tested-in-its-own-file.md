---
id: 130
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 130 — `replay` is tested in its own file

## scope

The two tests of `substrate replay` in `tests/substrate_command_line/test_command_line.py` move to `test_replay.py`.

## prerequisites

- 113 (moves both files)
- 129 (changes `test_command_line.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_command_line/test_replay.py`, as card 113 leaves it
- `tests/substrate_command_line/test_command_line.py`, as card 129 leaves it
- `src/substrate_command_line/replay.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of the two tests is made in `test_replay.py`, and the three tests there stay as they are.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_command_line/test_replay.py`
- `tests/substrate_command_line/test_command_line.py`

### Edits

**`test_command_line.py`**. Line numbers are those of `tests/cli/test_command_line.py` at `de6c351f`. Lines 278–291 go, from `def test_replay_level2_ok` to the end of `test_replay_level3b_is_deferred_not_silent`, with the two empty lines after them.

**`test_replay.py`**. Line numbers are those of `tests/cli/test_replay.py` at `de6c351f`.

Line 3. Old:

```python
"""Tests the verdicts of `substrate replay` at level 3a, and its comparison of two records."""
```

New:

```python
"""Tests the verdict of `substrate replay` at each level, and its comparison of two records."""
```

Line 36. Old:

```python
async def test_level_3a_holds_for_a_deterministic_run(tmp_path: Path) -> None:
```

New:

```python
async def test_level_2_verifies_the_input_of_every_decision(tmp_path: Path) -> None:
    await _essay(_WRITER, "tides").run(tmp_path)

    result = _replay(tmp_path, "--level", "2")

    assert result.exit_code == EXIT_OK, result.output
    assert "[OK] Level 2 replay successful." in result.stdout
    assert "Decisions verified: 1" in result.stdout


async def test_level_3b_is_said_to_be_deferred(tmp_path: Path) -> None:
    await _essay(_WRITER, "tides").run(tmp_path)

    result = _replay(tmp_path, "--level", "3b")

    assert result.exit_code == EXIT_FAILED
    assert result.stderr.startswith("[deferred] ")


async def test_level_3a_holds_for_a_deterministic_run(tmp_path: Path) -> None:
```

### Content assertions

- `sh -c '! grep -n "def test_replay" tests/substrate_command_line/test_command_line.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_command_line/test_replay.py tests/substrate_command_line/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_command_line/test_replay.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_command_line/test_replay.py tests/substrate_command_line/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_command_line/test_replay.py tests/substrate_command_line/test_command_line.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 10: a file is named for the command it tests.
- 21: each level has its test, and the exit code is the one the command's help gives.

## done criteria

A person who changes `replay.py` finds its tests in one file.

## notes

Level 1 is run by `tests/substrate_command_line/test_main_module.py`, as `python -m substrate replay`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
