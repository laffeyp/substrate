# Sprint 263 — finish the record-integrity and replay tests

---
id: 263
status: pending
phase: 1
pass_kind: architecture
---

## scope

Bring `tests/record/test_record_integrity.py` and `tests/record/test_replay.py` to the form: each `_support` import moves to the home the form gives the name, `ReplayError` comes from `substrate.record.exceptions`, and each file opens with one plain sentence.

## prerequisites

- The core cards (001–060) that create `src/substrate/event/kinds.py` and `src/substrate/record/exceptions.py` (with `FrameTooLargeError` and `ReplayError` defined in it), and that define `RunStatus` in `src/substrate/runtime/run_result.py` and `BLOB_THRESHOLD_BYTES` in `src/substrate/runtime/payload_resolution.py`.

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, sections "Errors (rule 6)", "Imports of `_support` outside the library" and "Docstrings (rule 8)"
- `tests/record/test_record_integrity.py`
- `tests/record/test_replay.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the context files

### Invariants

- No test is added, removed, skipped or weakened.

## artifact contract

### Files created

none

### Files modified

- `tests/record/test_record_integrity.py`
- `tests/record/test_replay.py`

### Edits

1. `tests/record/test_record_integrity.py`, lines 3–14. Old:

```python
"""Sprint 250: record integrity and the Claim Check (lens audit F009–F040, K250).

Each test is one audit finding, shown red against the old code before the fix:
- F019/F040: an injected event over the blob threshold is offloaded, and one over the frame
  limit no longer makes the record unreadable;
- F020: an append that raises consumes no seq;
- F009/F015: a closed run's manifest keeps its run_id and replay ceiling;
- F029: a pause that a resume followed is not the run's state;
- F012: a frame holding NaN is cut by recovery, not a crash;
- F013: a torn last sidecar line is skipped;
- F038: narration reads an offloaded payload's fields, not its stub.
"""
```

New:

```python
"""Tests record integrity: offloaded injected events, seq gaps, manifests, NaN frames, sidecars."""
```

2. `tests/record/test_record_integrity.py`, lines 25–32. Old:

```python
from substrate._support.kinds import (
    PRODUCER_COMPLETED,
    PRODUCER_STARTED,
    RUN_STARTED,
    RunStatus,
    TERMINATION_MATCHED,
)
from substrate._support.errors import FrameTooLargeError
```

New:

```python
from substrate.event.kinds import (
    PRODUCER_COMPLETED,
    PRODUCER_STARTED,
    RUN_STARTED,
    TERMINATION_MATCHED,
)
from substrate.record.exceptions import FrameTooLargeError
```

3. `tests/record/test_record_integrity.py`, line 40. Old:

```python
from substrate._support.limits import BLOB_THRESHOLD_BYTES
```

New:

```python
from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES
from substrate.runtime.run_result import RunStatus
```

4. `tests/record/test_replay.py`, lines 3–4. Old:

```python
"""Replay engine tests (technical §12): Level 1 (stream/counts), Level 2 (input-hash
verification, D-5), Level 3(a) precondition gate (honest refusal), Level 3(b) deferred."""
```

New:

```python
"""Tests replay at levels 1, 2 and 3a, and its refusal of level 3b and unknown levels."""
```

5. `tests/record/test_replay.py`, line 17. Old:

```python
from substrate._support.limits import BLOB_THRESHOLD_BYTES
```

New:

```python
from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES
```

6. `tests/record/test_replay.py`, line 21. Old:

```python
from substrate.record.replay import ReplayError
```

New:

```python
from substrate.record.exceptions import ReplayError
```

### Content assertions

Each line exits 0.

```sh
grep -Fxq '"""Tests record integrity: offloaded injected events, seq gaps, manifests, NaN frames, sidecars."""' tests/record/test_record_integrity.py
grep -Fxq 'from substrate.event.kinds import (' tests/record/test_record_integrity.py
grep -Fxq 'from substrate.record.exceptions import FrameTooLargeError' tests/record/test_record_integrity.py
grep -Fxq 'from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES' tests/record/test_record_integrity.py
grep -Fxq 'from substrate.runtime.run_result import RunStatus' tests/record/test_record_integrity.py
grep -Fxq '"""Tests replay at levels 1, 2 and 3a, and its refusal of level 3b and unknown levels."""' tests/record/test_replay.py
grep -Fxq 'from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES' tests/record/test_replay.py
grep -Fxq 'from substrate.record.exceptions import ReplayError' tests/record/test_replay.py
sh -c '! grep -q "substrate\.record\.replay import ReplayError" tests/record/test_replay.py'
sh -c '! grep -q "_support" tests/record/test_record_integrity.py tests/record/test_replay.py'
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/record/test_record_integrity.py tests/record/test_replay.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_record_integrity.py tests/record/test_replay.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/record/test_record_integrity.py tests/record/test_replay.py
uv run --locked --extra dev --python 3.12 pytest tests/record/test_record_integrity.py tests/record/test_replay.py
```

## done criteria

Neither file names `_support`, each opens with its sentence, and both pass.

## notes

Line 14 of `test_replay.py`, `from substrate.record.replay import assert_replayable, replay`, stays: those two functions keep their module.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.
