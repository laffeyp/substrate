# Sprint 182 — the command-line responder cancel and working-folder tests open with one plain sentence

```yaml
---
id: 182
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes either file.

## scope

Replace the module docstrings of `tests/agents/models/test_command_line_responder_cancel.py` (which cites UI sprint 102) and `tests/agents/models/test_command_line_responder_working_folder.py` (which cites UI sprint 114) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their three tests.

## prerequisites

- none (deck order: after 181)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/models/test_command_line_responder_cancel.py` (52 lines)
- `tests/agents/models/test_command_line_responder_working_folder.py` (30 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/models/test_command_line_responder_cancel.py`
- `tests/agents/models/test_command_line_responder_working_folder.py`

### Steps

1. In `tests/agents/models/test_command_line_responder_cancel.py`, replace lines 3–8.

   Old:

```python
"""UI sprint 102: cancelling a CLI-driven model call stops the CLI and everything it started.

Interrupting a turn cancels the model producer's task. CommandLineResponder.arespond killed its
subprocess only on its own timeout, so an interrupted CLI agent kept running after the turn
had parked.
"""
```

   New:

```python
"""Tests that cancelling a command-line model call stops the command and its children."""
```

   The file is then 47 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `tests/agents/models/test_command_line_responder_working_folder.py`, replace lines 3–8.

   Old:

```python
"""UI sprint 114: a CLI driver runs in the directory it is given, the session's workspace.

The command prints its working directory; the prompt rides as one more argv entry, which the
printing script ignores. Before the sprint, `CommandLineResponder` set no `cwd`, so the CLI ran in
the server's directory (the app bundle or the kernel repo) whatever the session's workspace.
"""
```

   New:

```python
"""Tests that a command-line model runs in the folder it is given."""
```

   The file is then 25 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p tests/agents/models/test_command_line_responder_cancel.py` prints `"""Tests that cancelling a command-line model call stops the command and its children."""`.
- `sed -n 3p tests/agents/models/test_command_line_responder_working_folder.py` prints `"""Tests that a command-line model runs in the folder it is given."""`.
- `test "$(wc -l < tests/agents/models/test_command_line_responder_cancel.py)" -eq 47 && test "$(wc -l < tests/agents/models/test_command_line_responder_working_folder.py)" -eq 25` returns 0.
- `sh -c "! grep -qiE 'sprint' tests/agents/models/test_command_line_responder_cancel.py tests/agents/models/test_command_line_responder_working_folder.py"` returns 0.
- `head -1 tests/agents/models/test_command_line_responder_cancel.py tests/agents/models/test_command_line_responder_working_folder.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_command_line_responder_cancel.py tests/agents/models/test_command_line_responder_working_folder.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_command_line_responder_cancel.py tests/agents/models/test_command_line_responder_working_folder.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_command_line_responder_cancel.py tests/agents/models/test_command_line_responder_working_folder.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `3 passed` (1 and 2), as at `76feb96b`. The cancel test starts `sh` and `sleep`; no model is used.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 57 and 58 of the list in `DECK-chunk-1.md` (deck Settled 9). The old text named `CommandLineResponder.arespond`, a method the responder no longer has; the tests call `respond`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
