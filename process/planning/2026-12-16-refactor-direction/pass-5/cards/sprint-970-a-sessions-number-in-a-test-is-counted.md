---
id: 970
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 970 — a session's number in a test is counted

*Committed in substrate-ui.*

## scope

Two test files number the sessions they make with a global that a function writes. Each takes the next number from a counter.

## prerequisites

- 947, 954 (the places of the files)
- 961, 965 (change their imports)

## context_files

- `../standards/python-form.md`, rules 12 and 18
- `../sdd-kit-3/AGENTS.md`
- `tests/backend/application_services/test_server_shutdown_skips_fresh_sessions.py`
- `tests/topologies/session/turn_execution/test_first_turn_uses_run.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The ids are those of today: `s_shut_001` and `s_test_001` first, then the next.

## artifact contract

### Files created

- none

### Files modified

- `tests/backend/application_services/test_server_shutdown_skips_fresh_sessions.py`
- `tests/topologies/session/turn_execution/test_first_turn_uses_run.py`

### Edits

1. In both files, with the imports of the standard library, new:

```python
import itertools
```

In both. Old:

```python
_COUNTER = 0
```

New:

```python
SESSION_NUMBERS = itertools.count(1)
```

2. **`test_server_shutdown_skips_fresh_sessions.py`**, in `_create_fresh`. Old:

```python
    global _COUNTER
    _COUNTER += 1
    sid = f"s_shut_{_COUNTER:03d}"
```

New:

```python
    sid = f"s_shut_{next(SESSION_NUMBERS):03d}"
```

3. **`test_first_turn_uses_run.py`**, in `_create_deterministic`. Old:

```python
    global _COUNTER
    _COUNTER += 1
    sid = f"s_test_{_COUNTER:03d}"
```

New:

```python
    sid = f"s_test_{next(SESSION_NUMBERS):03d}"
```

4. `uv run --project . ruff format tests/backend/application_services/test_server_shutdown_skips_fresh_sessions.py tests/topologies/session/turn_execution/test_first_turn_uses_run.py`

### Content assertions

- `uv run --project . ruff check --isolated --select PLW0603 tests` returns 0
- `sh -c '! git grep -n "_COUNTER" -- "tests/*.py"'`

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/backend/application_services/test_server_shutdown_skips_fresh_sessions.py tests/topologies/session/turn_execution/test_first_turn_uses_run.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: `itertools.count` is the standard library's counter.
- 18: no function writes a global.

## done criteria

Ruff finds no `global` under `tests/`.

## notes

Both helpers also create a session with the same eight fields as a dozen others do. The deck lists them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one change.
