# Sprint 206 — `tests/examples/test_pair_coding.py` and `tests/examples/test_real_model_demos.py` open with one plain sentence

```yaml
---
id: 206
status: pending
phase: 1
pass_kind: docs
---
```

Kind: describe (module docstring only). Written against substrate `76feb96b`. No card of 054–108 changes either file.

## scope

Replace the module docstring of `tests/examples/test_pair_coding.py` (lines 3–8) and of `tests/examples/test_real_model_demos.py` (lines 3–25) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: line 3 of each file is exactly the new one-line docstring, the license header on lines 1–2 is unchanged, and both files still collect and pass the same tests.

## prerequisites

- none. Deck order: this card runs after 205.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/examples/test_pair_coding.py` (83 lines)
- `tests/examples/test_real_model_demos.py` (333 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the module docstring changes in each file; lines 1–2 (the license header) and every line after the docstring stay as they are.
- No test is removed, skipped or renamed: `test_pair_coding.py` keeps its three test functions and `test_real_model_demos.py` its eleven, with `pytestmark = pytest.mark.realmodel` and the `_require` skip unchanged.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/test_pair_coding.py`
- `tests/examples/test_real_model_demos.py`

### Steps

1. In `tests/examples/test_pair_coding.py`, replace lines 3–8 with one line.

   Old lines 3–8:

```python
"""Pair coding topology — CI MODE structural tests (Sprint 131).

Deterministic driver + navigator, asserting the wiring: the driver streams chunks in
instantiations, the navigator reviews each chunk (never itself), its Suggestion is staged
(substrate.InjectionApplied) and reaches the driver's NEXT instantiation's resolved input.
"""
```

   New line 3:

```python
"""Tests that pair coding starts a driver per chunk and routes each Suggestion to the next one."""
```

2. In `tests/examples/test_real_model_demos.py`, replace lines 3–25 with one line.

   Old lines 3–25:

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

   New line 3:

```python
"""Tests each example against live local Ollama models, skipping a test whose model is absent."""
```

After the steps, `test_pair_coding.py` has 78 lines and `test_real_model_demos.py` 311.

### Content assertions

- `grep -cxF '"""Tests that pair coding starts a driver per chunk and routes each Suggestion to the next one."""' tests/examples/test_pair_coding.py` prints `1`.
- `grep -cxF '"""Tests each example against live local Ollama models, skipping a test whose model is absent."""' tests/examples/test_real_model_demos.py` prints `1`.
- `sed -n 5p tests/examples/test_pair_coding.py` prints `import pytest`.
- `sed -n 5p tests/examples/test_real_model_demos.py` prints `from __future__ import annotations`.
- `grep -c '^# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0$' tests/examples/test_pair_coding.py tests/examples/test_real_model_demos.py` prints `1` for each file.
- `sh -c "! grep -nE 'Sprint|GATING|MODELS:' tests/examples/test_pair_coding.py tests/examples/test_real_model_demos.py"` returns 0.
- `grep -c '^pytestmark = pytest.mark.realmodel$' tests/examples/test_real_model_demos.py` prints `1`.
- `grep -cE '^(async )?def test_' tests/examples/test_pair_coding.py` prints `3`.
- `grep -cE '^(async )?def test_' tests/examples/test_real_model_demos.py` prints `11`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/test_pair_coding.py tests/examples/test_real_model_demos.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/test_pair_coding.py tests/examples/test_real_model_demos.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/test_pair_coding.py tests/examples/test_real_model_demos.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The outcome of the pytest command depends on the machine, as it does before the card. With Ollama reachable at `http://localhost:11434` and both `llama3.2:1b` and `qwen2.5:7b-instruct` present, it reports `14 passed` (run at `76feb96b`, about 47 seconds). Without them, ten real-model tests skip and it reports `4 passed, 10 skipped`: the three pair-coding tests and `test_pipeline_cascade_halt_and_resume`, which calls no `_require`. Either outcome exits 0; the builder reports which one it saw.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its license header, with the one-sentence docstring above, the tests give the same outcome as before on the same machine, and every command above returns 0.

## notes

- Gap-B entries 105 and 106: `test_pair_coding.py` cites "sprint 1" (from "Sprint 131"), `test_real_model_demos.py` cites "r1:" (from "llama3.2:1b" and "deepseek-r1:8b").
- How to deselect the real-model tests is also stated by the `realmodel` marker's comment in `pyproject.toml` (line 100), which is not touched.
- Neither file holds a NOTE comment.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
