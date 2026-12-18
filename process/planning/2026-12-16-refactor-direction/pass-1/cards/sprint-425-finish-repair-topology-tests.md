---
id: 425
status: pending
phase: 1
pass_kind: docs
---

# Sprint 425 — finish the repair-topology tests

## scope

Finish `research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py` and `research/tests/swebench/solver/test_swebench_solver.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py`
- `research/tests/swebench/solver/test_swebench_solver.py`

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

- `research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py`
- `research/tests/swebench/solver/test_swebench_solver.py`

### Edits

**`research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py`**, lines 3–16. Old:

```
"""Sprint 187 (roadmap v2 S2 dual-mode): `swebench_repair_topology(responders=None)`
runs against DeterministicResponder defaults and produces a byte-stable record.

Pin the additive contract:
- Caller omitting `responders=` gets a deterministic run — the same pattern every other
  bundled topology uses per `docs/adding-a-topology.md` § "Make it dual-mode".
- Caller supplying `responders=[...]` behaves identically to the pre-Sprint-187 shape.
- The deterministic run emits a `RepairSummary` terminal, matching the topology's own
  invariant (always-emit summary at every Solved/Exhausted terminal).

The topology still requires `base_checkout / issue / repo_skeleton / known_files` — those
are inputs to the topology, not model-seam parameters. A fixture repo covers them at
test time; bundled-registration (Sprint 188 follow-on) covers them at demo time.
"""
```

New:

```
"""Tests that the SWE-bench repair topology runs with default or given responders."""
```

**`research/tests/swebench/solver/test_swebench_solver.py`**, lines 3–8. Old:

```
"""End-to-end observation contract for `swebench_repair_topology` (LOCALIZE -> best-of-N REPAIR ->
emit the first applied patch) on a FIXTURE repo with deterministic responders. The record is the
observable: a SelectedPatch with the resolving diff and a RepairSummary come out the far end, and a
model failure in either model-calling phase records ProducerFailed with no SelectedPatch (the
2026-08-09 halt-on-error contract). Sprint 451 removed the retired test-selection topology and the
tests that drove only it."""
```

New:

```
"""Tests the SWE-bench repair topology's outcomes and model failures on a fixture repository."""
```

### Content assertions

- `grep -qxF '"""Tests that the SWE-bench repair topology runs with default or given responders."""' research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py`
- `grep -qxF '"""Tests the SWE-bench repair topology'"'"'s outcomes and model failures on a fixture repository."""' research/tests/swebench/solver/test_swebench_solver.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py research/tests/swebench/solver/test_swebench_solver.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py research/tests/swebench/solver/test_swebench_solver.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py research/tests/swebench/solver/test_swebench_solver.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py research/tests/swebench/solver/test_swebench_solver.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/solver/test_swebench_repair_topology_dual_mode.py research/tests/swebench/solver/test_swebench_solver.py` returns 0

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
