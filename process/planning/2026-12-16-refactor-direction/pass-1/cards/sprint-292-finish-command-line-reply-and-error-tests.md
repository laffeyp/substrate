---
id: 292
status: pending
phase: 1
pass_kind: docs
---

# Sprint 292 — finish the command-line reply and error tests

## scope

Finish `tests/agents/models/test_command_line_and_ollama_responders.py` and `tests/agents/models/test_command_line_responder_errors.py`: each gains a one-sentence docstring, and the second imports `describe_error` from `substrate.utils`, its home in the form. No other line changes.

## prerequisites

- the `core` card (block 001–060) that creates `src/substrate/utils.py` with `describe_error`

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/utils.py`
- `tests/agents/models/test_command_line_and_ollama_responders.py`
- `tests/agents/models/test_command_line_responder_errors.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test or assertion changes.
- Both files stay in their folder.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/models/test_command_line_and_ollama_responders.py`
- `tests/agents/models/test_command_line_responder_errors.py`

### Edits

**`tests/agents/models/test_command_line_and_ollama_responders.py`**, lines 2–4. Old:

```
# Copyright (C) 2026 Peter Laffey

import pytest
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Tests the reply and failures of a command-line responder, and the Ollama endpoint address."""

import pytest
```

**`tests/agents/models/test_command_line_responder_errors.py`**, lines 2–3. Old:

```
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Tests that a command-line responder error names the missing working folder or program."""

from __future__ import annotations
```

**`tests/agents/models/test_command_line_responder_errors.py`**, line 12. Old:

```
from substrate._support.errors import describe_error
```

New:

```
from substrate.utils import describe_error
```

### Content assertions

- `grep -qxF '"""Tests the reply and failures of a command-line responder, and the Ollama endpoint address."""' tests/agents/models/test_command_line_and_ollama_responders.py`
- `grep -qxF '"""Tests that a command-line responder error names the missing working folder or program."""' tests/agents/models/test_command_line_responder_errors.py`
- `grep -qxF 'from substrate.utils import describe_error' tests/agents/models/test_command_line_responder_errors.py`
- `sh -c '! grep -q "substrate._support" tests/agents/models/test_command_line_responder_errors.py'`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/models/test_command_line_and_ollama_responders.py tests/agents/models/test_command_line_responder_errors.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_command_line_and_ollama_responders.py tests/agents/models/test_command_line_responder_errors.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_command_line_and_ollama_responders.py tests/agents/models/test_command_line_responder_errors.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/models/test_command_line_and_ollama_responders.py tests/agents/models/test_command_line_responder_errors.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_command_line_and_ollama_responders.py tests/agents/models/test_command_line_responder_errors.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, neither imports `substrate._support`, and the checks above exit 0.

## notes

`mypy` covers only `src/substrate`, so it does not run here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
