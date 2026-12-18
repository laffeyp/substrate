# Sprint 638 — `test_input_isolation.py` and `test_read_range.py` open with one plain sentence

```yaml
---
id: 638
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4` as card 354 leaves `tests/record/test_read_range.py` (it changes line 13, an import, and keeps the file's length). No card before this one changes `tests/kernel/test_input_isolation.py`.

## scope

Replace the module docstrings of `tests/kernel/test_input_isolation.py` (lines 3–9, which open with the card id "K267") and `tests/record/test_read_range.py` (line 3, which opens with "K268") with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is the one line below, and both pass.

## prerequisites

- 354

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_input_isolation.py` (151 lines)
- `tests/record/test_read_range.py` (106 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change; no test is removed or skipped.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_input_isolation.py`
- `tests/record/test_read_range.py`

### Steps

1. In `tests/kernel/test_input_isolation.py`, replace lines 3–9.

   Old:

```python
"""K267: a Producer's input is its own copy of the recorded input.

Before: the kernel recorded and hashed the input's canonical form but handed the Producer
`seal(input)` (read-only MappingProxyType, tuples), a second form. Now the Producer gets a fresh
decode of the same canonical bytes the record holds: equal to the record by construction, and
private, so a Producer that changes it touches nothing else.
"""
```

   New:

```python
"""Tests that each Producer gets a private copy of its recorded input, and bad input starts none."""
```

   Line 4 stays blank and line 5 is then `from __future__ import annotations`. The file is then 145 lines.

2. In `tests/record/test_read_range.py`, replace line 3.

   Old:

```python
"""K268: read a seq range of a record without reading the whole record."""
```

   New:

```python
"""Tests reading a seq range of a record without reading the whole record."""
```

   The file stays 106 lines.

### Content assertions

- `sed -n 3p tests/kernel/test_input_isolation.py` prints `"""Tests that each Producer gets a private copy of its recorded input, and bad input starts none."""`.
- `sed -n 3p tests/record/test_read_range.py` prints `"""Tests reading a seq range of a record without reading the whole record."""`.
- `test "$(wc -l < tests/kernel/test_input_isolation.py | tr -d ' ')" = 145 && test "$(wc -l < tests/record/test_read_range.py | tr -d ' ')" = 106` returns 0.
- `sh -c "! grep -qE 'K267|K268' tests/kernel/test_input_isolation.py tests/record/test_read_range.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_input_isolation.py tests/record/test_read_range.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_input_isolation.py tests/record/test_read_range.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_input_isolation.py tests/record/test_read_range.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as at `fbddbee4` (four tests in each file).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file's docstring is the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-19 and G4-20. "K267" and "K268" are kernel sprint card ids (Settled G2).
- Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
