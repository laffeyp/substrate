---
id: 996
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 996 — the stand-ins of the server's tests say what they give

*Committed in substrate-ui.*

## scope

Five tests under `tests/backend/` still have an `Any` in the head of a function: a Producer's body, a stand-in for `os.open`, one that always raises, a body sent on as it is, an answer read back, and the builder of a turn's message. Each gets its type. Only annotations and imports change.

## prerequisites

- 425, 501, 573, 604, 613, 617, 618, 626, 640 (change the tests)
- 945, 946, 947 (their places)
- 961, 964, 965, 971, 972 (change them again)

## context_files

- `../standards/python-form.md`, rule 16
- `../sdd-kit-3/AGENTS.md`
- `tests/backend/runs/test_api_record_projection.py`
- `tests/backend/test_server_signals.py`
- `tests/backend/sessions/test_continue_from.py`
- `tests/backend/drivers/test_pty_routes.py`
- `tests/backend/application_services/test_work_refused_while_stopping.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No line that runs changes, and no test or case.

## artifact contract

### Files created

- none

### Files modified

- the five tests under `context_files`

### Edits

1. **`tests/backend/runs/test_api_record_projection.py`**. With its imports, new:

```python
from collections.abc import AsyncIterator
```

The head of `_writer`. New:

```python
async def _writer(_inp: object) -> AsyncIterator[Big | Note]:
```

The head of `_small`. New:

```python
async def _small(_inp: object) -> AsyncIterator[Note]:
```

In `_BlobOpens.__init__`, the head of `counting`. New:

```python
        def counting(path: str | os.PathLike[str], *args: object, **kwargs: object) -> int:
```

2. **`tests/backend/test_server_signals.py`**. With its imports, new:

```python
from typing import NoReturn
```

In `test_create_turn_refusal_and_fault`, the head of `planted`. New:

```python
        def planted(*_arguments: object, **_keywords: object) -> NoReturn:
```

3. **`tests/backend/sessions/test_continue_from.py`**. In the heads of `_create` and of `test_a_bad_continue_from_is_refused`, `continue_from: Any` becomes `continue_from: object`:

```
perl -pi -e 's/\bcontinue_from: Any\b/continue_from: object/g' tests/backend/sessions/test_continue_from.py
```

4. **`tests/backend/drivers/test_pty_routes.py`**, in the class `Stream`. Old:

```python
    def refusal(self) -> Any:
```

New:

```python
    def refusal(self) -> object:
```

5. **`tests/backend/application_services/test_work_refused_while_stopping.py`**, in `test_a_turn_built_by_its_caller_is_refused_before_the_caller_builds_it`, the head of `build`. New:

```python
    def build(_manifest: SessionManifest, _record_root: Path) -> UserMessage:
```

With its imports, new, when card 971 has not brought the name in:

```python
from topologies.session.session_management.session_catalog.manifest import SessionManifest
```

6. The imports left over and the format:

```
FILES="tests/backend/runs/test_api_record_projection.py tests/backend/test_server_signals.py tests/backend/sessions/test_continue_from.py tests/backend/drivers/test_pty_routes.py tests/backend/application_services/test_work_refused_while_stopping.py"
uv run --project . ruff check --select F401,F811 --fix --quiet $(echo $FILES)
uv run --project . ruff format $(echo $FILES)
```

### Content assertions

- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,F401,F811,F821 tests/backend/runs/test_api_record_projection.py tests/backend/test_server_signals.py tests/backend/sessions/test_continue_from.py tests/backend/drivers/test_pty_routes.py tests/backend/application_services/test_work_refused_while_stopping.py` returns 0
- `test "$(git diff HEAD --name-only | wc -l)" -eq 5`

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/backend/runs/test_api_record_projection.py tests/backend/test_server_signals.py tests/backend/sessions/test_continue_from.py tests/backend/drivers/test_pty_routes.py tests/backend/application_services/test_work_refused_while_stopping.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 16: `object` says that the test hands a value on or compares it. `NoReturn` says that a stand-in never answers.

## done criteria

Ruff finds no `Any` in the head of a function in these five files.

## notes

`counting` passes on what it is given, so its other arguments stay as card 971 leaves them. The head is given whole because that card may have written it already.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Annotations only, one concept.
