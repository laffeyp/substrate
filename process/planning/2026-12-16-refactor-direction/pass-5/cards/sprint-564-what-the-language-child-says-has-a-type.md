---
id: 564
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 564 — what the language child says has a type

*Committed in substrate-ui.*

## scope

In `topologies/session/language_analysis/child_process.py` the two things a child writes when it has no view, the causes of a failure and the place of a damage, are Structs, written and read by the same type. The exit codes have names. The docstring says what the module does and no history.

## prerequisites

- 426 (leaves the errors in their module)
- 562

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/language_analysis/child_process.py`, as card 426 leaves it
- `tests/test_language_in_child_722.py`, `tests/_language_stand_in.py`
- `tests/test_damage_inside_a_record.py`, the test that reads a damaged record in a child

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `child_command`, `main`, `language_view`, `LanguageChildren`, `LANGUAGE_IN_PROCESS_MAX_BYTES` and `_answer` keep their names: the tests replace the first and the third, and a fault names the last as the place it was raised.
- The exit codes are 0, 1 and 2, and the text of each answer is today's.
- The child writes its answer on the standard output it was given, and what anything else prints goes to the error stream.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/language_analysis/child_process.py`
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`child_process.py`**, its docstring. New, in place of the one there:

```python
"""The language view of a large record, computed in a process of its own.

`language_view` holds the interpreter for as long as a record is long. In a child process it leaves
the daemon's interpreter free, and the daemon's thread waits on a pipe. `LanguageChildren` is the
daemon's half: it starts a child, reads its answer, and ends it when the daemon stops or the request
is gone. `main` is the child's half: it writes the view as JSON, or says why there is none. The
child ends itself when its parent has ended.
"""
```

2. The constants. Old:

```python
STDERR_TAIL_BYTES = 2000
DAMAGED_EXIT = 2
```

New:

```python
STDERR_TAIL_BYTES = 2000
STOP_SECONDS = 2.0

VIEW_EXIT = 0
FAILED_EXIT = 1
DAMAGED_EXIT = 2


class _Cause(Struct, frozen=True):
    type: str
    message: str


class _Damage(Struct, frozen=True):
    message: str
    segment: str = ""
    line: int | None = None
    expected_seq: int | None = None
```

3. Its imports. Old:

```python
import msgspec
from substrate import CRCMismatchError, RecordGapError, SegmentDamagedError
```

New:

```python
import msgspec
from msgspec import Struct
from substrate import CRCMismatchError, RecordGapError, SegmentDamagedError
```

4. `_holds_at_most`. Old:

```python
    for _folder, _names, files in os.walk(record_root):
        for name in files:
            total += os.stat(os.path.join(_folder, name)).st_size
```

New:

```python
    for folder, _, files in os.walk(record_root):
        for name in files:
            total += os.stat(os.path.join(folder, name)).st_size
```

5. `_rebuild`, `_damage_of`, `_rebuild_damage` and `_answer`, the four functions between `_collect` and `LanguageChildren`. New:

```python
def _failure_of(causes: list[_Cause]) -> Exception:
    first, *below = [
        cast(Exception, type(cause.type, (Exception,), {})(cause.message)) for cause in causes
    ]
    raised = first
    for cause in below:
        raised.__cause__ = cause
        raised = cause
    return first


def _damage_of(error: RecordGapError | CRCMismatchError) -> _Damage:
    if not isinstance(error, SegmentDamagedError):
        return _Damage(str(error))
    return _Damage(str(error), error.segment, error.line, error.expected_seq)


def _error_of(damage: _Damage) -> CRCMismatchError:
    if damage.expected_seq is None:
        return CRCMismatchError(damage.message)
    return SegmentDamagedError(
        damage.message,
        frames=[],
        cut=0,
        segment=damage.segment,
        line=damage.line,
        expected_seq=damage.expected_seq,
    )


def _answer(code: int, stdout: bytes, stderr: bytes) -> dict[str, Any]:
    if code == VIEW_EXIT:
        return msgspec.json.decode(stdout, type=dict[str, Any])
    if code == DAMAGED_EXIT:
        raise _error_of(msgspec.json.decode(stdout, type=_Damage))
    if code == FAILED_EXIT:
        raise _failure_of(msgspec.json.decode(stdout, type=list[_Cause]))
    tail = stderr[-STDERR_TAIL_BYTES:].decode("utf-8", errors="replace").strip()
    raise ChildDiedError(f"the language child ended with code {code}: {tail}")
```

6. In `LanguageChildren.stop_all`. Old:

```python
            try:
                proc.wait(timeout=2.0)
            except subprocess.TimeoutExpired:
                pass
```

New:

```python
            with contextlib.suppress(subprocess.TimeoutExpired):
                proc.wait(timeout=STOP_SECONDS)
```

and `import contextlib` stands above `import os`.

7. `_chain`, the whole function. New:

```python
def _causes_of(error: BaseException) -> list[_Cause]:
    causes: list[_Cause] = []
    link: BaseException | None = error
    while link is not None and len(causes) < CAUSE_LEVELS:
        causes.append(_Cause(type(link).__name__, str(link)))
        link = link.__cause__
    return causes
```

8. `main`, its `try`. Old:

```python
    try:
        body, code = msgspec.json.encode(language_view(record_root)), 0
    except (RecordGapError, CRCMismatchError) as exc:
        body, code = msgspec.json.encode(_damage_of(exc)), DAMAGED_EXIT
    except Exception as exc:  # noqa: BLE001 — every failure is reported to the daemon, which answers it
        body, code = msgspec.json.encode(_chain(exc)), 1
```

New:

```python
    try:
        body, code = msgspec.json.encode(language_view(record_root)), VIEW_EXIT
    except (RecordGapError, CRCMismatchError) as exc:
        body, code = msgspec.json.encode(_damage_of(exc)), DAMAGED_EXIT
    except Exception as exc:  # noqa: BLE001 — every failure is reported to the daemon, which answers it
        body, code = msgspec.json.encode(_causes_of(exc)), FAILED_EXIT
```

9. **`WORKING_AGREEMENT.md`**, the row of the module, its last cell. Old:

```
Sprint 722; moved to this path by sprint 220. `LanguageViews` calls it;
```

New:

```
`LanguageViews` calls it;
```

### Content assertions

- `sh -c '! grep -nE "sprint|said\[|getattr|assert " topologies/session/language_analysis/child_process.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/language_analysis/child_process.py` returns 0
- `uv run --project . ruff format --check topologies/session/language_analysis/child_process.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,N818,S110,SIM115 topologies/session/language_analysis/child_process.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/language_analysis/child_process.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_private_imports.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/test_language_in_child_722.py tests/test_session_language_single_flight.py tests/test_damage_inside_a_record.py -q -p no:cacheprovider` returns 0

## observation contract

`test_language_in_child_722.py` starts real children: the bytes of a view, the text of a failure with and without a cause, a child that dies, the threshold, the stop and the hang-up. `test_damage_inside_a_record.py` reads a damaged record through a child and gets the words that name the place.

## rules

- 16: data written by one process and read by the other is a Struct, and both use the one type.
- 19: the failure of a child keeps its causes.
- 8: the docstring tells no sprint and no measurement of a day.

## done criteria

No key of a dict is known to both halves.

## notes

`RecordGapError` has no place and was read through `getattr` with defaults; `_Damage` has the same defaults. A child that fails always writes one cause at least, so `first` exists, where an `assert` said so.

The parent-watch thread and `os._exit` stay as they are: the child must end even while it measures.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module, one concept.
