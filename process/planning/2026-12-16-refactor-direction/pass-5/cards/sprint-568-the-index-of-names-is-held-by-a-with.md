---
id: 568
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 568 — the index of names is held by a `with`

*Committed in substrate-ui.*

## scope

In `topologies/session/session_management/session_catalog/name_index.py` the locked index is a context manager written as one function. The class `_FlockedIndex`, whose lock was no file until it was entered, goes. A taken name is refused in one place, and the file is read by one function.

## prerequisites

- 428 (leaves `NameCollisionError` in its module)
- 567 (leaves `atomic_write_json`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/session_management/session_catalog/name_index.py`, as card 428 leaves it
- `tests/orchestration/registry/test_name_index.py`, `test_name_collision.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The index is read and written under an exclusive lock on `.by-name.lock`, and is written only when the block ends without an error.
- A file that cannot be read, or holds no object, reads as no name.
- `claim` gives the name to the lookup only after the block of its caller has ended well.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/session_management/session_catalog/name_index.py`
- `scripts/dead_code_baseline.json`, one entry goes
- `tests/orchestration/registry/test_name_index.py`, one test more

### Edits

1. **`name_index.py`**, from `import fcntl` to the end of the file. New:

```python
import fcntl
import json
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path

from topologies.session.session_management.session_catalog.exceptions import NameCollisionError
from topologies.session.session_management.session_catalog.manifest_file import atomic_write_json

BY_NAME_FILENAME = "by-name.json"
BY_NAME_LOCK_FILENAME = ".by-name.lock"


def _names_in(text: str) -> dict[str, str]:
    held = json.loads(text)
    return {str(name): str(owner) for name, owner in held.items()} if isinstance(held, dict) else {}


def _refuse_if_taken(index: dict[str, str], name: str, session_id: str) -> None:
    owner = index.get(name, session_id)
    if owner != session_id:
        raise NameCollisionError(name=name, existing_session_id=owner)


class NameIndex:
    def __init__(self, base: Path) -> None:
        self._path = base / BY_NAME_FILENAME
        self._lock_path = base / BY_NAME_LOCK_FILENAME
        self._by_name: dict[str, str] = {}

    def by_name(self, name: str) -> str | None:
        return self._by_name.get(name)

    def merge_from_disk(self) -> None:
        self._by_name = {**self._read(), **self._by_name}

    @contextmanager
    def claim(self, name: str, session_id: str) -> Iterator[None]:
        with self._changing() as index:
            _refuse_if_taken(index, name, session_id)
            index[name] = session_id
            yield

    def rename(self, session_id: str, old_name: str | None, new_name: str) -> None:
        with self._changing() as index:
            _refuse_if_taken(index, new_name, session_id)
            if old_name is not None:
                index.pop(old_name, None)
            index[new_name] = session_id

    def release(self, name: str, session_id: str) -> None:
        with self._changing() as index:
            if index.get(name) == session_id:
                del index[name]

    def prune(self, is_known: Callable[[str], bool]) -> None:
        with self._changing() as index:
            for name in [name for name, owner in index.items() if not is_known(owner)]:
                del index[name]

    @contextmanager
    def _changing(self) -> Iterator[dict[str, str]]:
        self._lock_path.parent.mkdir(parents=True, exist_ok=True)
        with self._lock_path.open("a", encoding="utf-8") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            index = self._read()
            yield index
            self._by_name = dict(index)
            atomic_write_json(self._path, index)

    def _read(self) -> dict[str, str]:
        try:
            with self._path.open("r", encoding="utf-8") as file:
                fcntl.flock(file.fileno(), fcntl.LOCK_SH)
                return _names_in(file.read())
        except (OSError, json.JSONDecodeError):
            return {}
```

2. **`scripts/dead_code_baseline.json`**: `uv run --project . python scripts/check_dead_code.py --prune`. The entry of `exc_type` in `name_index.py` goes, and no other.

3. **`tests/orchestration/registry/test_name_index.py`**, at the end of the file:

```python


@pytest.mark.parametrize("damaged", ["{not json", "[]", ""])
def test_a_damaged_file_reads_as_no_name_and_is_written_whole_again(
    tmp_path: Path, damaged: str
) -> None:
    (tmp_path / "by-name.json").write_text(damaged, encoding="utf-8")
    index = NameIndex(tmp_path)

    index.merge_from_disk()
    with index.claim("reviewer", "s_one"):
        pass

    assert index.by_name("reviewer") == "s_one"
    assert written(tmp_path) == {"reviewer": "s_one"}
```

### Content assertions

- `sh -c '! grep -nE "_FlockedIndex|_flocked|Any|LOCK_UN" topologies/session/session_management/session_catalog/name_index.py'`
- `sh -c '! grep -n "exc_type" scripts/dead_code_baseline.json'`

### Command exit codes

- `uv run --project . ruff check topologies/session/session_management/session_catalog/name_index.py tests/orchestration/registry/test_name_index.py` returns 0
- `uv run --project . ruff format --check topologies/session/session_management/session_catalog/name_index.py tests/orchestration/registry/test_name_index.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,N818,SIM115 topologies/session/session_management/session_catalog/name_index.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_management/session_catalog/name_index.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/registry tests/test_server_session_by_name.py -q -p no:cacheprovider` returns 0

## observation contract

`test_a_second_process_holding_the_lock_file_blocks_a_rename` holds the lock from another program. `test_name_collision.py` starts ten threads for one name. The new test reads three damaged files.

## rules

- 12: `contextlib.contextmanager` is the `with` the class wrote out.
- 15: the index holds a lock only inside its block, and no object stands half made.
- 19: closing the lock file gives the lock back, and the `with` closes it whatever happens.

## done criteria

The index is read in one function, and changed inside one `with`.

## notes

`flock` ends when the file is closed (the Python library's `fcntl`, and flock(2)): the `with` closes both files at the end of the block, so no unlock is written.

The map in memory took the index before the file was written: `claim`, `rename`, `release` and `prune` set it inside the block, and the file followed at its end. `_changing` keeps that order, so a write that fails leaves the map as it is left today.

The read under the exclusive lock now also takes the shared lock of `by-name.json` itself, as `merge_from_disk` does. No code holds that file's lock exclusively, so it never waits.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module, its test and its baseline, one concept.
