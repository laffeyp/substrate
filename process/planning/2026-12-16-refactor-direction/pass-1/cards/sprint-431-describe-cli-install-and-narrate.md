# Sprint 431 — `cli/install.py` and `cli/narrate.py` open with one plain sentence

```yaml
---
id: 431
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (docstring). Written against substrate `fbddbee4`. No earlier card changes either file after `fbddbee4`.

## scope

Replace the module docstring of `src/substrate/cli/install.py` (which cites the process id `K343`) and of `src/substrate/cli/narrate.py` (a bare command name, not a sentence) with one plain sentence each saying what the file does. The property to check: line 3 of each file equals the sentence below, and the command-line tests pass.

## prerequisites

- none
- Deck order: after 430.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/cli/install.py` (91 lines)
- `src/substrate/cli/narrate.py` (80 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only line 3 of each file changes; the license header and all code stay as they are.
- The function docstrings (`install_command` lines 47–48, `narrate` lines 32–38, which cites "Wave 14") are not changed: click prints them as `--help` text (deck Settled S3).
- No other file changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/cli/install.py`
- `src/substrate/cli/narrate.py`

### Steps

1. In `src/substrate/cli/install.py`, replace line 3.

   Old:

```python
"""`substrate install` (K343)."""
```

   New:

```python
"""Defines `substrate install`, which links the `substrate` script into ~/.local/bin and PATH."""
```

2. In `src/substrate/cli/narrate.py`, replace line 3.

   Old:

```python
"""`substrate narrate`."""
```

   New:

```python
"""Defines `substrate narrate`, which tells a run record as prose or prints its summary."""
```

   Both files keep their line counts (91 and 80).

### Content assertions

- `sed -n 3p src/substrate/cli/install.py` prints `"""Defines `substrate install`, which links the `substrate` script into ~/.local/bin and PATH."""`.
- `sed -n 3p src/substrate/cli/narrate.py` prints `"""Defines `substrate narrate`, which tells a run record as prose or prints its summary."""`.
- `test "$(wc -l < src/substrate/cli/install.py | tr -d ' ')" = 91` returns 0.
- `test "$(wc -l < src/substrate/cli/narrate.py | tr -d ' ')" = 80` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/install.py src/substrate/cli/narrate.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/install.py src/substrate/cli/narrate.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/cli/install.py src/substrate/cli/narrate.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/command_line -q`

## observation contract

- `tests/command_line/test_main_module.py` drives `install` and `tests/command_line/test_command_line.py` drives `narrate`; the pytest command passes with no failure.
- No record changes by design. The full suite and project-wide gates run at chunk close (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they do, and every command above returns 0.

## notes

- Deck Settled S2 gives the sentence form. The new lines are 97 and 91 columns (W505 limit 100).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
