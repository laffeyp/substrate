# Sprint 255 — finish the conformance tests

---
id: 255
status: pending
phase: 1
pass_kind: architecture
---

## scope

Replace the module docstrings of `tests/conformance/test_conformance.py` and `tests/conformance/test_performance.py` with one plain sentence each, without requirement, amendment or review numbers. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Docstrings (rule 8)"
- `tests/conformance/test_conformance.py`
- `tests/conformance/test_performance.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the context files

### Invariants

- No test is added, removed, skipped or weakened.
- The skip condition on `SUBSTRATE_PERF_GATE` and its reason stay as they are.

## artifact contract

### Files created

none

### Files modified

- `tests/conformance/test_conformance.py`
- `tests/conformance/test_performance.py`

### Edits

1. `tests/conformance/test_conformance.py`, lines 3–8. Old:

```python
"""Conformance-harness tests (product §7; the v1.0 release-gate spine).

Asserts the harness itself: the per-check three-state status (PASS/FAIL/DEFERRED), that
check 6 is a GENUINE third state (not a green pass), and the report semantics. Runs with the
perf probe OFF (check 15 has its own dedicated benchmark + an honest open-floor status), so
this stays green and fast while never hiding the deferred/perf truth."""
```

New:

```python
"""Tests the conformance harness: each check status, a replay mismatch, and the report totals."""
```

2. `tests/conformance/test_performance.py`, lines 3–26. Old:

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

New:

```python
"""Tests the append-rate probe, and the throughput floor when SUBSTRATE_PERF_GATE is set."""
```

### Content assertions

Each line exits 0.

```sh
grep -Fxq '"""Tests the conformance harness: each check status, a replay mismatch, and the report totals."""' tests/conformance/test_conformance.py
grep -Fxq '"""Tests the append-rate probe, and the throughput floor when SUBSTRATE_PERF_GATE is set."""' tests/conformance/test_performance.py
sh -c '! grep -q "§" tests/conformance/test_conformance.py tests/conformance/test_performance.py'
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/conformance/test_conformance.py tests/conformance/test_performance.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/conformance/test_conformance.py tests/conformance/test_performance.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/conformance/test_conformance.py tests/conformance/test_performance.py
uv run --locked --extra dev --python 3.12 pytest tests/conformance/test_conformance.py tests/conformance/test_performance.py
```

## done criteria

Each file opens with its one-line sentence, and both pass, with the floor test skipped as it is today.

## notes

The reason the floor test is off by default stays in the `reason` of its `skipif` mark, lines 39–41.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.
