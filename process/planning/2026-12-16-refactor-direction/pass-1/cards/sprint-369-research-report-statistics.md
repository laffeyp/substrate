# Sprint 369 — one-sentence docstrings for `assay/report.py` and `assay/statistics.py`

```yaml
---
id: 369
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstrings of `research/assay/report.py` and `research/assay/statistics.py` with one plain sentence each. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/assay/report.py`
- `research/assay/statistics.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the module docstring changes in each file; every import, name and statement stays. The import inside `build_report` (`report.py` line 201) stays: `ruff-form.toml` does not apply `PLC0415` to `research/`.

## artifact contract

### Files created

- none

### Files modified

- `research/assay/report.py`
- `research/assay/statistics.py`

### Change 1: `research/assay/report.py`, lines 3–21

Old:

```python
"""Report + paired statistics — Sprint 4 output.

Per-Arm pass-rate over the Suite; each non-control Arm compared to the control by an EXACT McNemar
test PAIRED across Cases (design §4.6 — pairing removes between-Case variance; the exact binomial
handles the small discordant counts a real run produces). Measurements are reported SEPARATELY:
quality (pass rate), completion tokens, elapsed wall-clock (`elapsed_ms` — the latency axis, where N
concurrent Producers show up as a DROP), and summed inference time (`inference_ms` — a work measure
that overcounts under concurrency, never read as latency). Never fused; none is a cost. The
delta-vs-control is GATED by the control-ran conformance check (Sprint 3): no control on the log, no
delta — the value stays None and the check state says why.

The PRIMARY significance surface is a PAIRED two-level bootstrap on Δ-pass^k (`stats`): resample
Cases, then trials within each Case, so trial-level uncertainty is CARRIED, not collapsed. A TOST
equivalence verdict against the Suite's PRE-REGISTERED margin distinguishes superior / equivalent
(CI inside ±margin — a REAL null) / inferior / inconclusive — non-significance is never silently
read as "no effect" (the crack the external review caught). Multiplicity across the arm matrix is
controlled by Benjamini-Hochberg FDR. The exact McNemar p-value is kept as a SECONDARY binary
cross-check. The bootstrap is seeded, so the Report is REPEATABLE (same results -> same CI).
"""
```

New:

```python
"""Builds a suite's per-arm report: pass rates, usage, and paired statistics against control."""
```

### Change 2: `research/assay/statistics.py`, lines 3–25

Old:

```python
"""Corrected statistics for the assay Report (external-review folds).

Replaces "collapse k trials to a boolean, feed McNemar, accept the null on non-significance" — which
under-propagates trial variance (crack 4) and treats non-significance as equivalence (crack 3) —
with the textbook instruments, applied to agent orchestration:

  - **pass^k** as the reliability estimand (tau-bench 2024): the probability that ALL k independent
    attempts pass, estimated from n trials as the unbiased subset ratio C(passes, k) / C(n, k). This
    is distinct from pass@k (which caps an oracle selector); pass^k measures consistency.
  - a PAIRED two-level bootstrap on the per-Case Δ-pass^k (resample Cases, then resample trials
    within each Case) — carrying the trial-level uncertainty the boolean collapse discarded.
  - an EQUIVALENCE verdict against a PRE-SPECIFIED margin by CI-inclusion (the percentile-bootstrap
    analogue of TOST, Lakens 2017 — NOT the Tango/Nam score-TOST the power analysis prefers; that
    score test is the upgrade owed before any equivalence claim actually runs). The CI is the
    bootstrap percentile interval, ~0.068 coverage error (the mild variant), not the Wald ~0.20. A
    non-significant result is NOT "no effect"; to claim equivalence the whole CI must sit inside
    ±margin, and a zero-width (all-identical) bootstrap is ruled INCONCLUSIVE, never equivalent.
  - Benjamini-Hochberg FDR across the arm matrix (Benjamini & Hochberg 1995) — raw per-arm p-values
    are uncorrected; BH is less conservative than Holm for many arms.

None of this is novel (Dietterich 1998; Lakens 2017; BH 1995; Miller, "Adding Error Bars to Evals,"
2024). The layer's contribution is importing it, not inventing it.
"""
```

New:

```python
"""Assay statistics: pass^k, a paired bootstrap interval, equivalence verdicts and BH-FDR."""
```

### Content assertions

- `grep -Fxq "\"\"\"Builds a suite's per-arm report: pass rates, usage, and paired statistics against control.\"\"\"" research/assay/report.py`
- `grep -Fxq '"""Assay statistics: pass^k, a paired bootstrap interval, equivalence verdicts and BH-FDR."""' research/assay/statistics.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/assay/report.py research/assay/statistics.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/assay/report.py research/assay/statistics.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/assay/report.py research/assay/statistics.py`
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_report_arm_fields.py research/tests/assay/test_assay_report_reproduction.py research/tests/assay/test_assay_report_unpublishable.py research/tests/assay/test_assay_stats.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the one sentence above, and every command returns 0.

## notes

The old texts cite sprints, a section mark and review findings.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
