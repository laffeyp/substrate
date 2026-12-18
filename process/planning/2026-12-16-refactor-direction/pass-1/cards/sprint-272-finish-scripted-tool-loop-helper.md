# Sprint 272 — finish `tests/support/tool_loop.py`

---
id: 272
status: pending
phase: 1
pass_kind: architecture
---

## scope

Give `tests/support/tool_loop.py` a docstring whose first line is one whole sentence. Today the sentence runs over two lines. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Docstrings (rule 8)"
- `tests/support/tool_loop.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the context files

### Invariants

- `SUITE` and `scripted_loop` do not change.

## artifact contract

### Files created

none

### Files modified

- `tests/support/tool_loop.py`

### Edits

`tests/support/tool_loop.py`, lines 3–4. Old:

```python
"""The tool loop driven by the calculator example's deterministic model step: a `script` of
(tool, arguments) calls, or add then mul."""
```

New:

```python
"""Builds the tool loop on the calculator example's scripted model step, for the tests."""
```

### Content assertions

Each line exits 0.

```sh
grep -Fq 'scripted model step, for the tests."""' tests/support/tool_loop.py
sh -c '! grep -q "or add then mul" tests/support/tool_loop.py'
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/support/tool_loop.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/support/tool_loop.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/support/tool_loop.py
uv run --locked --extra dev --python 3.12 pytest tests/agents/tool_loop/test_parse_tool_call.py tests/agents/tool_loop/test_tool_context.py tests/agents/tool_loop/test_tool_loop.py tests/agents/tool_loop/test_tool_loop_declared.py tests/agents/tool_loop/test_tool_output_caps.py tests/agents/tool_loop/test_tool_progress.py tests/agents/tools/test_file_tools.py research/tests/assay/test_assay_oracle.py
```

## done criteria

The file opens with its one-line sentence, and the eight test files that import it pass.

## notes

None.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.
