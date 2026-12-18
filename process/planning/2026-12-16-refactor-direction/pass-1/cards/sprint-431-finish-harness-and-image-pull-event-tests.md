---
id: 431
status: pending
phase: 1
pass_kind: docs
---

# Sprint 431 — finish the harness and image-pull event tests

## scope

Finish `research/tests/swebench/test_harness_events.py` and `research/tests/swebench/test_image_pull_events.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/swebench/test_harness_events.py`
- `research/tests/swebench/test_image_pull_events.py`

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

- `research/tests/swebench/test_harness_events.py`
- `research/tests/swebench/test_image_pull_events.py`

### Edits

**`research/tests/swebench/test_harness_events.py`**, lines 3–16. Old:

```
"""Sprint 193 (roadmap v2 S5.6): typed events on the B6 swebench-harness boundary.

`run_swebench_one` at `assay/swebench.py:397` emits `HarnessCallFired` on entry, then one
of `HarnessReportRead` / `HarnessCompleted` / `HarnessTimeout` / `HarnessError` on the
terminal branch. Same stderr-JSON pattern as Sprint 190's repo-clone events and Sprint 192's
image-pull events.

The empty-patch fast path exits before spawning the harness subprocess and is deterministic
under any environment (no Docker, no swebench install needed) — cover it here. The four
Docker-dependent branches (Timeout / ContainerCrashed / MissingReport / Completed via
`read_resolved`) fire under live Docker and land under
`tests/test_assay_swebench_harness_binding.py` when the swebench harness gate is enabled.
Source-scan pins verify the emit call sites survive future edits.
"""
```

New:

```
"""Tests the events the SWE-bench harness call writes to stderr and names in its source."""
```

**`research/tests/swebench/test_image_pull_events.py`**, lines 3–16. Old:

```
"""Sprint 192 (roadmap v2 S5.4): typed events on the B4 Docker image-pull boundary.

The runner's `_pull` helper emits canonical JSON events to stderr per vocab v0.3 § G.3:
`ImageRequested`, `ImagePulled`, `ImageMissing`. Same shape as Sprint 190's `_mother_clone`
events; prep runs before any substrate topology, so stderr is the honest emit surface.

Testing the runner's `_pull` requires the confirmatory-runner's `_run` async coroutine to
kick off; rather than construct that setup, this test uses the same emit shape at a
smaller scope — the JSON line structure the confirmatory runner writes matches the same
`{t, kind, boundary, payload}` shape as `_emit_repo_clone_event` at `swebench_suite.py`.
Substance test: verify the runner's source contains the three tag names and the
`boundary=image_pull` marker so a future refactor that renames or drops any of the three
events fails this pin.
"""
```

New:

```
"""Tests that the confirmatory runner's source names its three image-pull events."""
```

### Content assertions

- `grep -qxF '"""Tests the events the SWE-bench harness call writes to stderr and names in its source."""' research/tests/swebench/test_harness_events.py`
- `grep -qxF '"""Tests that the confirmatory runner'"'"'s source names its three image-pull events."""' research/tests/swebench/test_image_pull_events.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" research/tests/swebench/test_harness_events.py research/tests/swebench/test_image_pull_events.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/test_harness_events.py research/tests/swebench/test_image_pull_events.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/test_harness_events.py research/tests/swebench/test_image_pull_events.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/tests/swebench/test_harness_events.py research/tests/swebench/test_image_pull_events.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_harness_events.py research/tests/swebench/test_image_pull_events.py` returns 0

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
