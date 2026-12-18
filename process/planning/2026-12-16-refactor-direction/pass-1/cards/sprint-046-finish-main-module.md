# Sprint 046 — finish `__main__.py`

---
id: 046
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/__main__.py` opens with one sentence that fits its first line. The checkable property: the file passes the form checks.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings"
- `src/substrate/__main__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `python -m substrate` runs the same command

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/__main__.py`

### Edits

Lines 3–4, old:

```python
"""`python -m substrate` runs the `substrate` command through the interpreter that installed it, so
the command works when the install's script folder is not on PATH."""
```

New:

```python
"""Runs the `substrate` command, so `python -m substrate` works when the script is not on PATH."""
```

### Content assertions

- `grep -q '^"""Runs the `substrate` command' src/substrate/__main__.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/__main__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/__main__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/__main__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/__main__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "[__main__.py]"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/command_line/test_main_module.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`__main__.py` meets the form, and the checks return 0.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
