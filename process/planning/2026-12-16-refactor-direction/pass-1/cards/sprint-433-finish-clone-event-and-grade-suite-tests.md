---
id: 433
status: pending
phase: 1
pass_kind: docs
---

# Sprint 433 — finish the clone-event and solve-and-grade builder tests

## scope

Finish `research/tests/swebench/test_repo_clone_events.py` and `research/tests/swebench/test_solve_and_grade_arm_and_suite.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/swebench/test_repo_clone_events.py`
- `research/tests/swebench/test_solve_and_grade_arm_and_suite.py`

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

- `research/tests/swebench/test_repo_clone_events.py`
- `research/tests/swebench/test_solve_and_grade_arm_and_suite.py`

### Edits

**`research/tests/swebench/test_repo_clone_events.py`**, lines 3–16. Old:

```
"""Sprint 190 (roadmap v2 S5.5): `_mother_clone` emits typed events on stderr.

The B5 GitHub-clone boundary runs in the prep phase before any substrate topology starts.
Sprint 190 emits typed `RepoCloneRequested` / `RepoCloneCached` / `RepoCloned` /
`RepoCloneFailed` events to stderr as canonical JSON lines. Pins:
- Cache hit path emits `RepoCloneRequested` then `RepoCloneCached`.
- Cache miss + successful fetch emits `RepoCloneRequested` then `RepoCloned` with a
  `fetch_ms` field.
- Kind names match vocab v0.3 § G.4.
- Every event is one canonical JSON line on stderr with `boundary=repo_clone`.

Cache-miss test skipped (would require a live github fetch); cache-hit test uses a
pre-populated fake mother directory to exercise the fast path deterministically.
"""
```

New:

```
"""Tests the events the repository clone cache writes to stderr on a hit and a failed clone."""
```

**`research/tests/swebench/test_solve_and_grade_arm_and_suite.py`**, lines 3–13. Old:

```
"""Sprint 197 (roadmap v2 S6 consumer): arm + suite builders for the solve-and-grade topology.

`swebench_solve_and_grade_arm` returns an Arm whose `build(case)` produces a topology that
emits `GradeResult` on the cell's record. `swebench_solve_and_grade_suite` returns a Suite
whose oracle is `SwebenchLogProjectionOracle` — reads `GradeResult` off each cell's record
instead of running the harness externally.

Substance tests without live Docker: build a Case with a fixture payload, build an arm,
verify `arm.build(case)` returns a callable topology; verify the suite's oracle is the
projection variant; verify the arm registers the grader producer.
"""
```

New:

```
"""Tests the solve-and-grade arm and suite builders."""
```

### Content assertions

- `grep -qxF '"""Tests the events the repository clone cache writes to stderr on a hit and a failed clone."""' research/tests/swebench/test_repo_clone_events.py`
- `grep -qxF '"""Tests the solve-and-grade arm and suite builders."""' research/tests/swebench/test_solve_and_grade_arm_and_suite.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" research/tests/swebench/test_repo_clone_events.py research/tests/swebench/test_solve_and_grade_arm_and_suite.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/test_repo_clone_events.py research/tests/swebench/test_solve_and_grade_arm_and_suite.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/test_repo_clone_events.py research/tests/swebench/test_solve_and_grade_arm_and_suite.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/tests/swebench/test_repo_clone_events.py research/tests/swebench/test_solve_and_grade_arm_and_suite.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_repo_clone_events.py research/tests/swebench/test_solve_and_grade_arm_and_suite.py` returns 0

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
