# Sprint 024 — `runtime/run_finalisation.py` and `runtime/run_manifest.py` leave `_support`

```yaml
---
id: 024
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `2f3fb7fc` as sprints 001, 002 and 005 leave it.

## scope

Change the three imports in `src/substrate/runtime/run_finalisation.py` and the one in `src/substrate/runtime/run_manifest.py` that name `substrate._support`, so they name `substrate.encoding`, `substrate.exceptions` and `substrate.event`. The property to check: neither file contains `_support`.

## prerequisites

- 001, 002, 005

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/runtime/run_finalisation.py` (88 lines)
- `src/substrate/runtime/run_manifest.py` (98 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change. `RunStarted.config.vocab_version` is still written from `VOCAB_VERSION`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/run_finalisation.py`
- `src/substrate/runtime/run_manifest.py`

### Steps

1. In `src/substrate/runtime/run_finalisation.py`, change lines 12–14.

   Old:

```python
from .._support.encoding import SafeCanonical, try_canonical
from .._support.errors import describe_error
from .._support.kinds import RunFailureReason
```

   New:

```python
from ..encoding import SafeCanonical, try_canonical
from ..exceptions import describe_error
from ..event import RunFailureReason
```

2. In `src/substrate/runtime/run_manifest.py`, change line 12.

   Old:

```python
from .._support.kinds import VOCAB_VERSION
```

   New:

```python
from ..event import VOCAB_VERSION
```

### Content assertions

- `sh -c "! grep -q '_support' src/substrate/runtime/run_finalisation.py src/substrate/runtime/run_manifest.py"` returns 0.
- `grep -c '^from ..exceptions import describe_error$' src/substrate/runtime/run_finalisation.py` prints `1`.
- `grep -c '^from ..event import VOCAB_VERSION$' src/substrate/runtime/run_manifest.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/run_finalisation.py src/substrate/runtime/run_manifest.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/run_finalisation.py src/substrate/runtime/run_manifest.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/run_finalisation.py src/substrate/runtime/run_manifest.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_run_finalised_is_terminal.py tests/kernel/test_failure_frames.py tests/record/test_topology_manifest.py tests/kernel/test_vocabulary_parity.py -q`

## observation contract

- No record changes by design; the `RunStarted` manifest and the `RunFinalised` payloads are built by the same code. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither file names `_support`, and every command above returns 0.

## notes

- None beyond the scope.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
