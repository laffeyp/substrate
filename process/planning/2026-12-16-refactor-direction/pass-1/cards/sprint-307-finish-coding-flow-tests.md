---
id: 307
status: pending
phase: 1
pass_kind: docs
---

# Sprint 307 — finish the coding-flow topology and drafter tests

## scope

Finish `tests/agents/patterns/test_coding_flow.py` and `tests/agents/patterns/test_coding_flow_drafter_failure.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/agents/patterns/test_coding_flow.py`
- `tests/agents/patterns/test_coding_flow_drafter_failure.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test, import, marker or assertion changes.
- Both files stay in their folder.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/patterns/test_coding_flow.py`
- `tests/agents/patterns/test_coding_flow_drafter_failure.py`

### Edits

**`tests/agents/patterns/test_coding_flow.py`**, lines 3–9. Old:

```
"""Tests for the coding_flow topology — best-of-N codegen + build-validation + a correction loop.

The validator runs a REAL gate (ruff + mypy + pytest in a subprocess), so the run is not
replay-deterministic (verdict order tracks subprocess timing). These assert the OUTCOME — which
candidate the gate passes, which terminal the run reaches — which IS deterministic for the canned
candidates. The @realmodel test closes the loop with a real local coder + the real gate.
"""
```

New:

```
"""Tests coding_flow: its gate, its choice of a passing candidate, and its correction loop."""
```

**`tests/agents/patterns/test_coding_flow_drafter_failure.py`**, lines 3–10. Old:

```
"""Characterization of the coding_flow drafter failure output (sprint 456).

Pins, at the body level, the exact event sequence the body yields when its model call raises, and
when it succeeds. Written against the old inline-catch body FIRST; the `on_failure`-wrapped body
must reproduce the same events. A failing call yields NO ModelUsage: the usage yield sits after a
successful `respond`. coding_flow names the failure by `describe_error(exc)` (type, message, cause
chain).
"""
```

New:

```
"""Tests the events the coding_flow drafter yields when its model call fails or succeeds."""
```

### Content assertions

- `grep -qxF '"""Tests coding_flow: its gate, its choice of a passing candidate, and its correction loop."""' tests/agents/patterns/test_coding_flow.py`
- `grep -qxF '"""Tests the events the coding_flow drafter yields when its model call fails or succeeds."""' tests/agents/patterns/test_coding_flow_drafter_failure.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/patterns/test_coding_flow.py tests/agents/patterns/test_coding_flow_drafter_failure.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/patterns/test_coding_flow.py tests/agents/patterns/test_coding_flow_drafter_failure.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/patterns/test_coding_flow.py tests/agents/patterns/test_coding_flow_drafter_failure.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/patterns/test_coding_flow.py tests/agents/patterns/test_coding_flow_drafter_failure.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/patterns/test_coding_flow.py tests/agents/patterns/test_coding_flow_drafter_failure.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

`mypy` covers only `src/substrate`, so it does not run here on the changed files; the coding gate under test runs `ruff`, `mypy` and `pytest` itself, and `uv run` puts them on the PATH. `test_walkthrough_ensemble_closes_the_loop` calls local models when Ollama holds one of `_CODERS`, and skips without one. It passed in 430 s on this machine on 2026-12-17, against its own limit of 600 s, so the `pytest` command runs in the background or with a limit above 660 s.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
