# Sprint 227 — the unsupported-frame-version test and the manifest-field helper open with one plain sentence

```yaml
---
id: 227
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. Card 105 changes lines 16–18 of `tests/record/test_unsupported_frame_version.py` (97 lines kept) and leaves its docstring as quoted below; no card before this one changes `tests/support/manifest_field.py`.

## scope

Replace the module docstrings of `tests/record/test_unsupported_frame_version.py` (which cites sprint 460, stage 10 and F-SCHEMA-3, and names `test_record_read_model_457`, which does not exist) and `tests/support/manifest_field.py` (which cites sprint 461 and the pre-374/377/378 records) with one plain sentence each, saying what the file tests or does. The property to check: each file's module docstring is one line, equal to the sentence below; the test file passes its six tests and the helper imports.

## prerequisites

- 105 (`test_unsupported_frame_version.py` stays 97 lines; lines 3–8 are as quoted in step 1)
- Deck order: after 226.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/test_unsupported_frame_version.py` (97 lines)
- `tests/support/manifest_field.py` (32 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; no import, test, constant or function changes. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_unsupported_frame_version.py`
- `tests/support/manifest_field.py`

### Steps

1. In `tests/record/test_unsupported_frame_version.py`, replace lines 3–8.

   Old:

```python
"""Sprint 460 (stage 10, A4): a frame newer than the reader raises `UnsupportedFrameVersion`.

Product spec F-SCHEMA-3: code reading a record fails with a typed error naming the unsupported
(kind, version). The synthetic frames below are built by hand; no committed record is newer than
the reader (all are `@1`), and `test_record_read_model_457` decodes each of those unchanged.
"""
```

   New:

```python
"""Tests that a lifecycle frame newer than the reader raises `UnsupportedFrameVersion`."""
```

   The file is then 92 lines; the blank line and `from typing import Any` follow unchanged.

2. In `tests/support/manifest_field.py`, replace lines 3–8.

   Old:

```python
"""Comparing a frozen pre-conversion record with a fresh run across vocabulary v0.7.

The pre-374/377/378 records under `tests/support/` are history and stay as written; they predate
the manifest's `initial_producers` field (sprint 461). `all_divergences` names the whole
`topology` descriptor at seq 0 when only that field differs, so a comparison against a frozen
record removes exactly that explained difference and keeps every other one."""
```

   New:

```python
"""Drops the seq-0 topology difference that only the `initial_producers` field explains."""
```

   The file is then 27 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p tests/record/test_unsupported_frame_version.py` prints `"""Tests that a lifecycle frame newer than the reader raises `UnsupportedFrameVersion`."""`.
- `sed -n 3p tests/support/manifest_field.py` prints `"""Drops the seq-0 topology difference that only the `initial_producers` field explains."""`.
- `test "$(wc -l < tests/record/test_unsupported_frame_version.py)" -eq 92 && test "$(wc -l < tests/support/manifest_field.py)" -eq 27` returns 0.
- `sh -c "! grep -qiE 'sprint|stage 10|F-SCHEMA|_457|374' tests/record/test_unsupported_frame_version.py tests/support/manifest_field.py"` returns 0.
- `head -1 tests/record/test_unsupported_frame_version.py tests/support/manifest_field.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_unsupported_frame_version.py tests/support/manifest_field.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_unsupported_frame_version.py tests/support/manifest_field.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_unsupported_frame_version.py -q`
- `uv run --locked --extra dev --python 3.12 python -c "from tests.support.manifest_field import FIELD, without_initial_producers; assert FIELD == 'initial_producers' and without_initial_producers([]) == []"`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `6 passed`, as at `76feb96b`; the `python -c` command prints nothing and exits 0.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test or do, and every command above returns 0.

## notes

- Gap B of the review, entries 147 and 148 of the list in `DECK-chunk-1.md`. The sentence says what the file tests or does when pass 1 ends (deck Settled 9).
- No module imports `tests/support/manifest_field.py` at `76feb96b` (`git grep -n 'manifest_field\|without_initial_producers' -- '*.py'` prints only the file's own definition and two unrelated `_load_manifest_fields` lines in `src/substrate/record/record_writer.py`). There is therefore no test that imports it; the fourth command imports it and calls its function instead. Whether an unused helper stays is outside this card.
- The `python -c` import resolves through the namespace package `tests.support` after card 134 removes `tests/support/__init__.py` (deck Settled 15).
- `W505` holds docstrings to 100 columns; both new lines are within it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
