---
id: 297
status: pending
phase: 1
pass_kind: docs
---

# Sprint 297 — finish the respond and Responder-protocol tests

## scope

Finish `tests/agents/models/test_respond_seam.py` and `tests/agents/models/test_responder_protocol.py`: each opens with one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/agents/models/test_respond_seam.py`
- `tests/agents/models/test_responder_protocol.py`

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

- `tests/agents/models/test_respond_seam.py`
- `tests/agents/models/test_responder_protocol.py`

### Edits

**`tests/agents/models/test_respond_seam.py`**, lines 3–14. Old:

```
"""The one `respond(request)` seam on the wrappers and CommandLineResponder,
each byte-identical to the frozen metered path (stage 6, the fold — formerly the card-396
`respond_to` oracle). The guards:

  - `EnsembleResponder.respond` cycles the backends round-robin — one wrapped call per invocation —
    and forwards the chosen backend's `respond` result unchanged.
  - `RateLimitedResponder.respond` returns the inner responder's `ModelResponse` (the gate caps
    concurrency; it does not transform the answer).
  - `CommandLineResponder.respond`'s `ModelResponse.usage` is byte-identical to the frozen
    `call_responder_metered(cli, prompt, system=system)` reference — the CLI subprocess is a real
    deterministic `python3` echo, so no network or mock machinery is needed to pin the counts.
"""
```

New:

```
"""Tests respond on EnsembleResponder, RateLimitedResponder and CommandLineResponder."""
```

**`tests/agents/models/test_responder_protocol.py`**, lines 2–3. Old:

```
# Copyright (C) 2026 Peter Laffey
from substrate.models.model_call import Responder
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Tests that Responder is a structural protocol any class with respond satisfies."""

from substrate.models.model_call import Responder
```

### Content assertions

- `grep -qxF '"""Tests respond on EnsembleResponder, RateLimitedResponder and CommandLineResponder."""' tests/agents/models/test_respond_seam.py`
- `grep -qxF '"""Tests that Responder is a structural protocol any class with respond satisfies."""' tests/agents/models/test_responder_protocol.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/models/test_respond_seam.py tests/agents/models/test_responder_protocol.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_respond_seam.py tests/agents/models/test_responder_protocol.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_respond_seam.py tests/agents/models/test_responder_protocol.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/models/test_respond_seam.py tests/agents/models/test_responder_protocol.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_respond_seam.py tests/agents/models/test_responder_protocol.py` returns 0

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
