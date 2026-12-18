# Sprint 336 — finish `scripts/eval_agent_models.py`

---
id: 336
status: pending
phase: 1
pass_kind: architecture
---

## scope

`scripts/eval_agent_models.py` opens with one sentence saying what the script does, in place of a first line that is not a whole sentence, with its usage below.

## prerequisites

- none

## context_files

- `scripts/eval_agent_models.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `scripts/eval_agent_models.py`

### Invariants

- No line below the docstring changes.

## artifact contract

### Files created

- none

### Files modified

- `scripts/eval_agent_models.py`

### Edits

Lines 3–15, old:

```python
"""Capability eval — give the tool-using agent REAL tasks across Ollama model tiers and report how
each model does. The test the usage transcript demanded: write a poem, create a doc, write simple
software. It surfaces real behavior — e.g. a model that REFUSES to write a poem because it thinks it
can only act through tools (the bug this eval helped catch and the prompt fix addresses).

Real-model, slow, non-deterministic → a DIAGNOSTIC script, NOT a CI gate (like the walkthrough
tests).

    cd substrate
    uv run python scripts/eval_agent_models.py                                  # default tiers
    uv run python scripts/eval_agent_models.py --models llama3.2:1b,qwen2.5-coder:7b
    uv run python scripts/eval_agent_models.py --models qwen3-coder:480b-cloud --tasks poem
"""
```

New:

```python
"""Runs the tool-using agent on small tasks across Ollama models and prints how each one did.

Usage, with Ollama running and the models pulled:
    uv run python scripts/eval_agent_models.py
    uv run python scripts/eval_agent_models.py --models llama3.2:1b,qwen2.5-coder:7b
    uv run python scripts/eval_agent_models.py --models qwen3-coder:480b-cloud --tasks poem

--models  comma-separated Ollama models
          (default llama3.2:1b,qwen2.5-coder:7b,qwen3-coder:480b-cloud)
--tasks   comma-separated tasks out of poem, doc and software (default all three)
"""
```

### Content assertions

- `grep -qxF '"""Runs the tool-using agent on small tasks across Ollama models and prints how each one did.' scripts/eval_agent_models.py` returns 0
- `grep -qxF '    uv run python scripts/eval_agent_models.py' scripts/eval_agent_models.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check scripts/eval_agent_models.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/eval_agent_models.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml scripts/eval_agent_models.py` returns 0
- `uv run --locked --extra dev --python 3.12 python -m py_compile scripts/eval_agent_models.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The script opens with its sentence and compiles.

## notes

No test covers the script. `--help` describes `--models` and `--tasks` from `_parse`, which this card leaves as it is.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
