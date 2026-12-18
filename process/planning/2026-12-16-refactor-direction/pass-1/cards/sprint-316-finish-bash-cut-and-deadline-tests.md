---
id: 316
status: pending
phase: 1
pass_kind: docs
---

# Sprint 316 — finish the bash output-cut and deadline tests

## scope

Finish `tests/agents/tools/test_bash_cut_marker.py` and `tests/agents/tools/test_bash_deadline.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/agents/tools/test_bash_cut_marker.py`
- `tests/agents/tools/test_bash_deadline.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test, import or assertion changes.
- Both files stay in their folder.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/tools/test_bash_cut_marker.py`
- `tests/agents/tools/test_bash_deadline.py`

### Edits

**`tests/agents/tools/test_bash_cut_marker.py`**, lines 3–8. Old:

```
"""K295: `bash` says when it cut its output.

Before: stdout came back as its first 8,000 bytes and stderr as its last 2,000 characters, with
nothing to say either was cut. A model read 222 lines of a 4,000-line file and answered 222. The
caps now sit at 48,000 bytes / 48,000 characters (sprint 433).
"""
```

New:

```
"""Tests that bash marks where it cut a long stdout or stderr."""
```

**`tests/agents/tools/test_bash_deadline.py`**, lines 3–10. Old:

```
"""UI sprint 101: the bash tool's deadline covers the whole command.

2026-10-02, session s_74df6e70…, turn 28: the model ran `node server.js & … kill %1`. In a
non-interactive shell `%1` names no job, so the server kept the tool's stdout pipe open; the
tool's read loop had no deadline (its 60 s limit applied only after stdout closed), and the turn
sat for ten minutes until the daemon's turn cap cancelled it. Cancelling did not stop the tool's
thread, so the server was still listening on :3001 after the turn was cancelled.
"""
```

New:

```
"""Tests that the deadline and cancellation of the bash tool end the command and its children."""
```

### Content assertions

- `grep -qxF '"""Tests that bash marks where it cut a long stdout or stderr."""' tests/agents/tools/test_bash_cut_marker.py`
- `grep -qxF '"""Tests that the deadline and cancellation of the bash tool end the command and its children."""' tests/agents/tools/test_bash_deadline.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/tools/test_bash_cut_marker.py tests/agents/tools/test_bash_deadline.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/tools/test_bash_cut_marker.py tests/agents/tools/test_bash_deadline.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/tools/test_bash_cut_marker.py tests/agents/tools/test_bash_deadline.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/tools/test_bash_cut_marker.py tests/agents/tools/test_bash_deadline.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/tools/test_bash_cut_marker.py tests/agents/tools/test_bash_deadline.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

`mypy` covers only `src/substrate`, so it does not run here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
