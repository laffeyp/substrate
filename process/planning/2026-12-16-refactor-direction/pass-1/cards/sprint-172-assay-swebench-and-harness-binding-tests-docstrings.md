# Sprint 172 — the SWE-bench adapter and harness-binding tests open with one plain sentence

```yaml
---
id: 172
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes either file.

## scope

Replace the module docstrings of `research/tests/swebench/test_assay_swebench.py` (which cites sprint 5) and `research/tests/swebench/test_assay_swebench_harness_binding.py` (which cites sprint 146a and names `scripts/swebench_smoke.py` and `tests/test_assay_swebench_harness_binding.py`, paths that do not exist) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and the two files pass and skip as before.

## prerequisites

- none (deck order: after 171)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/swebench/test_assay_swebench.py` (395 lines)
- `research/tests/swebench/test_assay_swebench_harness_binding.py` (102 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; the `swebench_harness` markers and skip messages stay. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/test_assay_swebench.py`
- `research/tests/swebench/test_assay_swebench_harness_binding.py`

### Steps

1. In `research/tests/swebench/test_assay_swebench.py`, replace lines 3–12.

   Old:

```python
"""SWE-bench external-grader Adapter — Sprint 5. Pure binding only: no Docker, no swebench
installed.

Covers what the Adapter does WITHOUT the harness: forming the three-field prediction (no invented
fields), writing predictions JSONL, reading `resolved` off a per-instance report.json (including the
model-name '/'->'__' rewrite the harness uses), asserting the run-report schema_version, the
constants-verify no-op when swebench is absent, and the Oracle reading a verdict from a pre-run
report (stamped run-and-observe). The actual harness invocation (`run_swebench`) is env-gated and
never called here — it needs Docker + swebench + image pulls on the Architect's box.
"""
```

   New:

```python
"""Tests the SWE-bench predictions, reports, oracles and harness binding, without Docker."""
```

   The file is then 386 lines; the blank line and `import json` follow unchanged.

2. In `research/tests/swebench/test_assay_swebench_harness_binding.py`, replace lines 3–26.

   Old:

```python
"""Gold-differential harness-binding pins for `research.swebench.harness` (sprint 146a).

Restores the coverage the deleted `scripts/swebench_smoke.py` provided — an end-to-end run of
the official SWE-bench 4.x harness through our binding, with two orthogonal cases: the reference
patch MUST grade resolved=True; an empty patch MUST grade resolved=False. Together these pin the
whole binding surface (`verify_constants`, `make_prediction`, `write_predictions`, `run_swebench`,
`read_resolved`, `read_run_report`) against a real harness run, not a fixture.

Env-gated three ways — the test SKIPS unless all are satisfied:

    1. `swebench` is importable (the harness itself)
    2. `docker` is on PATH (the harness runs each instance in Docker)
    3. `SWEBENCH_HARNESS_ENABLE=1` env var is set (opt-in gate — an emulated x86 image pull on
       arm64 can take 10+ minutes; nobody should hit this by accident from `pytest`)

Run explicitly on the Architect's box (Docker + swebench installed + the eval image cached):

    SWEBENCH_HARNESS_ENABLE=1 uv run python -m pytest \\
        tests/test_assay_swebench_harness_binding.py -m swebench_harness -v

Skips silently in CI + everywhere else. The gold_resolves case is the load-bearing check — if it
FAILS with the current pinned swebench, the binding drifted (a key rename, a report-path change,
a schema bump) and needs re-verifying against docs/swebench/swebench-bridge-mapping.md.
"""
```

   New:

```python
"""Tests the SWE-bench harness binding against a live harness run, when Docker is enabled."""
```

   The file is then 79 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p research/tests/swebench/test_assay_swebench.py` prints `"""Tests the SWE-bench predictions, reports, oracles and harness binding, without Docker."""`.
- `sed -n 3p research/tests/swebench/test_assay_swebench_harness_binding.py` prints `"""Tests the SWE-bench harness binding against a live harness run, when Docker is enabled."""`.
- `test "$(wc -l < research/tests/swebench/test_assay_swebench.py)" -eq 386 && test "$(wc -l < research/tests/swebench/test_assay_swebench_harness_binding.py)" -eq 79` returns 0.
- `sh -c "! grep -qiE 'sprint|swebench_smoke|tests/test_assay_swebench_harness_binding' research/tests/swebench/test_assay_swebench.py research/tests/swebench/test_assay_swebench_harness_binding.py"` returns 0.
- `head -1 research/tests/swebench/test_assay_swebench.py research/tests/swebench/test_assay_swebench_harness_binding.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/test_assay_swebench.py research/tests/swebench/test_assay_swebench_harness_binding.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/test_assay_swebench.py research/tests/swebench/test_assay_swebench_harness_binding.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_assay_swebench.py research/tests/swebench/test_assay_swebench_harness_binding.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: both files are under `research/tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `25 passed, 1 skipped, 2 deselected` at `76feb96b`, on a machine without `swebench` installed: the skip is `test_constants_verify_against_installed_swebench`, and the two deselected tests carry `swebench_harness`. The card leaves these counts as they are.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 37 and 38 of the list in `DECK-chunk-1.md` (deck Settled 9).
- The run instructions in the old binding docstring go with it. How the Docker tier is enabled is stated by `research/tests/conftest.py` (`SWEBENCH_HARNESS_ENABLE=1`) and by the `swebench_harness` marker's text in `pyproject.toml`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
