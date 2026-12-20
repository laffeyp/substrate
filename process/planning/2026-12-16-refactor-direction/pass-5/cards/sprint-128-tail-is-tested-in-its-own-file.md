---
id: 128
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 128 — `tail` is tested in its own file

## scope

The two tests of `substrate tail` in `tests/substrate_command_line/test_command_line.py` move to `test_tail.py`, on the record that file makes.

## prerequisites

- 113 (moves both files)
- 127 (changes `test_command_line.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_command_line/test_tail.py`, as card 113 leaves it
- `tests/substrate_command_line/test_command_line.py`, as card 127 leaves it
- `src/substrate_command_line/tail.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of the two tests is made in `test_tail.py`, and the four tests there stay as they are.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_command_line/test_tail.py`
- `tests/substrate_command_line/test_command_line.py`

### Edits

**`test_command_line.py`**. Line numbers are those of `tests/cli/test_command_line.py` at `de6c351f`. Lines 245–262 go, from `def test_tail_aligned_and_jsonl` to the end of `test_tail_filters_compose`, with the two empty lines after them.

**`test_tail.py`**. Line numbers are those of `tests/cli/test_tail.py` at `de6c351f`.

Line 3. Old:

```python
"""Tests which events `substrate tail` prints, by Producer and by seq, and that it can follow."""
```

New:

```python
"""Tests how `substrate tail` prints events, which ones it picks, and that it can follow."""
```

Line 13. Old:

```python
from substrate.event.kinds import RUN_FINALISED
```

New:

```python
from substrate.event.kinds import RUN_FINALISED, RUN_STARTED
```

Line 50. Old:

```python
def test_tail_prints_the_events_of_one_kind_of_producer(record: Path) -> None:
```

New:

```python
def test_tail_prints_one_aligned_line_for_each_event(record: Path) -> None:
    result = CliRunner().invoke(main, ["tail", str(record)])

    lines = result.stdout.splitlines()
    assert result.exit_code == 0, result.output
    assert lines[0].split()[:2] == ["seq=0", RUN_STARTED]
    assert [line.split()[0] for line in lines] == [f"seq={frame['seq']}" for frame in _tail(record)]
    assert "text=tides" in result.stdout


def test_tail_prints_each_event_whole_as_json(record: Path) -> None:
    assert _tail(record) == list(read_record(record))


def test_tail_prints_the_events_of_the_kinds_it_is_given(record: Path) -> None:
    frames = _tail(record, "--kind", f"Note,{RUN_FINALISED}")

    assert [frame["kind"] for frame in frames] == ["Note", "Note", RUN_FINALISED]


def test_tail_prints_the_events_of_one_kind_of_producer(record: Path) -> None:
```

Line 14. Old:

```python
from substrate.producer.producer import Producer
```

New:

```python
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
```

### Content assertions

- `sh -c '! grep -n "def test_tail" tests/substrate_command_line/test_command_line.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_command_line/test_tail.py tests/substrate_command_line/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_command_line/test_tail.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_command_line/test_tail.py tests/substrate_command_line/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_command_line/test_tail.py tests/substrate_command_line/test_command_line.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 10: a file is named for the command it tests.
- 21: the JSON form is compared with the record, where the old test looked for one piece of text in it.

## done criteria

A person who changes `tail.py` finds its tests in one file.

## notes

`test_tail_aligned_and_jsonl` is the first two new tests, and `test_tail_filters_compose` is the third, which also gives two kinds at once, as the option allows.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
