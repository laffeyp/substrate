# Sprint 200 — `tests/conformance/test_performance.py` and `tests/examples/code_evolution/test_code_evolution_join.py` open with one plain sentence

```yaml
---
id: 200
status: pending
phase: 1
pass_kind: docs
---
```

Kind: describe (module docstring only). Written against substrate `76feb96b`. No card of 054–108 changes either file.

## scope

Replace the module docstring of `tests/conformance/test_performance.py` (lines 3–26) and of `tests/examples/code_evolution/test_code_evolution_join.py` (lines 3–7) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: line 3 of each file is exactly the new one-line docstring, the license header on lines 1–2 is unchanged, and both files still collect and pass the same tests.

## prerequisites

- none. Deck order: this card runs after 199.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/conformance/test_performance.py` (54 lines)
- `tests/examples/code_evolution/test_code_evolution_join.py` (41 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the module docstring changes in each file; lines 1–2 (the license header) and every line after the docstring stay as they are.
- No test is removed, skipped or renamed: `test_performance.py` keeps its two test functions (one skipped unless `SUBSTRATE_PERF_GATE` is set, as today) and `test_code_evolution_join.py` its one.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/conformance/test_performance.py`
- `tests/examples/code_evolution/test_code_evolution_join.py`

### Steps

1. In `tests/conformance/test_performance.py`, replace lines 3–26 with one line.

   Old lines 3–26:

```python
"""N-PERF-1 performance floor (product N-PERF-1 as amended by A2.1; technical §18;
conformance check 15).

Measures sustained append throughput at the F-PRED-1 filtered reference shape (50 Triggers
across 10 kinds / 10 Views, subscription-filtered to <=5 substantive per append) and records
the REAL number, gating on the floor.

FLOOR = 40,000 appends/sec (product amendment A2.1). The original DRAFT 7 floor of 100K was
derived from a D-9 prototype that did NOT measure the per-frame RFC 8785 canonical encoding
the product requires for D-7 byte-identity — it measured a lighter operation than a real
append. The shipping implementation sustains ~56K/sec at this shape on an idle machine; the
dominant per-append cost is the pure-Python rfc8785 encoder (correctness-critical, left
as-is). (A compiled JCS encoder is the post-1.0 lever if a deterministic firehose ever needs
more; do not hand-write one — byte-identity is the contract.)

WHY THE FLOOR GATE IS OPT-IN (review #9): append throughput is hardware- and
contention-sensitive — the same code measured ~56K on an idle box and ~20K on a loaded one.
A hard `assert rate >= FLOOR` in the default unit suite therefore couples suite green-ness to
machine load, which has nothing to do with code correctness, and flakes on any busy CI runner
or dev box. So the floor gate is SKIPPED by default and opt-in via `SUBSTRATE_PERF_GATE=1`
(run it deliberately on a controlled machine). The honest release-time floor lives in
`substrate conformance` check 15, which measures and FAILs honestly on the host it runs on.
The always-on `test_perf_probe_runs_and_reports_a_real_number` below proves the probe works
without gating on throughput, so the suite is deterministically green everywhere."""
```

   New line 3:

```python
"""Tests the append-rate probe, and the throughput floor when SUBSTRATE_PERF_GATE is set."""
```

2. In `tests/examples/code_evolution/test_code_evolution_join.py`, replace lines 3–7 with one line.

   Old lines 3–7:

```python
"""Sprint 450 — code_evolution builds its fan-in with `Join`.

Observation: the breeder fires once per generation at that generation's nth fitness, with the items
the inline arithmetic gave it.
"""
```

   New line 3:

```python
"""Tests that the code evolution breeder fires once per generation, after its n Fitness events."""
```

After the steps, `test_performance.py` has 31 lines and `test_code_evolution_join.py` 37.

### Content assertions

- `grep -cxF '"""Tests the append-rate probe, and the throughput floor when SUBSTRATE_PERF_GATE is set."""' tests/conformance/test_performance.py` prints `1`.
- `grep -cxF '"""Tests that the code evolution breeder fires once per generation, after its n Fitness events."""' tests/examples/code_evolution/test_code_evolution_join.py` prints `1`.
- `sed -n 5p tests/conformance/test_performance.py` prints `import os`.
- `sed -n 5p tests/examples/code_evolution/test_code_evolution_join.py` prints `from __future__ import annotations`.
- `grep -c '^# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0$' tests/conformance/test_performance.py tests/examples/code_evolution/test_code_evolution_join.py` prints `1` for each file.
- `sh -c "! grep -nE 'Sprint|§|amend' tests/conformance/test_performance.py tests/examples/code_evolution/test_code_evolution_join.py"` returns 0.
- `grep -cE '^(async )?def test_' tests/conformance/test_performance.py` prints `2`.
- `grep -cE '^(async )?def test_' tests/examples/code_evolution/test_code_evolution_join.py` prints `1`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/conformance/test_performance.py tests/examples/code_evolution/test_code_evolution_join.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/conformance/test_performance.py tests/examples/code_evolution/test_code_evolution_join.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/conformance/test_performance.py tests/examples/code_evolution/test_code_evolution_join.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- With `SUBSTRATE_PERF_GATE` unset, the pytest command above reports `2 passed, 1 skipped` (run at `76feb96b`); the skip is `test_n_perf_1_floor_reference_shape`, by its own `skipif`.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its license header, with the one-sentence docstring above, the tests give the same outcome as before, and every command above returns 0.

## notes

- Gap-B entries 93 and 94: `test_performance.py` cites "amendment" and "§", `test_code_evolution_join.py` cites "sprint 4" (from "Sprint 450").
- The old `test_performance.py` docstring explained why the floor test is opt-in; the `skipif` reason string on lines 39–41 (old numbering) still says so and is not touched. The reason for removing the paragraph belongs in the commit message.
- Neither file holds a NOTE comment.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
