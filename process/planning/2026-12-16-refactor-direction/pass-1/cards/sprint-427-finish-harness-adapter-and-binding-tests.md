---
id: 427
status: pending
phase: 1
pass_kind: docs
---

# Sprint 427 — finish the harness adapter and binding tests

## scope

Finish `research/tests/swebench/test_assay_swebench.py` and `research/tests/swebench/test_assay_swebench_harness_binding.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/swebench/test_assay_swebench.py`
- `research/tests/swebench/test_assay_swebench_harness_binding.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test, import, skip or assertion changes.
- Both files stay in their folder.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/test_assay_swebench.py`
- `research/tests/swebench/test_assay_swebench_harness_binding.py`

### Edits

**`research/tests/swebench/test_assay_swebench.py`**, lines 3–12. Old:

```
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

```
"""Tests the SWE-bench predictions, reports, oracles and harness binding, without Docker."""
```

**`research/tests/swebench/test_assay_swebench_harness_binding.py`**, lines 3–26. Old:

```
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

```
"""Tests the SWE-bench harness binding against the installed package and live Docker runs."""
```

### Content assertions

- `grep -qxF '"""Tests the SWE-bench predictions, reports, oracles and harness binding, without Docker."""' research/tests/swebench/test_assay_swebench.py`
- `grep -qxF '"""Tests the SWE-bench harness binding against the installed package and live Docker runs."""' research/tests/swebench/test_assay_swebench_harness_binding.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" research/tests/swebench/test_assay_swebench.py research/tests/swebench/test_assay_swebench_harness_binding.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/test_assay_swebench.py research/tests/swebench/test_assay_swebench_harness_binding.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/test_assay_swebench.py research/tests/swebench/test_assay_swebench_harness_binding.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/tests/swebench/test_assay_swebench.py research/tests/swebench/test_assay_swebench_harness_binding.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_assay_swebench.py research/tests/swebench/test_assay_swebench_harness_binding.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

The two live tests are skipped unless `SWEBENCH_HARNESS_ENABLE=1`; `research/tests/conftest.py` gives the reason. The run command in the old docstring names `tests/test_assay_swebench_harness_binding.py`, a path that does not exist.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
