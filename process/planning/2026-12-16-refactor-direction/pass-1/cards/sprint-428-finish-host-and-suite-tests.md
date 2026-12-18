---
id: 428
status: pending
phase: 1
pass_kind: docs
---

# Sprint 428 — finish the host-backend and suite tests

## scope

Finish `research/tests/swebench/test_assay_swebench_host.py` and `research/tests/swebench/test_assay_swebench_suite.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/swebench/test_assay_swebench_host.py`
- `research/tests/swebench/test_assay_swebench_suite.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test, import or assertion changes.
- Both files stay in their folder.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/test_assay_swebench_host.py`
- `research/tests/swebench/test_assay_swebench_suite.py`

### Edits

**`research/tests/swebench/test_assay_swebench_host.py`**, lines 3–4. Old:

```
"""Host-backend coding step — the non-network parts (file pick parsing). The clone+grade integration
is env-gated and run live."""
```

New:

```
"""Tests that the host backend picks only a file the repository holds."""
```

**`research/tests/swebench/test_assay_swebench_suite.py`**, lines 3–10. Old:

```
"""SWE-bench Adapter/Suite wiring — the non-Docker parts. `prepare_swebench_case` (git + Docker) is
env-gated and exercised live; here we prove an Arm builds a topology from a prepared payload and the
Suite assembles + validates, with no I/O.

Sprint 199c (roadmap v2 S7b close): `solver_topology_from_payload` and `swebench_solver_arm`
migrated off the heavy `swebench_solver_topology_with_test_selection` — both now build the
light `swebench_repair_topology`. The pre-Sprint-199c per-file DeprecationWarning filter is
gone; the migration removed the last live callers of the deprecated heavy topology."""
```

New:

```
"""Tests that the SWE-bench arms build topologies and the suite assembles, without I/O."""
```

### Content assertions

- `grep -qxF '"""Tests that the host backend picks only a file the repository holds."""' research/tests/swebench/test_assay_swebench_host.py`
- `grep -qxF '"""Tests that the SWE-bench arms build topologies and the suite assembles, without I/O."""' research/tests/swebench/test_assay_swebench_suite.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" research/tests/swebench/test_assay_swebench_host.py research/tests/swebench/test_assay_swebench_suite.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/test_assay_swebench_host.py research/tests/swebench/test_assay_swebench_suite.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/test_assay_swebench_host.py research/tests/swebench/test_assay_swebench_suite.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/tests/swebench/test_assay_swebench_host.py research/tests/swebench/test_assay_swebench_suite.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_assay_swebench_host.py research/tests/swebench/test_assay_swebench_suite.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
