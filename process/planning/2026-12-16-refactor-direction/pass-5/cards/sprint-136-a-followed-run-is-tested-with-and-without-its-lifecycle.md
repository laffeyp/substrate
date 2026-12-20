---
id: 136
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 136 — a followed run is tested with its lifecycle and without it

## scope

In `tests/substrate_command_line/test_utils.py`, the test of a followed run that took two booleans by place takes none: the kinds it prints are compared for each of the two ways to follow.

## prerequisites

- 113 (moves the file)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_command_line/test_utils.py`, as card 113 leaves it
- `src/substrate_command_line/utils.py`, `follow_run`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of the file stays. `test_a_module_in_a_package_may_import_its_own_package`, which holds `_make_package_importable` to its work, does not change.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_command_line/test_utils.py`

### Edits

Lines 85–94 of `tests/cli/test_utils.py` at `de6c351f`. Old:

```python
@pytest.mark.parametrize(("lifecycle", "are_shown"), [(False, False), (True, True)])
async def test_a_followed_run_prints_its_events(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], lifecycle: bool, are_shown: bool
) -> None:
    result = await follow_run(_ESSAY.run(tmp_path), tmp_path, lifecycle=lifecycle)

    printed = capsys.readouterr().err
    assert result.status is RunStatus.FINALISED
    assert "text=tides" in printed
    assert ("substrate.RunFinalised" in printed) is are_shown
```

New:

```python
async def test_a_followed_run_prints_the_events_of_the_application(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    result = await follow_run(_ESSAY.run(tmp_path), tmp_path, lifecycle=False)

    (printed,) = capsys.readouterr().err.splitlines()
    assert result.status is RunStatus.FINALISED
    assert printed.split()[1] == "Note"
    assert "text=tides" in printed
    assert "substrate.RunFinalised" not in printed


async def test_a_followed_run_prints_its_lifecycle_when_it_is_asked_to(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    result = await follow_run(_ESSAY.run(tmp_path), tmp_path, lifecycle=True)

    printed = capsys.readouterr().err
    kinds = [line.split()[1] for line in printed.splitlines()]
    assert result.status is RunStatus.FINALISED
    assert "text=tides" in printed
    assert "substrate.RunFinalised" in printed
    assert kinds == [frame["kind"] for frame in read_record(tmp_path)]
```

### Content assertions

- `sh -c '! grep -n ": bool" tests/substrate_command_line/test_utils.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_command_line` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_command_line/test_utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_command_line/test_utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_command_line/test_utils.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 14: the two booleans always had the same value, and one of them was the expected answer.
- 21: each way to follow a run has a test that names it, and the printed lines are compared with the record.

## done criteria

The codes of the standard find nothing in `tests/substrate_command_line/` once the cards before this one are built.

## notes

Build correction (E5, 2026-12-20): both split tests retain the original finalised-status and `text=tides` assertions. Each also retains the original presence or absence assertion for `substrate.RunFinalised`, alongside the card's kind comparisons. Comparing printed kinds with the record alone cannot replace those checks.

`test_version.py` does not change. It has one test, named for its behavior, and breaks no code.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
