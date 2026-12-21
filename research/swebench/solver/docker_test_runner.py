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
