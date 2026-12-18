---
id: 430
status: pending
phase: 1
pass_kind: docs
---

# Sprint 430 — finish the container-quoting and grade-producer tests

## scope

Finish `research/tests/swebench/test_container_workspace_quoting.py` and `research/tests/swebench/test_grade_producer.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/swebench/test_container_workspace_quoting.py`
- `research/tests/swebench/test_grade_producer.py`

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

- `research/tests/swebench/test_container_workspace_quoting.py`
- `research/tests/swebench/test_grade_producer.py`

### Edits

**`research/tests/swebench/test_container_workspace_quoting.py`**, lines 3–9. Old:

```
"""`ContainerWorkspace.read_file` / `write_file` quote the model-chosen path before it reaches a
shell.

No Docker: `subprocess.run` is replaced so `docker exec <cid> bash -lc <script>` runs the script
under a real local `bash -c`, and `docker cp <src> <cid>:<dst>` copies on the host. The testbed is a
temp directory, so a path that escapes quoting would run as shell and leave a file behind.
"""
```

New:

```
"""Tests that ContainerWorkspace quotes the paths it reads and writes before a shell sees them."""
```

**`research/tests/swebench/test_grade_producer.py`**, lines 3–10. Old:

```
"""Sprint 195 (roadmap v2 S6 part 1 of 2): `grade_producer_factory` wraps
`run_swebench_one` as a Substrate producer emitting `GradeResult` on the record.

The empty-patch fast path exits `run_swebench_one` with `Verdict.FAIL` before any
subprocess spawns — deterministic under any environment. This test verifies the producer
yields a single `GradeResult` with the mapped wire strings when given an empty patch;
Sprint 196's consumer sprint verifies the wire-into-a-topology shape.
"""
```

New:

```
"""Tests the grade producer that turns a harness outcome into one GradeResult."""
```

### Content assertions

- `grep -qxF '"""Tests that ContainerWorkspace quotes the paths it reads and writes before a shell sees them."""' research/tests/swebench/test_container_workspace_quoting.py`
- `grep -qxF '"""Tests the grade producer that turns a harness outcome into one GradeResult."""' research/tests/swebench/test_grade_producer.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" research/tests/swebench/test_container_workspace_quoting.py research/tests/swebench/test_grade_producer.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/test_container_workspace_quoting.py research/tests/swebench/test_grade_producer.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/test_container_workspace_quoting.py research/tests/swebench/test_grade_producer.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/tests/swebench/test_container_workspace_quoting.py research/tests/swebench/test_grade_producer.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_container_workspace_quoting.py research/tests/swebench/test_grade_producer.py` returns 0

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
