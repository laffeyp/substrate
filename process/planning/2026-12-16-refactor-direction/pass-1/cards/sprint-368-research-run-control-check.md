# Sprint 368 — one-sentence docstrings for `assay/run.py` and `assay/control_check.py`

```yaml
---
id: 368
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstrings of `research/assay/run.py` and `research/assay/control_check.py` with one plain sentence each. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/assay/run.py`
- `research/assay/control_check.py`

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

- `research/assay/run.py`
- `research/assay/control_check.py`

### Change 1: `research/assay/run.py`, lines 3–24

Old:

```python
"""The control plane — run each Arm on each Case, grade, collect (Sprint 4 execution).

Each Arm is a normal top-level run at its OWN minted root — not a meta-topology — and the Oracle
reads the resulting record. `embedded_substrate` is for a topology that embeds a sub-substrate; the
harness does not need it. NB: the design doc contradicts itself here — §A1 sketches
arms-via-embedded_substrate with two records, §A5 argues no outer topology. This implementation
takes the plain-Runtime path as the simpler one; the choice is deferred to open-decision §8.3. Do
not cite the design as cleanly mandating either form.

Two TIME axes, kept distinct because conflating them inverts the concurrency benefit: the REAL
elapsed wall-clock of each run (timed around `Runtime.run` — this is where N concurrent Producers
show up as a DROP), and the SUM of per-call inference latencies (a work measure that OVERCOUNTS when
calls overlap, so it must never be read as latency). Tokens and both times are measurements, not a
cost (there is no money here).

Sprint 199 (roadmap v2 S7a) — the assay layer's generic per-cell orchestrator:
`run_suite_with_salvage` runs a Suite over its (arm, case, trial) triples with concurrency,
per-cell wall-clock (`PerCellBudget`), a salvage short-circuit that regrades a finished record
without new model calls, and typed exception classification. The runner writes the JSONL rows via
an `on_outcome` callback — the loop does not own disk. Sprint 199b then rewrites the confirmatory
runner around `run_suite_with_salvage`, cutting it from 1045 lines to ~350.
"""
```

New:

```python
"""Runs each arm of a suite on each case, grades the record, and collects the per-cell results."""
```

### Change 2: `research/assay/control_check.py`, lines 3–11

Old:

```python
"""The control-ran conformance check — Sprint 3, the anti-cargo-cult enforcement surface.

The round-1 design (§4.1) requires a reported result to be a delta against a control that ACTUALLY
RAN — and that this be an EXECUTABLE check, not a type. The project's own scar tissue is the reason:
a type happily told a lie (the dead `LET_FINISH` enum; the fake-but-named-real R-3 'checker'), both
green under mypy, caught only by reading the claim against the code. So the guard is a function over
the collected CaseResults, three-state, and `build_report` refuses to emit any delta unless it
returns `pass`. There is no way to get a delta number without the control having run on every Case.
"""
```

New:

```python
"""Checks that a suite's control arm ran on every case before a report gives any delta."""
```

### Content assertions

- `grep -Fxq '"""Runs each arm of a suite on each case, grades the record, and collects the per-cell results."""' research/assay/run.py`
- `grep -Fxq "\"\"\"Checks that a suite's control arm ran on every case before a report gives any delta.\"\"\"" research/assay/control_check.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/assay/run.py research/assay/control_check.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/assay/run.py research/assay/control_check.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/assay/run.py research/assay/control_check.py`
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_run_suite_with_salvage.py research/tests/assay/test_assay_control_plane.py research/tests/swebench/test_confirmatory_runner_exception_scope.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the one sentence above, and every command returns 0.

## notes

The old texts cite sprints, a design round and section marks. `test_confirmatory_runner_exception_scope.py` reads the source of `run.py`, so it is among the tests.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
