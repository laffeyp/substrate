# Sprint 430 — `cli/conformance.py` and `cli/inspect.py` open with one plain sentence

```yaml
---
id: 430
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (docstring). Written against substrate `fbddbee4` as card 347 leaves it. Card 347 changes line 11 of `src/substrate/cli/inspect.py` (the exceptions import, to `substrate.record.exceptions`) and no other line; line 3 and the line count are the same before and after 347.

## scope

Replace the module docstring of `src/substrate/cli/conformance.py` (which cites the spec requirement `F-CLI-4`) and of `src/substrate/cli/inspect.py` (which cites `design §5.3`) with one plain sentence each saying what the file does. The property to check: line 3 of each file equals the sentence below, and the command-line tests pass.

## prerequisites

- 347 (changes line 11 of `src/substrate/cli/inspect.py`)
- Deck order: after 429.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/cli/conformance.py` (62 lines)
- `src/substrate/cli/inspect.py` (91 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only line 3 of each file changes; the license header (lines 1–2) and all code stay as they are.
- The function docstrings (`conformance` lines 24–30, `inspect` line 45) are not changed: click prints them as `--help` text (deck Settled S3).
- No other file changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/cli/conformance.py`
- `src/substrate/cli/inspect.py`

### Steps

1. In `src/substrate/cli/conformance.py`, replace line 3.

   Old:

```python
"""`substrate conformance` (F-CLI-4)."""
```

   New:

```python
"""Defines `substrate conformance`, which runs the conformance checks and reports each one."""
```

2. In `src/substrate/cli/inspect.py`, replace line 3.

   Old:

```python
"""`substrate inspect` (design §5.3)."""
```

   New:

```python
"""Defines `substrate inspect`, which answers causal and sequence queries over a run record."""
```

   Both files keep their line counts (62 and 91).

### Content assertions

- `sed -n 3p src/substrate/cli/conformance.py` prints ``"""Defines `substrate conformance`, which runs the conformance checks and reports each one."""``.
- `sed -n 3p src/substrate/cli/inspect.py` prints ``"""Defines `substrate inspect`, which answers causal and sequence queries over a run record."""``.
- `test "$(wc -l < src/substrate/cli/conformance.py | tr -d ' ')" = 62` returns 0.
- `test "$(wc -l < src/substrate/cli/inspect.py | tr -d ' ')" = 91` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/conformance.py src/substrate/cli/inspect.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/conformance.py src/substrate/cli/inspect.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/cli/conformance.py src/substrate/cli/inspect.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/command_line -q`

## observation contract

- `tests/command_line/test_command_line.py` drives both commands; the pytest command passes with no failure.
- No record changes by design. The full suite and project-wide gates run at chunk close (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they do, and every command above returns 0.

## notes

- Deck Settled S2 gives the sentence form. W505 holds docstrings to 100 columns; the new lines are 94 and 95 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
