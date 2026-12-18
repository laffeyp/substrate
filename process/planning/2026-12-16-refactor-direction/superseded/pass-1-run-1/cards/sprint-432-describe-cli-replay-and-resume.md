# Sprint 432 — `cli/replay.py` and `cli/resume.py` open with one plain sentence

```yaml
---
id: 432
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (docstring). Written against substrate `fbddbee4` as card 348 leaves it. Card 348 changes line 13 of `src/substrate/cli/resume.py` (the exceptions import, to `substrate.record.exceptions`) and no other line; line 3 and the line count are the same before and after 348.

## scope

Replace the module docstring of `src/substrate/cli/replay.py` (which cites the spec requirement `F-CLI-2`) and of `src/substrate/cli/resume.py` (a bare command name, not a sentence) with one plain sentence each saying what the file does. The property to check: line 3 of each file equals the sentence below, and the command-line tests pass.

## prerequisites

- 348 (changes line 13 of `src/substrate/cli/resume.py`)
- Deck order: after 431.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/cli/replay.py` (54 lines)
- `src/substrate/cli/resume.py` (106 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only line 3 of each file changes; the license header and all code stay as they are.
- The function docstrings (`replay` lines 26–27, `resume` lines 59–67) are not changed: click prints them as `--help` text (deck Settled S3).
- No other file changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/cli/replay.py`
- `src/substrate/cli/resume.py`

### Steps

1. In `src/substrate/cli/replay.py`, replace line 3.

   Old:

```python
"""`substrate replay` (F-CLI-2)."""
```

   New:

```python
"""Defines `substrate replay`, which replays a run record at a chosen level and checks it."""
```

2. In `src/substrate/cli/resume.py`, replace line 3.

   Old:

```python
"""`substrate resume`."""
```

   New:

```python
"""Defines `substrate resume`, which continues a paused run on its existing record."""
```

   Both files keep their line counts (54 and 106).

### Content assertions

- `sed -n 3p src/substrate/cli/replay.py` prints ``"""Defines `substrate replay`, which replays a run record at a chosen level and checks it."""``.
- `sed -n 3p src/substrate/cli/resume.py` prints ``"""Defines `substrate resume`, which continues a paused run on its existing record."""``.
- `test "$(wc -l < src/substrate/cli/replay.py | tr -d ' ')" = 54` returns 0.
- `test "$(wc -l < src/substrate/cli/resume.py | tr -d ' ')" = 106` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/replay.py src/substrate/cli/resume.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/replay.py src/substrate/cli/resume.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/cli/replay.py src/substrate/cli/resume.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/command_line -q`

## observation contract

- `tests/command_line/test_command_line.py` drives both commands; the pytest command passes with no failure.
- No record changes by design. The full suite and project-wide gates run at chunk close (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they do, and every command above returns 0.

## notes

- Deck Settled S2 gives the sentence form. The new lines are 93 and 86 columns (W505 limit 100).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
