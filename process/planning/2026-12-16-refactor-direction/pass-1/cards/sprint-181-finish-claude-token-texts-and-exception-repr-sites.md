---
id: 181
status: pending
phase: 1
pass_kind: docs
---

# Sprint 181 — finish claude_token_texts and exception_repr_sites

## scope

Finish `src/substrate/testing_support/claude_token_texts.py` and `src/substrate/testing_support/exception_repr_sites.py`: each opens with one plain sentence that says what the module holds. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/testing_support/claude_token_texts.py`
- `src/substrate/testing_support/exception_repr_sites.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No code line changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/testing_support/claude_token_texts.py`
- `src/substrate/testing_support/exception_repr_sites.py`

### Edits

**`src/substrate/testing_support/claude_token_texts.py`**, lines 2–4. Old:

```
# Copyright (C) 2026 Peter Laffey

CODE = "def f(x):\n    return x + 1\n" * 40
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Fixed code, prose and seed texts that the token-count tests measure."""

CODE = "def f(x):\n    return x + 1\n" * 40
```

**`src/substrate/testing_support/exception_repr_sites.py`**, lines 2–3. Old:

```
# Copyright (C) 2026 Peter Laffey
from collections.abc import Iterable
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Lists the source lines that write an exception's repr, for tests that forbid it."""

from collections.abc import Iterable
```

### Content assertions

- `grep -qxF '"""Fixed code, prose and seed texts that the token-count tests measure."""' src/substrate/testing_support/claude_token_texts.py`
- `grep -qxF "\"\"\"Lists the source lines that write an exception's repr, for tests that forbid it.\"\"\"" src/substrate/testing_support/exception_repr_sites.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/testing_support/claude_token_texts.py src/substrate/testing_support/exception_repr_sites.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/testing_support/claude_token_texts.py src/substrate/testing_support/exception_repr_sites.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/testing_support/claude_token_texts.py src/substrate/testing_support/exception_repr_sites.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/testing_support/claude_token_texts.py src/substrate/testing_support/exception_repr_sites.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "testing_support/claude_token_texts.py or testing_support/exception_repr_sites.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/test_token_count.py tests/agents/patterns/test_coding_flow.py -m "not realmodel"` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
