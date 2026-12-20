---
id: 346
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 346 — a repr is looked for where errors are recorded

## scope

`test_no_record_site_writes_a_repr` reads the modules that write an error into a record, not two re-exports. `test_resume.py` loses a function and a class that nothing uses.

## prerequisites

- 112 (changes an import in both files)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/runtime/test_errors_name_the_value.py`
- `tests/runtime/test_resume.py`
- `src/substrate_testing/exception_repr_sites.py`, as card 112 moves it

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- No test goes, and no assertion.

## artifact contract

### Files created

- none

### Files modified

- `tests/runtime/test_errors_name_the_value.py`
- `tests/runtime/test_resume.py`

### Edits

**`test_errors_name_the_value.py`**. Old:

```python
from collections.abc import AsyncIterator
from pathlib import Path

from msgspec import Struct
```

New:

```python
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from msgspec import Struct
```

Old:

```python
def _real_oserror(path: Path) -> OSError:
    try:
        path.open()
    except OSError as exc:
        return exc
    raise AssertionError("the path exists")


def test_an_oserror_names_its_path(tmp_path: Path) -> None:
    missing = tmp_path / "no-such-folder" / "file.txt"
    text = describe_error(_real_oserror(missing))
    assert text.startswith("FileNotFoundError: ")
    assert str(missing) in text


def test_a_chained_error_names_its_cause(tmp_path: Path) -> None:
    missing = tmp_path / "gone"
    try:
        try:
            missing.open()
        except OSError as inner:
            raise RuntimeError("could not load the role file") from inner
    except RuntimeError as outer:
        text = describe_error(outer)
    assert text.startswith(
```

New:

```python
def test_an_oserror_names_its_path(tmp_path: Path) -> None:
    missing = tmp_path / "no-such-folder" / "file.txt"
    with pytest.raises(FileNotFoundError) as raised:
        missing.read_text()

    text = describe_error(raised.value)

    assert text.startswith("FileNotFoundError: ")
    assert str(missing) in text


def test_a_chained_error_names_its_cause(tmp_path: Path) -> None:
    missing = tmp_path / "gone"
    with pytest.raises(RuntimeError) as raised:
        try:
            missing.read_text()
        except FileNotFoundError as inner:
            raise RuntimeError("could not load the role file") from inner

    text = describe_error(raised.value)

    assert text.startswith(
```

Old:

```python
    offenders = sites_writing_a_repr(
        ["runtime/execution.py", "bus/bus.py", "topology/definition.py"]
    )
    assert not offenders, offenders
```

New:

```python
    offenders = sites_writing_a_repr(
        [
            "bus/open_bus.py",
            "producer/supervisor.py",
            "termination/terminator.py",
            "topology/run_start.py",
            "topology/runtime.py",
            "topology/topology.py",
            "trigger/firing.py",
        ]
    )
    assert not offenders, offenders
```

**`test_resume.py`**. Old:

```python
def make_approval():
    return ApprovalGranted(approved=True)


async def test_pause_then_resume_in_fresh_runtime_continues_with_continuous_seq(tmp_path):
```

New:

```python
async def test_pause_then_resume_in_fresh_runtime_continues_with_continuous_seq(tmp_path):
```

Old:

```python
    class RunStarted(Struct, frozen=True):
        pass

    reserved = type("Reserved", (Struct,), {})
    reserved.__name__ = "substrate.Injected"
    with pytest.raises(RegistrationError, match="reserved"):
        await Runtime(root, persistent=True).resume(pause_resume_topology, resume_event=reserved())
```

New:

```python
    class Reserved(Struct, frozen=True):
        pass

    Reserved.__name__ = "substrate.Injected"

    with pytest.raises(RegistrationError, match="reserved"):
        await Runtime(root, persistent=True).resume(pause_resume_topology, resume_event=Reserved())
```

### Content assertions

- `sh -c '! grep -n "runtime/execution.py\|topology/definition.py\|_real_oserror" tests/runtime/test_errors_name_the_value.py'`
- `sh -c '! grep -n "make_approval\|class RunStarted" tests/runtime/test_resume.py'`
- `sh -c 'test "$(grep -rl "describe_error(exc)" src/substrate/bus src/substrate/producer src/substrate/termination src/substrate/topology src/substrate/trigger --include="*.py" | wc -l)" -ge 7'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/test_errors_name_the_value.py tests/runtime/test_resume.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/runtime/test_errors_name_the_value.py tests/runtime/test_resume.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/runtime/test_errors_name_the_value.py tests/runtime/test_resume.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_errors_name_the_value.py tests/runtime/test_resume.py tests/test_structure.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 11: code nobody uses is deleted.
- 12: `pytest.raises` gives the error that was raised.
- 21: a test that reads two files with no code in them checks nothing.

## done criteria

A repr of an exception written by any module that records one fails the test.

## notes

Since pass 3 `runtime/execution.py` and `topology/definition.py` hold only re-exports, and `bus/bus.py` only the declaration of the Bus. What they did stands in the seven modules the new list names: those under the parts that call `describe_error(exc)`. `git grep -n "describe_error(exc)" -- src/substrate` finds them. None writes a repr today.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
