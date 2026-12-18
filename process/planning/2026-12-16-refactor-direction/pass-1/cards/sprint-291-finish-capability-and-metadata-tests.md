---
id: 291
status: pending
phase: 1
pass_kind: docs
---

# Sprint 291 — finish the capability-protocol and metadata tests

## scope

Finish `tests/agents/models/test_capability_protocols.py` and `tests/agents/models/test_metadata_probes.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/agents/models/test_capability_protocols.py`
- `tests/agents/models/test_metadata_probes.py`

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

- `tests/agents/models/test_capability_protocols.py`
- `tests/agents/models/test_metadata_probes.py`

### Edits

**`tests/agents/models/test_capability_protocols.py`**, lines 3–14. Old:

```
"""The three capability Protocols the session and the tool loop narrow a responder by.

  - `ToolCallingResponder`: `achat_tools` and `achat_tools_metered`. `OllamaResponder` carries
    both; `DeterministicResponder` carries neither.
  - `StreamingResponder`: `astream` and `stream_format`. `CommandLineResponder` carries both;
    `OllamaResponder` carries neither.
  - `CommandMetadata`: `name` and `command`. `CommandLineResponder` carries both;
    `OllamaResponder` carries neither.

Constructing each driver touches no network: `OllamaResponder.__init__` only sets fields, and
`CommandLineResponder.__init__` only validates a non-empty command.
"""
```

New:

```
"""Tests which responders satisfy the tool-calling, streaming and command-metadata protocols."""
```

**`tests/agents/models/test_metadata_probes.py`**, lines 3–15. Old:

```
"""Card 402 — the driver-metadata capability Protocols are faithful to the real adapters.

Card 402 replaced the `getattr(driver, "name"|"command"|"context_tokens"|"_model")` metadata
probes in `session/__init__.py` and `transcript.py` with `isinstance` narrowing on
`CommandMetadata` (name+command) and `ModelIntrospection` (context_tokens+model). The migration
is behavior-preserving only while `isinstance(driver, Protocol)` is True exactly when the old
per-attribute `getattr` found its attribute. The golden master exercises only the
`DeterministicResponder` else-branch (every narrow False, the defaults fire); this test pins the
True-branch — `OllamaResponder` is a `ModelIntrospection`, `CommandLineResponder` is a
`CommandMetadata` — and the disjointness that makes the two Protocols a faithful split (the
card-400 finding: no concrete driver carries both surfaces). Without this, the
`ModelIntrospection` path has no non-realmodel regression guard.
"""
```

New:

```
"""Tests that the metadata protocols match the Ollama and command-line responders."""
```

### Content assertions

- `grep -qxF '"""Tests which responders satisfy the tool-calling, streaming and command-metadata protocols."""' tests/agents/models/test_capability_protocols.py`
- `grep -qxF '"""Tests that the metadata protocols match the Ollama and command-line responders."""' tests/agents/models/test_metadata_probes.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/models/test_capability_protocols.py tests/agents/models/test_metadata_probes.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_capability_protocols.py tests/agents/models/test_metadata_probes.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_capability_protocols.py tests/agents/models/test_metadata_probes.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/models/test_capability_protocols.py tests/agents/models/test_metadata_probes.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/models/test_capability_protocols.py tests/agents/models/test_metadata_probes.py` returns 0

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
