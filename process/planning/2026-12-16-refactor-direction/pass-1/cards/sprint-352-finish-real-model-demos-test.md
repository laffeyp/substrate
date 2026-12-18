# Sprint 352 — finish `tests/examples/test_real_model_demos.py`

---
id: 352
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/examples/test_real_model_demos.py` opens with one sentence saying what it tests, in place of a heading and an account of the suite's history.

## prerequisites

- none

## context_files

- `tests/examples/test_real_model_demos.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/examples/test_real_model_demos.py`

### Invariants

- No test, assertion, marker or skip changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/test_real_model_demos.py`

### Edits

Lines 3–25, old:

```python
"""Real-model demo suite — every application's CLAIM, proven against a LIVE local model.

Deterministic CI proves only the wiring; per the spec it "sanitizes away the thing each topology
exists to demonstrate". This suite runs each application against a REAL local LLM (Ollama) and
asserts the claim FROM THE RECORD. The model's words are non-deterministic and irrelevant; the
topology's BEHAVIOUR is what we assert, with a deterministic predicate — NEVER an LLM-as-judge.

Every predicate here is SUBSTANTIVE and is built to FAIL on a thin/wrong run, not just on a crash:
it asserts the *thing* (distinct answers = real disagreement; the decision parsed from the real
turn, not the detector's CI fallback; recursion actually reaching the depth bound), never just "an
event exists". A predicate that cannot fail on a thin run is worthless (see the suite's history: a
div-by-zero "ensemble" where everyone agreed once passed a shell predicate).

MODELS: weak+fast `llama3.2:1b` where the claim is STRUCTURAL (it just needs real output); the
capable `qwen2.5:7b-instruct` where the claim needs reasoning (disagreement, debate progression,
role-divergent review, a real game decision). `deepseek-r1:8b` is avoided — it returns empty
content.

GATING — two outcomes, never conflated:
  - a required model ABSENT  -> SKIP (reason names the model); inert on machines without it.
  - model PRESENT but the predicate FAILS -> HARD FAIL (the demo did not demonstrate).
Run here (Ollama present): part of `uv run pytest`. Deselect elsewhere: `pytest -m "not realmodel"`.
"""
```

New:

```python
"""Tests the claims of the topologies on live Ollama models and skips when a model is absent."""
```

### Content assertions

- `grep -qxF '"""Tests the claims of the topologies on live Ollama models and skips when a model is absent."""' tests/examples/test_real_model_demos.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/test_real_model_demos.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/test_real_model_demos.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/examples/test_real_model_demos.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/test_real_model_demos.py -k test_pipeline_cascade_halt_and_resume` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file opens with its sentence, imports, and passes its one test that calls no model.

## notes

The other ten tests call live Ollama models and their results vary. On 2026-12-17, with no card applied, `test_ensemble_real_disagreement_and_cancel` failed in a run of `tests/examples tests/scripts` and passed when run alone a few minutes later. The card changes only the docstring, so its check is the one test whose result does not depend on a model. No test is removed or skipped in the file.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
