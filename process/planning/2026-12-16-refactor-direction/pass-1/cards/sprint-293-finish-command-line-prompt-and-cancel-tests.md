---
id: 293
status: pending
phase: 1
pass_kind: docs
---

# Sprint 293 — finish the command-line prompt and cancel tests

## scope

Finish `tests/agents/models/test_command_line_prompt_on_standard_input.py` and `tests/agents/models/test_command_line_responder_cancel.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/agents/models/test_command_line_prompt_on_standard_input.py`
- `tests/agents/models/test_command_line_responder_cancel.py`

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

- `tests/agents/models/test_command_line_prompt_on_standard_input.py`
- `tests/agents/models/test_command_line_responder_cancel.py`

### Edits

**`tests/agents/models/test_command_line_prompt_on_standard_input.py`**, lines 3–8. Old:

```
"""K348: a CLI driver's prompt goes on standard input.

Before, the prompt was the command's last argument, and macOS refuses an argument list past
ARG_MAX (1,048,576 bytes, shared with the environment; a 1.1 MB argument fails with errno 7,
measured 2026-11-12). A stand-in CLI reports what reached it: its arguments and its stdin.
"""
```

New:

```
"""Tests that a command-line responder sends its prompt on standard input, however long."""
```

**`tests/agents/models/test_command_line_responder_cancel.py`**, lines 3–8. Old:

```
"""UI sprint 102: cancelling a CLI-driven model call stops the CLI and everything it started.

Interrupting a turn cancels the model producer's task. CommandLineResponder.arespond killed its
subprocess only on its own timeout, so an interrupted CLI agent kept running after the turn
had parked.
"""
```

New:

```
"""Tests that cancelling a command-line model call stops the command and its children."""
```

### Content assertions

- `grep -qxF '"""Tests that a command-line responder sends its prompt on standard input, however long."""' tests/agents/models/test_command_line_prompt_on_standard_input.py`
- `grep -qxF '"""Tests that cancelling a command-line model call stops the command and its children."""' tests/agents/models/test_command_line_responder_cancel.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/models/test_command_line_prompt_on_standard_input.py tests/agents/models/test_command_line_responder_cancel.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_command_line_prompt_on_standard_input.py tests/agents/models/test_command_line_responder_cancel.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_command_line_prompt_on_standard_input.py tests/agents/models/test_command_line_responder_cancel.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/models/test_command_line_prompt_on_standard_input.py tests/agents/models/test_command_line_responder_cancel.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_command_line_prompt_on_standard_input.py tests/agents/models/test_command_line_responder_cancel.py` returns 0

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
