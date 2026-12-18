# Sprint 462 — `tools/suite.py` and `tools/background_tasks.py` open with one sentence

```yaml
---
id: 462
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold (docstring). Written against substrate `fbddbee4`.

## scope

Give `src/substrate/tools/suite.py`, which has no module docstring, a one-sentence docstring on line 3, and replace the 14-line docstring of `src/substrate/tools/background_tasks.py` (lines 3–16), which carries an empty `()` left by a removed sprint reference and names `RESEARCH-2026-10-02-background-commands.md`, a file the repository does not track, with one sentence. The property to check: `ast.get_docstring` of each file is the sentence below, and the tool tests pass.

## prerequisites

- 461 (deck order only; no shared file)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/tools/suite.py` (162 lines)
- `src/substrate/tools/background_tasks.py` (265 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- `suite.py` gains one line (163 after); `background_tasks.py` loses 13 (252 after). No line outside the docstrings changes.
- No test is removed, skipped or renamed.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/tools/suite.py`
- `src/substrate/tools/background_tasks.py`

### Steps

1. In `src/substrate/tools/suite.py`, insert one new line between line 2, `# Copyright (C) 2026 Peter Laffey`, and line 3, which is blank. Line 3 stays blank and becomes line 4; `from __future__ import annotations` becomes line 5.

   New line 3:

```python
"""The file and shell suite: every file, image, web and shell tool bound to one root and owner."""
```

2. In `src/substrate/tools/background_tasks.py`, replace lines 3–16. Line 2, `# Copyright (C) 2026 Peter Laffey`, line 17 (blank) and line 18, `from __future__ import annotations`, stay.

   Old (lines 3–16):

```python
"""Supervised background commands for the bash tool ().

The reference is Claude Code's Bash tool (code.claude.com/docs/en/tools-reference, "Background
commands"): `run_in_background` returns a task id at once; output streams to a file; a task is read
and stopped by id; a foreground command that reaches its timeout moves to the background instead of
dying, unless it starts with `sleep`; a subagent's tasks end with the subagent; everything is
cleaned up at exit, including processes that left the task's process group. Research and decisions:
RESEARCH-2026-10-02-background-commands.md.

A task belongs to an *owner*, a string its caller chooses. Only the owner's tools see it, and
`stop_owner` ends all of them. A task's status is read from the process when asked,
never stored at start: Claude Code's own reports #12302, #13091 and #14049 are tasks that kept
saying "running" after they had ended.
"""
```

   New (line 3):

```python
"""The bash tool's background tasks, each started, read and stopped by the owner that started it."""
```

### Content assertions

- `grep -c 'every file, image, web and shell tool bound to one root and owner\."""$' src/substrate/tools/suite.py` prints `1`.
- `grep -c 'each started, read and stopped by the owner that started it\."""$' src/substrate/tools/background_tasks.py` prints `1`.
- `sh -c "! grep -qE 'RESEARCH-|#12302|bash tool \(\)' src/substrate/tools/background_tasks.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import ast; [ast.get_docstring(ast.parse(open(f).read())).count(chr(10)) == 0 or exit(1) for f in ('src/substrate/tools/suite.py', 'src/substrate/tools/background_tasks.py')]"` returns 0.
- `test "$(wc -l < src/substrate/tools/suite.py | tr -d ' ')" = 163` returns 0; `test "$(wc -l < src/substrate/tools/background_tasks.py | tr -d ' ')" = 252` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/tools/suite.py src/substrate/tools/background_tasks.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/tools/suite.py src/substrate/tools/background_tasks.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/tools/suite.py src/substrate/tools/background_tasks.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tools tests/agents/tool_loop -q`

## observation contract

- No record changes by design: a module docstring is not read by any code path. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not here (direction 25).

## done criteria

Both modules open with the one sentence above, `background_tasks.py` names no missing file, and every command returns 0.

## notes

- `git ls-files | grep -i RESEARCH-2026-10-02` prints nothing at `fbddbee4`. The old paragraphs describe how the module came to be; the reasons for a design belong in commit messages (working agreement, "Comments"; deck Settled 9 of chunk 1).
- The sentences are 98 and 100 characters, within ruff's W505 limit of 100.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
