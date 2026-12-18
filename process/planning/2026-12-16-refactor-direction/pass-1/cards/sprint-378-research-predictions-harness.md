# Sprint 378 — one-sentence docstrings for `swebench/predictions.py` and `swebench/harness.py`

```yaml
---
id: 378
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstrings of `research/swebench/predictions.py` and `research/swebench/harness.py` with one plain sentence each. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/swebench/predictions.py`
- `research/swebench/harness.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the module docstring changes in each file; every import, name and statement stays.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/predictions.py`
- `research/swebench/harness.py`

### Change 1: `research/swebench/predictions.py`, lines 3–7

Old:

```python
"""SWE-bench predictions, pure and tested: forming the prediction (the three real fields, no
invention), reading `resolved` off a report, reading the run report (asserting schema_version 2 so a
harness bump fails loudly), and verifying our field-name constants against the installed swebench
when present (the bridge-mapping discipline, executable).
"""
```

New:

```python
"""Writes SWE-bench predictions, reads the harness reports, and checks the harness key names."""
```

### Change 2: `research/swebench/harness.py`, lines 3–26

Old:

```python
"""SWE-bench external-grader Adapter — Sprint 5.

Binds the assay layer's external-grader Oracle to the OFFICIAL swebench evaluation harness, per
docs/swebench/swebench-bridge-mapping.md (reverse-engineered from the real princeton-nlp/SWE-bench
source, pin 4.1.0). The harness grades by running each instance in Docker and writing a per-instance
report.json with a `resolved` bool — an EXTERNAL, non-deterministic system, so this is an
external-grader Oracle (run-and-observe, NOT replayable), exactly the class the design reserves for
it (design §3).

ENV-GATED (Docker + swebench + image pulls, on the Architect's box, never in this session / CI):
actually invoking the harness — `run_swebench` lazy-imports swebench and is the run-and-observe
truth source whose verdict is captured once. The Adapter never constructs Docker image names by hand
(the `__`->`_1776_` / arch / namespace rules live in swebench's TestSpec); it drives the harness and
reads its reports.

VALIDATION PATH (Architect's box): the harness accepts the literal predictions_path `"gold"` to run
the reference patches — so the binding can be differential-tested (gold must resolve; an empty patch
must not) WITHOUT any topology, isolating Adapter correctness from topology quality. Do that first.

Note: SWE-bench-Live (the contamination-dated split the design wants as PRIMARY) ships its OWN
harness and image set keyed by an `image_key` column — a DISTINCT backend, not wired here; this
module targets the stock swebench harness. SWE-bench-Live is a follow-up backend (bridge mapping
§5.2 / §6).
"""
```

New:

```python
"""Runs the official SWE-bench evaluation harness and reads back each instance's verdict."""
```

### Content assertions

- `grep -Fxq '"""Writes SWE-bench predictions, reads the harness reports, and checks the harness key names."""' research/swebench/predictions.py`
- `grep -Fxq "\"\"\"Runs the official SWE-bench evaluation harness and reads back each instance's verdict.\"\"\"" research/swebench/harness.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/predictions.py research/swebench/harness.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/predictions.py research/swebench/harness.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/swebench/predictions.py research/swebench/harness.py`
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_assay_swebench.py research/tests/swebench/test_harness_events.py research/tests/swebench/test_per_cell_timeout.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the one sentence above, and every command returns 0.

## notes

The old text of `harness.py` cites a sprint and section marks. `test_harness_events.py` reads the source of `harness.py` for five event names and the string `"harness"`; all six stand in the code below the docstring. The Docker tests of the harness binding are not run here.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
