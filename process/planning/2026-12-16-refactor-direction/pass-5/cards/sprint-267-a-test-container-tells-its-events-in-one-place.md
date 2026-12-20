---
id: 267
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 267 — a test container tells its events in one place

## scope

`DockerTestRunner` writes its events through `BoundaryEvents`, and its command is built by a function of its own. The private writer of events goes. The tests read what the runner writes, not its source.

## prerequisites

- 262 (writes the fixture `boundary_events`)
- 263 (writes `BoundaryEvents`)

## context_files

- `../standards/python-form.md`, rules 12, 14 and 21
- `../sdd-kit-3/AGENTS.md`
- `research/swebench/utils.py`
- `research/swebench/solver/docker_test_runner.py`
- `research/tests/swebench/solver/test_container_events.py`, `research/tests/swebench/solver/test_swebench_select_docker.py`

## signal contract

### Emits

- none — behavior-preserving. The three events of the stderr log, `ContainerRequested`, `ContainerExited` and `ContainerKilled`, keep their fields.

### Consumes

- the files under `context_files`

### Invariants

- `DockerTestRunner` takes `image`, `testbed`, `platform` and `timeout`, and `run` takes `model_patch`, `test_command` and `extra_files`, as today. A run past its limit gives 124, and one that cannot start 125.
- The command given to `docker` is the same.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/solver/docker_test_runner.py`
- `research/tests/swebench/solver/test_container_events.py`
- `research/tests/swebench/solver/test_swebench_select_docker.py`, the name of one test

### Edits

1. **`research/swebench/solver/docker_test_runner.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs an instance's tests in its SWE-bench container with a candidate patch applied."""

from __future__ import annotations

import subprocess
import tempfile
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from research.swebench.utils import BoundaryEvents

TESTBED_ACTIVATE = "source /opt/miniconda3/bin/activate && conda activate testbed"


def instance_image(instance_id: str, *, namespace: str = "swebench", arch: str = "x86_64") -> str:
    key = instance_id.replace("__", "_1776_")
    return f"{namespace}/sweb.eval.{arch}.{key}:latest"


def repo_test_spec(repo: str, version: str) -> Mapping[str, Any]:
    from swebench.harness.constants import MAP_REPO_VERSION_TO_SPECS

    return MAP_REPO_VERSION_TO_SPECS[repo][version]  # type: ignore[no-any-return]


PATH_RUNNER = "path"
MODULE_LABEL_RUNNER = "module_label"


def runner_flavor(test_cmd: str) -> str:
    low = test_cmd.lower()
    if "runtests.py" in low or "python -m unittest" in low or "unittest" in low.split():
        return MODULE_LABEL_RUNNER
    return PATH_RUNNER


def cmd_takes_paths(test_cmd: str) -> bool:
    return runner_flavor(test_cmd) == PATH_RUNNER


def path_to_module_label(path: str) -> str:
    if not path.endswith(".py"):
        return path
    return path.removesuffix(".py").removesuffix("/__init__").replace("/", ".")


def build_regression_command(
    spec: Mapping[str, Any], regression_files: list[str], *, activate: str = TESTBED_ACTIVATE
) -> str:
    if not regression_files:
        return ""
    test_cmd = str(spec["test_cmd"]).strip()
    if cmd_takes_paths(test_cmd):
        tests = regression_files
        test_cmd = f"{test_cmd} --continue-on-collection-errors"
    else:
        tests = [path_to_module_label(path) for path in regression_files if path.endswith(".py")]
    if not tests:
        return ""
    return f"{activate} && {str(spec['install']).strip()} && {test_cmd} {' '.join(tests)}"


class DockerTestRunner:
    def __init__(
        self,
        image: str,
        *,
        testbed: str = "/testbed",
        platform: str = "linux/amd64",
        timeout: int = 900,
    ) -> None:
        self.image = image
        self.testbed = testbed
        self.platform = platform
        self.timeout = timeout

    def run(
        self, model_patch: str, test_command: str, extra_files: dict[str, str] | None = None
    ) -> tuple[int, str]:
        events = BoundaryEvents("container", image=self.image)
        events.write("ContainerRequested", timeout_s=self.timeout, patch_bytes=len(model_patch))
        with tempfile.TemporaryDirectory() as folder:
            for name, content in {"patch.diff": model_patch, **(extra_files or {})}.items():
                (Path(folder) / name).write_text(content)
            apply = "git apply -v /sol/patch.diff && " if model_patch.strip() else ""
            try:
                finished = subprocess.run(
                    self._command(folder, f"{apply}{test_command}"),
                    capture_output=True,
                    text=True,
                    timeout=self.timeout,
                )
            except subprocess.TimeoutExpired:
                events.write_timed("ContainerKilled", reason="timed_out")
                return (124, f"docker run timed out after {self.timeout}s")
            except OSError as error:
                events.write_timed(
                    "ContainerKilled", reason="docker_error", detail=str(error)[:400]
                )
                return (125, f"docker run failed to start: {error}")
        events.write_timed("ContainerExited", exit_code=finished.returncode)
        return (finished.returncode, finished.stdout + finished.stderr)

    def _command(self, solution: str, script: str) -> list[str]:
        return [
            "docker",
            "run",
            "--rm",
            "--platform",
            self.platform,
            "-v",
            f"{solution}:/sol:ro",
            self.image,
            "bash",
            "-lc",
            f"cd {self.testbed} && {script}",
        ]
```

2. **`research/tests/swebench/solver/test_container_events.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the container events DockerTestRunner writes on exit, timeout and start failure."""

from __future__ import annotations

import subprocess

from research.swebench.solver.docker_test_runner import DockerTestRunner


def _docker_raises(monkeypatch, error):
    def raises(*_arguments, **_options):
        raise error

    monkeypatch.setattr(subprocess, "run", raises)


def test_normal_exit_emits_requested_and_exited(monkeypatch, boundary_events):
    commands = []

    def docker(command, **_options):
        commands.append(command)
        return subprocess.CompletedProcess(command, 0, "test ok", "")

    monkeypatch.setattr(subprocess, "run", docker)

    assert DockerTestRunner("test:img", timeout=60).run("", "pytest -q") == (0, "test ok")

    requested, exited = boundary_events("container")
    assert [requested["kind"], exited["kind"]] == ["ContainerRequested", "ContainerExited"]
    assert requested["payload"] == {"image": "test:img", "patch_bytes": 0, "timeout_s": 60}
    assert exited["payload"]["exit_code"] == 0
    assert exited["payload"]["wall_ms"] >= 0
    assert commands[0][:5] == ["docker", "run", "--rm", "--platform", "linux/amd64"]
    assert commands[0][-4:] == ["test:img", "bash", "-lc", "cd /testbed && pytest -q"]


def test_a_patch_is_applied_before_the_tests(monkeypatch):
    commands = []

    def docker(command, **_options):
        commands.append(command)
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(subprocess, "run", docker)

    DockerTestRunner("test:img").run("diff --git a/x b/x\n", "pytest -q")

    assert commands[0][-1] == "cd /testbed && git apply -v /sol/patch.diff && pytest -q"


def test_timeout_emits_requested_and_killed(monkeypatch, boundary_events):
    _docker_raises(monkeypatch, subprocess.TimeoutExpired(cmd="docker run ...", timeout=1))

    returncode, output = DockerTestRunner("test:img", timeout=1).run("", "pytest -q")

    assert (returncode, output) == (124, "docker run timed out after 1s")
    requested, killed = boundary_events("container")
    assert [requested["kind"], killed["kind"]] == ["ContainerRequested", "ContainerKilled"]
    assert killed["payload"]["reason"] == "timed_out"


def test_start_failure_emits_requested_and_killed_docker_error(monkeypatch, boundary_events):
    _docker_raises(monkeypatch, OSError("docker daemon not reachable"))

    returncode, _output = DockerTestRunner("test:img", timeout=60).run("", "pytest -q")

    assert returncode == 125
    requested, killed = boundary_events("container")
    assert [requested["kind"], killed["kind"]] == ["ContainerRequested", "ContainerKilled"]
    assert killed["payload"]["reason"] == "docker_error"
    assert "docker daemon" in killed["payload"]["detail"]
```

3. **`research/tests/swebench/solver/test_swebench_select_docker.py`**. Old:

```python
def test_build_regression_command_django_uses_module_labels_post_F5():
```

New:

```python
def test_build_regression_command_django_uses_module_labels():
```

### Content assertions

- `sh -c '! grep -nE "_emit_container_event|^ +import " research/swebench/solver/docker_test_runner.py'`
- The one import inside a function is that of the optional extra: `sh -c 'test "$(grep -cE "^ +from " research/swebench/solver/docker_test_runner.py)" -eq 1'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/solver/docker_test_runner.py research/tests/swebench/solver` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/solver/docker_test_runner.py research/tests/swebench/solver` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/swebench/solver/docker_test_runner.py research/tests/swebench/solver/test_container_events.py research/tests/swebench/solver/test_swebench_select_docker.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench` returns 0

## observation contract

The tests run the runner with a stand-in for the `docker` program and read the events it writes to stderr.

## rules

- 12: `BoundaryEvents` replaces one of three writers of the same line. The regression command is put together once for both kinds of runner.
- 14: the run, and the command it runs, are two functions.
- 21: `test_select_docker_source_contains_three_event_kinds` looked for the three kinds in the source. The other tests read each of the three from stderr, with the boundary, so its assertions stand there.

## done criteria

The runner holds no writer of events of its own.

## notes

`PLC0415` is left out of the isolated check: `repo_test_spec` imports `swebench`, an optional extra, inside the function (rule 9). Card 289 names the file with that reason.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its tests, one concept.
