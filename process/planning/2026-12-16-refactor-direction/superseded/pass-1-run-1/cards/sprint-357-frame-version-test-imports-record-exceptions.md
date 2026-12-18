# Sprint 357 — the frame-version test imports the record's exceptions

```yaml
---
id: 357
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4` as cards 339–356 leave it.

## scope

In `tests/record/test_unsupported_frame_version.py`, import `UnsupportedFrameVersion` from `substrate.record.exceptions`; `SubstrateError` stays imported from `substrate.exceptions`. The property to check: the file imports no record exception from `substrate.exceptions`, and it passes.

## prerequisites

- 339, 346

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/test_unsupported_frame_version.py` (92 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file below

### Invariants

- `process/signals/current.json` is not modified.
- No test is removed or skipped. Line 13, `from substrate.exceptions import SubstrateError`, stays.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_unsupported_frame_version.py`

### Steps

1. Change line 11.

   Old:

```python
from substrate.exceptions import UnsupportedFrameVersion
```

   New:

```python
from substrate.record.exceptions import UnsupportedFrameVersion
```

### Content assertions

- `grep -qxF 'from substrate.record.exceptions import UnsupportedFrameVersion' tests/record/test_unsupported_frame_version.py` returns 0.
- `grep -qxF 'from substrate.exceptions import SubstrateError' tests/record/test_unsupported_frame_version.py` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_unsupported_frame_version.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_unsupported_frame_version.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_unsupported_frame_version.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

The test imports `UnsupportedFrameVersion` from its home and passes.

## notes

- Inventory instance T15. Line 63 asserts `substrate.UnsupportedFrameVersion is UnsupportedFrameVersion`; card 346 makes the root import the class from the same module, so the card lists 346 as a prerequisite.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
