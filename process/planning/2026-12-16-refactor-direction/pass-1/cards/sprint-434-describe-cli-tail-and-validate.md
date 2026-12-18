# Sprint 434 — `cli/tail.py` and `cli/validate.py` open with one plain sentence

```yaml
---
id: 434
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (docstring). Written against substrate `fbddbee4`. No earlier card changes either file after `fbddbee4`.

## scope

Replace the module docstring of `src/substrate/cli/tail.py` (which cites the spec requirement `F-CLI-5`) and of `src/substrate/cli/validate.py` (which cites `F-CLI-3`) with one plain sentence each saying what the file does. The property to check: line 3 of each file equals the sentence below, and the command-line tests pass.

## prerequisites

- none
- Deck order: after 433.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/cli/tail.py` (88 lines)
- `src/substrate/cli/validate.py` (68 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only line 3 of each file changes; the license header and all code stay as they are.
- The function docstrings (`tail` line 47, `validate` lines 24–26) are not changed: click prints them as `--help` text (deck Settled S3).
- No other file changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/cli/tail.py`
- `src/substrate/cli/validate.py`

### Steps

1. In `src/substrate/cli/tail.py`, replace line 3.

   Old:

```python
"""`substrate tail` (F-CLI-5)."""
```

   New:

```python
"""Defines `substrate tail`, which prints a record's events, filtered, and can follow it live."""
```

2. In `src/substrate/cli/validate.py`, replace line 3.

   Old:

```python
"""`substrate validate` (F-CLI-3)."""
```

   New:

```python
"""Defines `substrate validate`, which checks a topology's declarations without running it."""
```

   Both files keep their line counts (88 and 68).

### Content assertions

- `sed -n 3p src/substrate/cli/tail.py` prints `"""Defines `substrate tail`, which prints a record's events, filtered, and can follow it live."""`.
- `sed -n 3p src/substrate/cli/validate.py` prints `"""Defines `substrate validate`, which checks a topology's declarations without running it."""`.
- `test "$(wc -l < src/substrate/cli/tail.py | tr -d ' ')" = 88` returns 0.
- `test "$(wc -l < src/substrate/cli/validate.py | tr -d ' ')" = 68` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/tail.py src/substrate/cli/validate.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/tail.py src/substrate/cli/validate.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/cli/tail.py src/substrate/cli/validate.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/command_line -q`

## observation contract

- `tests/command_line/test_command_line.py` drives both commands and `test_damaged_record.py` drives `tail`; the pytest command passes with no failure.
- No record changes by design. The full suite and project-wide gates run at chunk close (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they do, and every command above returns 0.

## notes

- Deck Settled S2 gives the sentence form. The new lines are 97 and 94 columns (W505 limit 100).
- `validate.py` reads `Registration` (`to_registration`, line 29); pass 3 removes it. The description names what the file does, not how.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
