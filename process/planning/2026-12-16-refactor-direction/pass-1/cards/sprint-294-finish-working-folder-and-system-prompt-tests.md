---
id: 294
status: pending
phase: 1
pass_kind: docs
---

# Sprint 294 — finish the working-folder and system-prompt tests

## scope

Finish `tests/agents/models/test_command_line_responder_working_folder.py` and `tests/agents/models/test_system_channel_requests.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/agents/models/test_command_line_responder_working_folder.py`
- `tests/agents/models/test_system_channel_requests.py`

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

- `tests/agents/models/test_command_line_responder_working_folder.py`
- `tests/agents/models/test_system_channel_requests.py`

### Edits

**`tests/agents/models/test_command_line_responder_working_folder.py`**, lines 3–8. Old:

```
"""UI sprint 114: a CLI driver runs in the directory it is given, the session's workspace.

The command prints its working directory; the prompt rides as one more argv entry, which the
printing script ignores. Before the sprint, `CommandLineResponder` set no `cwd`, so the CLI ran in
the server's directory (the app bundle or the kernel repo) whatever the session's workspace.
"""
```

New:

```
"""Tests that a command-line responder runs in the folder it is given."""
```

**`tests/agents/models/test_system_channel_requests.py`**, lines 3–8. Old:

```
"""K272: the system channel (session vocabulary § P.3).

A bundle's style goes on the driver's system channel. A driver with one (`system_channel = True`)
receives it as `system=`; any other receives it ahead of the prompt with a blank line between.
Either way `PromptComposed.system` and `.text` are what the driver read.
"""
```

New:

```
"""Tests how the command-line and Ollama responders pass the system prompt of a call."""
```

### Content assertions

- `grep -qxF '"""Tests that a command-line responder runs in the folder it is given."""' tests/agents/models/test_command_line_responder_working_folder.py`
- `grep -qxF '"""Tests how the command-line and Ollama responders pass the system prompt of a call."""' tests/agents/models/test_system_channel_requests.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/models/test_command_line_responder_working_folder.py tests/agents/models/test_system_channel_requests.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_command_line_responder_working_folder.py tests/agents/models/test_system_channel_requests.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_command_line_responder_working_folder.py tests/agents/models/test_system_channel_requests.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/models/test_command_line_responder_working_folder.py tests/agents/models/test_system_channel_requests.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_command_line_responder_working_folder.py tests/agents/models/test_system_channel_requests.py` returns 0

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
