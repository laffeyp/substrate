---
id: 422
status: pending
phase: 1
pass_kind: docs
---

# Sprint 422 — finish the Docker test-runner tests

## scope

Finish `research/tests/swebench/solver/test_container_events.py` and `research/tests/swebench/solver/test_swebench_select_docker.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/swebench/solver/test_container_events.py`
- `research/tests/swebench/solver/test_swebench_select_docker.py`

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

- `research/tests/swebench/solver/test_container_events.py`
- `research/tests/swebench/solver/test_swebench_select_docker.py`

### Edits

**`research/tests/swebench/solver/test_container_events.py`**, lines 3–12. Old:

```
"""Sprint 194 (roadmap v2 S5.3): typed events on the B3 Docker container-lifecycle boundary.

`DockerTestRunner.run` emits `ContainerRequested` on entry, then one of `ContainerExited`
(normal termination — carries `exit_code`) or `ContainerKilled` (timeout / start-failure)
on the terminal branch. Same stderr-JSON pattern as Sprint 190's repo-clone events.

Substance tests without live Docker: monkeypatch `subprocess.run` to simulate the timeout
+ OSError + normal-exit paths. Source-scan pin catches the three event kinds surviving a
future edit.
"""
```

New:

```
"""Tests the container events DockerTestRunner writes on exit, timeout and start failure."""
```

**`research/tests/swebench/solver/test_swebench_select_docker.py`**, lines 3–5. Old:

```
"""Unit tests for the non-Docker parts of select_docker (the image name + the firewall-keeping
regression command). The real DockerTestRunner.run is verified by scripts/docker_runner_smoke.py
against a live image."""
```

New:

```
"""Tests the Docker test runner's image names and regression commands, without Docker."""
```

### Content assertions

- `grep -qxF '"""Tests the container events DockerTestRunner writes on exit, timeout and start failure."""' research/tests/swebench/solver/test_container_events.py`
- `grep -qxF '"""Tests the Docker test runner'"'"'s image names and regression commands, without Docker."""' research/tests/swebench/solver/test_swebench_select_docker.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" research/tests/swebench/solver/test_container_events.py research/tests/swebench/solver/test_swebench_select_docker.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/solver/test_container_events.py research/tests/swebench/solver/test_swebench_select_docker.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/solver/test_container_events.py research/tests/swebench/solver/test_swebench_select_docker.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/tests/swebench/solver/test_container_events.py research/tests/swebench/solver/test_swebench_select_docker.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/solver/test_container_events.py research/tests/swebench/solver/test_swebench_select_docker.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

The old docstring of `test_swebench_select_docker.py` names `scripts/docker_runner_smoke.py`, which is now `scripts/_deprecated/docker_runner_smoke.py`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
