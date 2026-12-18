# Sprint 659 — `test_failure_surfacing.py` and `test_blob_path_traversal.py` open with one plain sentence

```yaml
---
id: 659
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No written card before this one changes either file (`DECK-chunk-2-remaining.md`, search S4).

## scope

Replace the module docstrings of `tests/command_line/test_failure_surfacing.py` (lines 3–8, which cite "review #19 DX-1, CLI-1") and `tests/record/test_blob_path_traversal.py` (lines 3–8, which cite "review #20") with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is the one line below, and both pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/command_line/test_failure_surfacing.py` (156 lines)
- `tests/record/test_blob_path_traversal.py` (40 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change; no test is removed or skipped. The `_BROKEN` source string (lines 43–67 at `fbddbee4`) and its `pinger.__qualname__` line stay, so the frames pinned in `tests/fixtures/characterization/cli_failure.frames.json` still match.

## artifact contract

### Files created

- none

### Files modified

- `tests/command_line/test_failure_surfacing.py`
- `tests/record/test_blob_path_traversal.py`

### Steps

1. In `tests/command_line/test_failure_surfacing.py`, replace lines 3–8.

   Old:

```python
"""CLI surfaces authoring failures + clean inspect errors (review #19 DX-1, CLI-1).

A run that finalises while Producers/inputs/predicates failed must LOOK broken to the author
(a WARNING line, and a nonzero exit under --strict); a bad inspect ref must be a clean [config]
error, not a raw traceback.
"""
```

   New:

```python
"""Tests that the CLI flags a run with failures and reports a bad inspect reference cleanly."""
```

   Line 4 stays blank and line 5 is then `from pathlib import Path`. The file is then 151 lines.

2. In `tests/record/test_blob_path_traversal.py`, replace lines 3–8.

   Old:

```python
"""Security regression: a crafted record's $blob field must NOT path-traverse (review #20).

The reviewer's PoC: a record carrying `{"input_blob": {"$blob": "sha256:../../<abs path>"}}`
made `replay --level 2` read an arbitrary file (the digest was re-derived into a filesystem path
with no validation). A sha256 is always 64 lowercase hex; anything else must never become a path.
"""
```

   New:

```python
"""Tests that a crafted record's `$blob` digest cannot reach a path outside the blob store."""
```

   Line 4 stays blank and line 5 is then `import pytest`. The file is then 35 lines.

### Content assertions

- `sed -n 3p tests/command_line/test_failure_surfacing.py` prints `"""Tests that the CLI flags a run with failures and reports a bad inspect reference cleanly."""`.
- `sed -n 3p tests/record/test_blob_path_traversal.py` prints `"""Tests that a crafted record's `$blob` digest cannot reach a path outside the blob store."""`.
- `test "$(wc -l < tests/command_line/test_failure_surfacing.py | tr -d ' ')" = 151 && test "$(wc -l < tests/record/test_blob_path_traversal.py | tr -d ' ')" = 35` returns 0.
- `sh -c "! grep -q 'review #' tests/command_line/test_failure_surfacing.py tests/record/test_blob_path_traversal.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/command_line/test_failure_surfacing.py tests/record/test_blob_path_traversal.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/command_line/test_failure_surfacing.py tests/record/test_blob_path_traversal.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/command_line/test_failure_surfacing.py tests/record/test_blob_path_traversal.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as at `fbddbee4` (nine and three tests); `test_cli_failure_frame_stream_is_pinned` still matches its committed fixture.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file's docstring is the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-60 and G4-61; Settled G3. Old paragraphs go (chunk 1 Settled 9). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
