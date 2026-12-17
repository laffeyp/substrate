# Sprint 105 — `tests/record/test_topology_manifest.py` and `tests/record/test_unsupported_frame_version.py` import from the new places

```yaml
---
id: 105
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `bac064fc`, whose source is that of `2f3fb7fc`. No card before this one changes either file.

## scope

Change the three imports in `tests/record/test_topology_manifest.py` that name `substrate._support.limits`, `substrate._support.kinds` or `substrate._support.errors`, and the three in `tests/record/test_unsupported_frame_version.py` that name `substrate._support.errors` (two lines) or `substrate._support.kinds`, so each names the module that holds the thing when pass 1 ends: `substrate.limits`, `substrate.event`, `substrate.exceptions`. The property to check: neither file contains `substrate._support`, and both still collect and pass the same 24 tests.

## prerequisites

- 001 (`RecordIncompleteError`, `UnsupportedFrameVersion`, `SubstrateError` in `substrate.exceptions`), 002 (`RUN_STARTED`, `TRIGGER_FIRED`, `VOCAB_VERSION`, `LIFECYCLE_SCHEMA_VERSION` in `substrate.event`), 003 (`INITIAL_TRIGGER_ID` in `substrate.limits`)
- 075 (`tests/record/support.py`, which `test_topology_manifest.py` imports, is already retargeted; this card needs nothing from it)
- Deck order: this card runs after 053.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/test_topology_manifest.py` (138 lines)
- `tests/record/test_unsupported_frame_version.py` (97 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified; `test_vocabulary_is_v08_with_its_ratified_proposals_and_the_stamp_is_08` reads it and `process/signals/proposals.json`, and both are unchanged.
- Only the import lines below change; each file keeps its line count (138 and 97).
- No test is removed, skipped or renamed: `test_topology_manifest.py` keeps its eight test functions (four parametrized), `test_unsupported_frame_version.py` its six.
- `substrate.runtime.lifecycle_events` (`TopologyManifest`, `RunStarted`) does not move; those import lines stay. In `test_unsupported_frame_version.py`, line 15 (`import substrate`) stays.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_topology_manifest.py`
- `tests/record/test_unsupported_frame_version.py`

### Steps

1. In `tests/record/test_topology_manifest.py`, change lines 22–24.

   Old:

```python
from substrate._support.limits import INITIAL_TRIGGER_ID
from substrate._support.kinds import RUN_STARTED, TRIGGER_FIRED, VOCAB_VERSION
from substrate._support.errors import RecordIncompleteError
```

   New:

```python
from substrate.limits import INITIAL_TRIGGER_ID
from substrate.event import RUN_STARTED, TRIGGER_FIRED, VOCAB_VERSION
from substrate.exceptions import RecordIncompleteError
```

2. In `tests/record/test_unsupported_frame_version.py`, change lines 16–18.

   Old:

```python
from substrate._support.errors import UnsupportedFrameVersion
from substrate._support.kinds import LIFECYCLE_SCHEMA_VERSION, RUN_STARTED
from substrate._support.errors import SubstrateError
```

   New:

```python
from substrate.exceptions import UnsupportedFrameVersion
from substrate.event import LIFECYCLE_SCHEMA_VERSION, RUN_STARTED
from substrate.exceptions import SubstrateError
```

### Content assertions

- `sh -c "! grep -q 'substrate\._support' tests/record/test_topology_manifest.py tests/record/test_unsupported_frame_version.py"` returns 0.
- `grep -c '^from substrate.limits import INITIAL_TRIGGER_ID$' tests/record/test_topology_manifest.py` prints `1`.
- `grep -c '^from substrate.event import RUN_STARTED, TRIGGER_FIRED, VOCAB_VERSION$' tests/record/test_topology_manifest.py` prints `1`.
- `grep -c '^from substrate.exceptions import RecordIncompleteError$' tests/record/test_topology_manifest.py` prints `1`.
- `grep -c '^from substrate.exceptions import UnsupportedFrameVersion$' tests/record/test_unsupported_frame_version.py` prints `1`.
- `grep -c '^from substrate.event import LIFECYCLE_SCHEMA_VERSION, RUN_STARTED$' tests/record/test_unsupported_frame_version.py` prints `1`.
- `grep -c '^from substrate.exceptions import SubstrateError$' tests/record/test_unsupported_frame_version.py` prints `1`.
- `test "$(wc -l < tests/record/test_topology_manifest.py)" -eq 138 && test "$(wc -l < tests/record/test_unsupported_frame_version.py)" -eq 97` returns 0.
- `grep -cE '^(async )?def test_' tests/record/test_topology_manifest.py` prints `8`; the same for `tests/record/test_unsupported_frame_version.py` prints `6`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_topology_manifest.py tests/record/test_unsupported_frame_version.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_topology_manifest.py tests/record/test_unsupported_frame_version.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_topology_manifest.py tests/record/test_unsupported_frame_version.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_topology_manifest.py tests/record/test_unsupported_frame_version.py -q` reports `24 passed`: eighteen cases from eight functions, and six.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Neither test file names `substrate._support`, both pass their 24 tests, and every command above returns 0.

## notes

- Two of the 109 importers outside the chunk.
- `test_unsupported_frame_version.py` keeps its two separate `from substrate.exceptions import ...` lines, one statement per changed line ("Chunk 1c corrections", 6). `test_the_error_is_public_on_the_api` checks `substrate.UnsupportedFrameVersion is UnsupportedFrameVersion`, which holds because card 029 has the package root take the class from `substrate.exceptions`.
- `mypy` checks `src/substrate` only, so these two files are covered by `ruff` and by their own tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
