---
id: 987
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 987 — a wait for the model passes over a record being written, and nothing else

*Committed in substrate-ui.*

## scope

`wait_model_started` of `tests/support/serving.py` polls a record until its model has started. It caught every exception and passed. It catches what reading a record that is being written can raise, and asks again. `test_server_session_interrupt.py` had a copy of it, with the same fault, and calls it instead.

## prerequisites

- 941, 945 (the places of the files)
- 961, 965, 972 (change `serving.py`)
- 637 (adds a test at the end of `test_server_session_interrupt.py`)

## context_files

- `../standards/python-form.md`, rules 12 and 19
- `../sdd-kit-3/AGENTS.md`
- `tests/support/serving.py`, `tests/backend/sessions/test_server_session_interrupt.py`
- `../substrate/src/substrate/record/record_reader.py`, `read_record`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The name, the arguments and the defaults of `wait_model_started` stay.
- A model that never starts still ends in `AssertionError` after the limit.

## artifact contract

### Files created

- none

### Files modified

- `tests/support/serving.py`
- `tests/backend/sessions/test_server_session_interrupt.py`

### Edits

1. **`tests/support/serving.py`**. With its imports, new:

```python
from substrate import SubstrateError
```

The function `wait_model_started`, whole, with one before it. New:

```python
def _has_started_the_model(record_root: Path, after_seq: int) -> bool:
    try:
        events = list(read_record(record_root))
    except (OSError, SubstrateError):
        return False
    return any(
        event["kind"] == PRODUCER_STARTED
        and event["seq"] > after_seq
        and event["payload"]["producer"]["kind"] == "model"
        for event in events
    )


def wait_model_started(record_root: Path, after_seq: int = -1, timeout: float = 10.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if _has_started_the_model(record_root, after_seq):
            return
        time.sleep(0.02)
    raise AssertionError(f"the model call never started in {record_root}")
```

2. **`tests/backend/sessions/test_server_session_interrupt.py`**. The function `_wait_for_model_started` goes, whole. With its imports, new:

```python
from support.serving import wait_model_started
```

3. Its two calls, the imports left over, the format:

```
perl -pi -e 's/\b_wait_for_model_started\(/wait_model_started(/' tests/backend/sessions/test_server_session_interrupt.py
uv run --project . ruff check --select F401 --fix --quiet tests/support/serving.py tests/backend/sessions/test_server_session_interrupt.py
uv run --project . ruff format tests/support/serving.py tests/backend/sessions/test_server_session_interrupt.py
```

### Content assertions

- No test swallows an error: `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select S110,F401,F811,F821 tests` returns 0
- `test "$(git grep -c 'wait_model_started(' -- tests/backend/sessions/test_server_session_interrupt.py | cut -d: -f2)" -eq 2`
- `sh -c '! git grep -n "_wait_for_model_started" -- tests'`
- A folder with no record is asked again until the limit:

```
SUBSTRATE_HOME="$(mktemp -d)" SUBSTRATE_TRACE_DIR="$(mktemp -d)" SUBSTRATE_BOOT_ID=card uv run --project . python -c '
import sys, tempfile
from pathlib import Path
sys.path[:0] = [".", "tests"]
from support.serving import wait_model_started
try:
    wait_model_started(Path(tempfile.mkdtemp()) / "absent", timeout=0.2)
except AssertionError as error:
    assert "never started" in str(error)
else:
    raise SystemExit("it did not wait for a model")
'
```

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `sh -c 'git grep -lz "wait_model_started" -- "tests/*test_*.py" | xargs -0 uv run --project . python -m pytest -q -p no:cacheprovider'` returns 0

## observation contract

None; the card changes no behavior of the app. The last command runs every test that waits for a model.

## rules

- 12: one copy of the wait. The copy polled every 0.05 seconds, and this one polls every 0.02.
- 19: the specific error, around the fewest lines. `OSError` is a segment renamed between its listing and its opening. `SubstrateError` is the base of what the record's reader raises for a frame cut short or a gap. Any other error is a mistake in the test, and reaches it.

## done criteria

No test passes over an error it does not name.

## notes

A record that does not exist yet gives no events and raises nothing, so the first question of most waits is answered by the empty list.

The old loop could return on events read before the fault. This one asks for the whole record, and asks again 0.02 seconds later.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
