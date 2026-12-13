# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""DockerTestRunner — run an instance's tests in its container with a candidate patch applied.

Env-gated (needs Docker + the per-instance swebench eval image). On
arm64 it runs under emulation (`--platform linux/amd64`) — the path the gold smoke proved works. The
repo lives at /testbed in the image (checked out at base_commit), so a model_patch (a git diff from
base_commit) applies cleanly.

`build_regression_command` keeps the firewall: it reuses ONLY the repo's env-setup (`pip install -e
.`) and test-runner invocation (e.g. `pytest -rA`) from swebench's per-repo spec — NEVER the
eval_script's test selection (which applies `test_patch` and names the held-out
FAIL_TO_PASS/PASS_TO_PASS tests — that script IS the grade, review #67). The test FILES come from
the checkout via the proximity picker, never the PASS_TO_PASS field.
"""

from __future__ import annotations

import os
import subprocess
import tempfile
from collections.abc import Mapping
from typing import Any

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
    if "pytest" in low or "py.test" in low:
        return PATH_RUNNER
    return PATH_RUNNER


def cmd_takes_paths(test_cmd: str) -> bool:
    return runner_flavor(test_cmd) == PATH_RUNNER


def path_to_module_label(path: str) -> str:
    if not path.endswith(".py"):
        return path
    stem = path[:-3]
    if stem.endswith("/__init__"):
        stem = stem[: -len("/__init__")]
    return stem.replace("/", ".")


def build_regression_command(
    spec: Mapping[str, Any], regression_files: list[str], *, activate: str = TESTBED_ACTIVATE
) -> str:
    if not regression_files:
        return ""
    test_cmd = str(spec["test_cmd"]).strip()
    install = str(spec["install"]).strip()
    flavor = runner_flavor(test_cmd)
    if flavor == PATH_RUNNER:
        args = " ".join(regression_files)
        return (
            f"{activate} && {install} && {test_cmd} --continue-on-collection-errors {args}".strip()
        )
    labels = [path_to_module_label(p) for p in regression_files if p.endswith(".py")]
    if not labels:
        return ""
    args = " ".join(labels)
    return f"{activate} && {install} && {test_cmd} {args}".strip()


def _emit_container_event(kind: str, payload: dict[str, object]) -> None:
    import json as _json
    import sys as _sys
    import time as _time

    line = _json.dumps(
        {"t": _time.time(), "kind": kind, "boundary": "container", "payload": payload},
        sort_keys=True,
        separators=(",", ":"),
    )
    print(line, file=_sys.stderr, flush=True)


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
        import time as _time

        _started = _time.monotonic()
        _emit_container_event(
            "ContainerRequested",
            {
                "image": self.image,
                "timeout_s": self.timeout,
                "patch_bytes": len(model_patch),
            },
        )
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "patch.diff"), "w") as fh:
                fh.write(model_patch)
            for rel, content in (extra_files or {}).items():
                with open(os.path.join(d, rel), "w") as fh:
                    fh.write(content)
            apply = "" if not model_patch.strip() else "git apply -v /sol/patch.diff && "
            script = f"cd {self.testbed} && {apply}{test_command}"
            try:
                p = subprocess.run(
                    [
                        "docker",
                        "run",
                        "--rm",
                        "--platform",
                        self.platform,
                        "-v",
                        f"{d}:/sol:ro",
                        self.image,
                        "bash",
                        "-lc",
                        script,
                    ],
                    capture_output=True,
                    text=True,
                    timeout=self.timeout,
                )
            except subprocess.TimeoutExpired:
                _emit_container_event(
                    "ContainerKilled",
                    {
                        "image": self.image,
                        "wall_ms": int((_time.monotonic() - _started) * 1000),
                        "reason": "timed_out",
                    },
                )
                return (124, f"docker run timed out after {self.timeout}s")
            except OSError as exc:
                _emit_container_event(
                    "ContainerKilled",
                    {
                        "image": self.image,
                        "wall_ms": int((_time.monotonic() - _started) * 1000),
                        "reason": "docker_error",
                        "detail": str(exc)[:400],
                    },
                )
                return (125, f"docker run failed to start: {exc}")
            _emit_container_event(
                "ContainerExited",
                {
                    "image": self.image,
                    "exit_code": p.returncode,
                    "wall_ms": int((_time.monotonic() - _started) * 1000),
                },
            )
            return (p.returncode, p.stdout + p.stderr)
