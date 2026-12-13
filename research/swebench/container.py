# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Container backend — a LIVE instance container an executing topology edits and runs tests in.

The faithful workspace: bring up the instance's eval image (repo at `/testbed`, deps installed),
keep it alive, and route a topology's read/edit/bash actions into it via `docker exec`. The patch is
`git diff` in-container — the same seam as the host backend, just produced inside the container. For
agents that run tests/bash while solving (where the host backend's static clone can't help them).

CONTAMINATION LOCKDOWN (reviews #69/#71): inside the eval image an agent with bash could reach the
network (`pip install` the fixed package version) or LOCAL git history (the fixing commit is a
descendant of base_commit, reachable via `git log --all` / `git show <sha>`). Guards, all at
`start()`:
  - `--network none` — no fetch, no pip-from-index.
  - strip all git remotes — no `git fetch`.
  - NEUTER LOCAL HISTORY — detach HEAD at base, delete every branch/tag ref, expire the reflog, so
    no ref reaches the fix; `git log --all` then shows only base + its ancestors (#71 NET 2).
Residual (documented, not silent): the fix's loose objects still exist until gc, so an agent that
already KNEW the exact fix SHA could `git show` it — but it has no way to learn the SHA once no ref
points to it.
"""

from __future__ import annotations

import os
import shlex
import subprocess
import tempfile

from research.swebench.solver.docker_test_runner import instance_image
from research.swebench.workspace import filter_diff


class ContainerWorkspace:
    def __init__(
        self,
        instance_id: str,
        *,
        image: str | None = None,
        testbed: str = "/testbed",
        platform: str = "linux/amd64",
        exec_timeout: int = 900,
    ) -> None:
        self.image = image or instance_image(instance_id)
        self.testbed = testbed
        self.platform = platform
        self.exec_timeout = exec_timeout
        self._cid: str | None = None

    def __enter__(self) -> ContainerWorkspace:
        self.start()
        return self

    def __exit__(self, *exc: object) -> None:
        self.stop()

    def start(self) -> None:
        p = subprocess.run(
            [
                "docker",
                "run",
                "-d",
                "--rm",
                "--network",
                "none",
                "--platform",
                self.platform,
                self.image,
                "sleep",
                "infinity",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        self._cid = p.stdout.strip()
        self.exec(
            "git remote 2>/dev/null | xargs -r -n1 git remote remove; "
            "git checkout -q --detach 2>/dev/null; "
            "git for-each-ref --format='%(refname)' | xargs -r -n1 git update-ref -d; "
            "git reflog expire --all --expire=now 2>/dev/null || true"
        )

    def exec(self, command: str) -> tuple[int, str]:
        if self._cid is None:
            raise RuntimeError("ContainerWorkspace not started")
        script = f"cd {self.testbed} && {command}"
        try:
            p = subprocess.run(
                ["docker", "exec", self._cid, "bash", "-lc", script],
                capture_output=True,
                text=True,
                timeout=self.exec_timeout,
            )
        except subprocess.TimeoutExpired:
            return (124, f"exec timed out after {self.exec_timeout}s")
        return (p.returncode, p.stdout + p.stderr)

    def read_file(self, relpath: str) -> str:
        rc, out = self.exec(f"cat {shlex.quote(relpath)}")
        return out if rc == 0 else ""

    def write_file(self, relpath: str, content: str) -> None:
        if self._cid is None:
            raise RuntimeError("ContainerWorkspace not started")
        with tempfile.TemporaryDirectory() as d:
            host = os.path.join(d, "f")
            with open(host, "w", encoding="utf-8") as fh:
                fh.write(content)
            self.exec(f'mkdir -p "$(dirname {shlex.quote(relpath)})"')
            subprocess.run(
                ["docker", "cp", host, f"{self._cid}:{self.testbed}/{relpath}"],
                capture_output=True,
                check=False,
            )

    def diff(self, *, drop_files: frozenset[str] = frozenset()) -> str:
        _, out = self.exec("git add -A && git diff --cached HEAD")
        return filter_diff(out, drop_files=drop_files)

    def stop(self) -> None:
        if self._cid is not None:
            subprocess.run(["docker", "rm", "-f", self._cid], capture_output=True, check=False)
            self._cid = None


__all__ = ["ContainerWorkspace"]
