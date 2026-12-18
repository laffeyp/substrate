# Sprint 665 — `test_coding_gate_kills_its_group.py` and `test_read_last_envelope.py` open with one plain sentence

```yaml
---
id: 665
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. Card 100, built at `fbddbee4`, changed import lines of `tests/record/test_read_last_envelope.py`; no card after `fbddbee4` changes either file.

## scope

Replace the module docstrings of `tests/agents/patterns/test_coding_gate_kills_its_group.py` (lines 3–8, which cite "lens audit F176") and `tests/record/test_read_last_envelope.py` (line 3, which cites "lens audit F310") with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is the one line below, cites no audit finding, and both test files pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/patterns/test_coding_gate_kills_its_group.py` (48 lines)
- `tests/record/test_read_last_envelope.py` (80 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change; no code changes, and no test is removed or skipped.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/patterns/test_coding_gate_kills_its_group.py`
- `tests/record/test_read_last_envelope.py`

### Steps

1. In `tests/agents/patterns/test_coding_gate_kills_its_group.py`, replace lines 3–8.

   Old:

```python
"""A coding gate that times out leaves no process behind.

`subprocess.run(shell=True, timeout=…)` killed only the shell; the candidate's grandchildren kept
running in a deleted sandbox (lens audit F176: measured with `sleep 8; echo done` and
`sleep 8 & wait` under a 1 s timeout, both `sleep` processes survived).
"""
```

   New:

```python
"""Tests that a coding gate that times out kills its whole process group."""
```

   Line 4 is then blank and line 5 `from __future__ import annotations`. The file is then 43 lines.

2. In `tests/record/test_read_last_envelope.py`, replace line 3.

   Old:

```python
"""`read_last_envelope`: the record's tail from its last frame (lens audit F310)."""
```

   New:

```python
"""Tests reading a record's last envelope, skipping a cut final frame."""
```

   The file stays 80 lines.

### Content assertions

- `sed -n 3p tests/agents/patterns/test_coding_gate_kills_its_group.py` prints `"""Tests that a coding gate that times out kills its whole process group."""`.
- `sed -n 3p tests/record/test_read_last_envelope.py` prints `"""Tests reading a record's last envelope, skipping a cut final frame."""`.
- `test -z "$(sed -n 4p tests/agents/patterns/test_coding_gate_kills_its_group.py)" && test -z "$(sed -n 4p tests/record/test_read_last_envelope.py)"` returns 0.
- `test "$(wc -l < tests/agents/patterns/test_coding_gate_kills_its_group.py | tr -d ' ')" = 43 && test "$(wc -l < tests/record/test_read_last_envelope.py | tr -d ' ')" = 80` returns 0.
- `sh -c "! grep -nE 'audit|F176|F310' tests/agents/patterns/test_coding_gate_kills_its_group.py tests/record/test_read_last_envelope.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/patterns/test_coding_gate_kills_its_group.py tests/record/test_read_last_envelope.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/patterns/test_coding_gate_kills_its_group.py tests/record/test_read_last_envelope.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_coding_gate_kills_its_group.py tests/record/test_read_last_envelope.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as at `fbddbee4` (three and four tests). The gate test starts `sleep` processes and takes a few seconds.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, rows B-7 and B-8 (docstrings that cite an audit finding by number, as "review #N" does under deck Settled G3). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
