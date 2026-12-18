---
id: 308
status: pending
phase: 1
pass_kind: docs
---

# Sprint 308 — finish the two coding-gate tests

## scope

Finish `tests/agents/patterns/test_coding_gate_kills_its_group.py` and `tests/agents/patterns/test_coding_gate_python_home.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/agents/patterns/test_coding_gate_kills_its_group.py`
- `tests/agents/patterns/test_coding_gate_python_home.py`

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

- `tests/agents/patterns/test_coding_gate_kills_its_group.py`
- `tests/agents/patterns/test_coding_gate_python_home.py`

### Edits

**`tests/agents/patterns/test_coding_gate_kills_its_group.py`**, lines 3–8. Old:

```
"""A coding gate that times out leaves no process behind.

`subprocess.run(shell=True, timeout=…)` killed only the shell; the candidate's grandchildren kept
running in a deleted sandbox (lens audit F176: measured with `sleep 8; echo done` and
`sleep 8 & wait` under a 1 s timeout, both `sleep` processes survived).
"""
```

New:

```
"""Tests that a coding gate that times out kills its whole process group."""
```

**`tests/agents/patterns/test_coding_gate_python_home.py`**, lines 3–6. Old:

```
"""UI sprint 177: the app's Python home stays with the app. In the packaged app the server starts
with PYTHONHOME pointing into the bundle; a user's `python3` run with it died with "Failed to import
encodings module". After `release_python_home`, a session's bash gets no
PYTHONHOME, and the coding gate, which runs the app's own interpreter, gets it back."""
```

New:

```
"""Tests that the coding gate gets PYTHONHOME back after release_python_home takes it away."""
```

### Content assertions

- `grep -qxF '"""Tests that a coding gate that times out kills its whole process group."""' tests/agents/patterns/test_coding_gate_kills_its_group.py`
- `grep -qxF '"""Tests that the coding gate gets PYTHONHOME back after release_python_home takes it away."""' tests/agents/patterns/test_coding_gate_python_home.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/patterns/test_coding_gate_kills_its_group.py tests/agents/patterns/test_coding_gate_python_home.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/patterns/test_coding_gate_kills_its_group.py tests/agents/patterns/test_coding_gate_python_home.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/patterns/test_coding_gate_kills_its_group.py tests/agents/patterns/test_coding_gate_python_home.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/patterns/test_coding_gate_kills_its_group.py tests/agents/patterns/test_coding_gate_python_home.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/patterns/test_coding_gate_kills_its_group.py tests/agents/patterns/test_coding_gate_python_home.py` returns 0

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
