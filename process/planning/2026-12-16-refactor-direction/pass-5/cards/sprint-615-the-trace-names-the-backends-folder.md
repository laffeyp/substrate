---
id: 615
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 615 — the trace names the backend's folder

*Committed in substrate-ui.*

## scope

In `backend/trace.py` the folder whose frames a fault may name is `_BACKEND_DIR`, the traceback has its type, and the imports stand in their groups. The docstring says what the module holds.

## prerequisites

- 602 (takes `_LAUNCH_DIR` out), 604 (changes `report_run_started`)

## context_files

- `../standards/python-form.md`, rules 8, 16 and 17
- `../sdd-kit-3/AGENTS.md`
- `backend/trace.py`
- `tests/test_server_faults.py`

## signal contract

### Emits

- none — behavior-preserving. No payload changes.

### Consumes

- the files under `context_files`

### Invariants

- Every rule of `_AREA_RULES` stays, in its order.
- `server.jsonl` has the same fields in the same order, and its losses are told as before.

## artifact contract

### Files created

- none

### Files modified

- `backend/trace.py`
- `tests/test_server_faults.py`, by the command

### Edits

1. The name, in the module and its test:

```
perl -pi -e 's/\b_DAEMON_DIR\b/_BACKEND_DIR/g' backend/trace.py tests/test_server_faults.py
```

2. **`backend/trace.py`**, its docstring. Old:

```python
"""The server's trace: the launch-trace writer and the function name a fault reports."""
```

New:

```python
"""The server's trace: its writer, the area of a route, and the function a fault came from."""
```

Its imports. Old:

```python
import traceback
from typing import Any

from topologies.session.session_management.session_catalog.manifest import SessionManifest
from signals_gen import ApiRefusedArea, SessionCreatedContinuedFrom, Signal

```

New:

```python
import traceback
from types import TracebackType
from typing import Any

from signals_gen import ApiRefusedArea, SessionCreatedContinuedFrom, Signal
from topologies.session.session_management.session_catalog.manifest import SessionManifest

```

In `install_fault_hooks`. Old:

```python
    def on_main(kind: type[BaseException], value: BaseException, tb: Any) -> None:
```

New:

```python
    def on_main(
        kind: type[BaseException], value: BaseException, trace: TracebackType | None
    ) -> None:
```

Old:

```python
        before_sys(kind, value, tb)
```

New:

```python
        before_sys(kind, value, trace)
```

### Content assertions

- `sh -c '! git grep -n "_DAEMON_DIR" -- "*.py" ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`

### Command exit codes

- `uv run --project . ruff check backend/trace.py tests/test_server_faults.py` returns 0
- `uv run --project . ruff format --check backend/trace.py tests/test_server_faults.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,E722,BLE001,S110 backend/trace.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/trace.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `npm run --silent signals` returns 0
- `uv run --project . python -m pytest tests/test_server_faults.py tests/test_server_signals.py tests/test_files_list_441.py tests/test_file_routes_guards.py tests/orchestration/session/test_session_owners.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_server_faults.py` raises in a route, in a thread and in a background run, and reads what the trace names.

## rules

- 8: the first line says what the module holds.
- 16: the traceback has its type.
- 17: the name of a path is the name of the folder.

## done criteria

No code of the standard finds anything in the module.

## notes

`_Trace` reads its three settings from the environment when the module is imported, and `TRACE` is the one writer of the process. Electron sets them before it starts the server, and the tests before they import it. It stays so.

A payload stays a dict. Its fields are those of the vocabulary, which `scripts/check_vocabulary_parity.ts` holds each `emit` to.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its test, one concept.
