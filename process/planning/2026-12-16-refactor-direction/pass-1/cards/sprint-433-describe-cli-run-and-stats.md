# Sprint 433 — `cli/run.py` and `cli/stats.py` open with one plain sentence

```yaml
---
id: 433
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (docstring). Written against substrate `fbddbee4` as card 348 leaves it. Card 348 changes line 14 of `src/substrate/cli/run.py` (the exceptions import, to `substrate.record.exceptions`) and no other line; line 3 and the line count are the same before and after 348.

## scope

Replace the module docstring of `src/substrate/cli/run.py` (which cites the spec requirement `F-CLI-1`) and of `src/substrate/cli/stats.py` (a bare command name, not a sentence) with one plain sentence each saying what the file does. The property to check: line 3 of each file equals the sentence below, and the command-line tests pass.

## prerequisites

- 348 (changes line 14 of `src/substrate/cli/run.py`)
- Deck order: after 432.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/cli/run.py` (108 lines)
- `src/substrate/cli/stats.py` (33 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only line 3 of each file changes; the license header and all code stay as they are.
- The function docstrings (`run` lines 63–69, `stats` line 25, which cites `§6.4 / §3.8`) are not changed: click prints them as `--help` text (deck Settled S3).
- No other file changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/cli/run.py`
- `src/substrate/cli/stats.py`

### Steps

1. In `src/substrate/cli/run.py`, replace line 3.

   Old:

```python
"""`substrate run` (F-CLI-1)."""
```

   New:

```python
"""Defines `substrate run`, which runs a topology from a module and writes its run record."""
```

2. In `src/substrate/cli/stats.py`, replace line 3.

   Old:

```python
"""`substrate stats`."""
```

   New:

```python
"""Defines `substrate stats`, which prints the last records of a run's sidecar file."""
```

   Both files keep their line counts (108 and 33).

### Content assertions

- `sed -n 3p src/substrate/cli/run.py` prints ``"""Defines `substrate run`, which runs a topology from a module and writes its run record."""``.
- `sed -n 3p src/substrate/cli/stats.py` prints ``"""Defines `substrate stats`, which prints the last records of a run's sidecar file."""``.
- `test "$(wc -l < src/substrate/cli/run.py | tr -d ' ')" = 108` returns 0.
- `test "$(wc -l < src/substrate/cli/stats.py | tr -d ' ')" = 33` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/run.py src/substrate/cli/stats.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/run.py src/substrate/cli/stats.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/cli/run.py src/substrate/cli/stats.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/command_line -q`

## observation contract

- `tests/command_line/test_command_line.py` and `tests/command_line/test_failure_surfacing.py` drive `run`, and `test_command_line.py` drives `stats`; the pytest command passes with no failure.
- No record changes by design. The full suite and project-wide gates run at chunk close (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they do, and every command above returns 0.

## notes

- Deck Settled S2 gives the sentence form. The new lines are 93 and 87 columns (W505 limit 100).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
