# Sprint 051 — `substrate run` reads the reserved prefix from `event/kinds.py`

---
id: 051
status: pending
phase: 2
pass_kind: architecture
---

## scope

`cli/run.py` cuts the reserved prefix off a failure kind with `RESERVED_PREFIX`, and `cli/utils.py` asks `is_reserved` whether a tailed event is a lifecycle event. The checkable property: the string `"substrate."` is in neither file.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, section 6
- `src/substrate/event/kinds.py`
- `src/substrate/cli/run.py`
- `src/substrate/cli/utils.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- the failure summary names each kind without its prefix, as today
- `--tail` without `--verbose` leaves out the kinds that start with `substrate.`, as today

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/cli/run.py`
- `src/substrate/cli/utils.py`

### Edits

`src/substrate/cli/run.py`, lines 15–16, old:

```python
from substrate.exceptions import BusLockedError, RegistrationError, UnsupportedPlatformError
from substrate.record.record_reader import read_record
```

New:

```python
from substrate.event.kinds import RESERVED_PREFIX
from substrate.exceptions import BusLockedError, RegistrationError, UnsupportedPlatformError
from substrate.record.record_reader import read_record
```

`src/substrate/cli/run.py`, line 39, old:

```python
            short = kind.removeprefix("substrate.")
```

New:

```python
            short = kind.removeprefix(RESERVED_PREFIX)
```

`src/substrate/cli/utils.py`, lines 17–22, old:

```python
from substrate.event.kinds import (
    INPUT_BUILD_FAILED,
    PREDICATE_QUARANTINED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
)
```

New:

```python
from substrate.event.kinds import (
    INPUT_BUILD_FAILED,
    PREDICATE_QUARANTINED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    is_reserved,
)
```

`src/substrate/cli/utils.py`, line 95, old:

```python
            if not verbose and str(env.get("kind", "")).startswith("substrate."):
```

New:

```python
            if not verbose and is_reserved(str(env.get("kind", ""))):
```

### Content assertions

- `grep -Fq "kind.removeprefix(RESERVED_PREFIX)" src/substrate/cli/run.py` returns 0
- `grep -Fq "is_reserved(str(env.get(" src/substrate/cli/utils.py` returns 0
- `sh -c '! grep -Fq "\"substrate.\"" src/substrate/cli/run.py src/substrate/cli/utils.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/run.py src/substrate/cli/utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/run.py src/substrate/cli/utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/cli/test_failure_surfacing.py tests/cli/test_command_line.py -k "surfaces_failures or strict or warning or run_tail"` returns 0

## rules

- 12: `is_reserved(str(env.get("kind", "")))` calls the test `event/kinds.py` already has.
- 16: `kind.removeprefix(RESERVED_PREFIX)` reads the prefix from its one home.

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Neither file writes the prefix, and the checks return 0.

## notes

Existing pieces used: `RESERVED_PREFIX` and `is_reserved`, both in `event/kinds.py`. The two functions are each touched on one line and keep the rest of their bodies. The help text `substrate.* lifecycle events` at `cli/run.py:65` and `:84` is prose for a person and stays. `ANN401` comes on for `cli/` in pass 4, so no check here asks for it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
