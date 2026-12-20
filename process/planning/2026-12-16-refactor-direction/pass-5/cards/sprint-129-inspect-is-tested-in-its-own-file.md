---
id: 129
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 129 — `inspect` is tested in its own file

## scope

`tests/substrate_command_line/test_inspect.py` also holds the test of `inspect --why` from `test_command_line.py`, which goes from there, and the one of a Producer the record does not hold from `test_failure_surfacing.py`, which goes from there in card 133.

## prerequisites

- 113 (moves the files)
- 128 (changes `test_command_line.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_command_line/test_inspect.py`, as card 113 leaves it
- `tests/substrate_command_line/test_command_line.py`, as card 128 leaves it
- `tests/substrate_command_line/test_failure_surfacing.py`, the test `test_inspect_bad_producer_ref_is_clean_error`
- `src/substrate_command_line/inspect.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of the two tests is made in `test_inspect.py`, and the three tests there keep theirs.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_command_line/test_inspect.py`
- `tests/substrate_command_line/test_command_line.py`

### Edits

**`test_command_line.py`**. Line numbers are those of `tests/cli/test_command_line.py` at `de6c351f`. Lines 265–275 go, the test `test_inspect_why_cites_seq`, with the two empty lines after them.

**`test_inspect.py`**. Line numbers are those of `tests/cli/test_inspect.py` at `de6c351f`.

Lines 41–50, the test of the ancestry. Old:

```python
def test_the_ancestry_of_an_initial_producer_ends_at_the_start_of_the_run(record: Path) -> None:
    started = next(frame for frame in read_record(record) if frame["kind"] == PRODUCER_STARTED)
    instance = started["payload"]["producer"]["instance"]

    result = CliRunner().invoke(
        main, ["inspect", str(record), "--producer", f"write[{instance}]", "--ancestry"]
    )

    assert result.exit_code == EXIT_OK, result.output
    assert result.stdout.startswith(f"write[{instance}]  caused_by RunStarted at seq=")
```

New:

```python
@pytest.fixture
def writer(record: Path) -> str:
    started = next(frame for frame in read_record(record) if frame["kind"] == PRODUCER_STARTED)
    return f"write[{started['payload']['producer']['instance']}]"


def test_the_cause_of_an_initial_producer_is_the_start_of_the_run(
    record: Path, writer: str
) -> None:
    result = CliRunner().invoke(main, ["inspect", str(record), "--producer", writer, "--why"])

    assert result.exit_code == EXIT_OK, result.output
    assert result.stdout.startswith(f"producer={writer}\n")
    assert "caused_by:\n  seq=" in result.stdout
    assert "RunStarted" in result.stdout


def test_the_ancestry_of_an_initial_producer_ends_at_the_start_of_the_run(
    record: Path, writer: str
) -> None:
    result = CliRunner().invoke(main, ["inspect", str(record), "--producer", writer, "--ancestry"])

    assert result.exit_code == EXIT_OK, result.output
    assert result.stdout.startswith(f"{writer}  caused_by RunStarted at seq=")


def test_a_producer_the_record_does_not_hold_is_refused_in_one_line(record: Path) -> None:
    result = CliRunner().invoke(main, ["inspect", str(record), "--producer", "judge", "--why"])

    assert result.exit_code == EXIT_CONFIG
    assert result.stderr.startswith("[config] ")
    assert len(result.stderr.splitlines()) == 1
```

### Content assertions

- `sh -c '! grep -n "inspect_why" tests/substrate_command_line/test_command_line.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_command_line/test_inspect.py tests/substrate_command_line/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_command_line/test_inspect.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_command_line/test_inspect.py tests/substrate_command_line/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_command_line/test_inspect.py tests/substrate_command_line/test_command_line.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 10: a file is named for the command it tests.
- 12: one fixture reads the reference of the Producer for the two tests that need it.

## done criteria

A person who changes `inspect.py` finds its tests in one file.

## notes

The old test of the Producer that is not there asked for an exit code other than 0, for `[config]` and for no `Traceback`. One line that begins with `[config]` is all three.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
