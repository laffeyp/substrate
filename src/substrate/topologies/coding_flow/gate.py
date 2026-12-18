# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The coding flow's gate: run a candidate's files through the gate command in a sandbox."""

from __future__ import annotations

import os
import re
import subprocess
import sys
import sysconfig
import tempfile
from collections.abc import Mapping
from pathlib import Path

from msgspec import Struct

from substrate.tools.shell_tool import kill_process_group

_FENCE = re.compile(r"```[A-Za-z0-9_+.-]*[ \t]*\r?\n(?P<body>.*?)\r?\n```", re.DOTALL)
_PATH = re.compile(r"^\s*(?:#|//|<!--|;|--)?\s*path:\s*(?P<path>[\w./-]+)", re.IGNORECASE)
_TIMING = re.compile(r"\bin \d+\.\d+s\b")


class GateResult(Struct, frozen=True):
    passed: bool
    returncode: int
    summary: str


def parse_artifacts(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    pos = 0
    for m in _FENCE.finditer(text):
        body = m.group("body")
        path: str | None = None
        for line in reversed(text[pos : m.start()].rstrip().splitlines()[-2:]):
            header = _PATH.match(line)
            if header:
                path = header.group("path")
                break
        lines = body.splitlines()
        if path is None and lines and (inner := _PATH.match(lines[0])):
            path = inner.group("path")
            body = "\n".join(lines[1:]).lstrip("\n")
        if path:
            out[path] = body
        pos = m.end()
    return out


_CONFIG_DENY = frozenset(
    {
        "conftest.py",
        "pytest.ini",
        ".pytest.ini",
        "tox.ini",
        "setup.cfg",
        "setup.py",
        "pyproject.toml",
        "ruff.toml",
        ".ruff.toml",
        "mypy.ini",
        ".mypy.ini",
        "pytest_plugins.py",
    }
)


def sanitize_candidate_artifacts(artifacts: dict[str, str]) -> dict[str, str]:
    safe: dict[str, str] = {}
    for path, content in artifacts.items():
        base = Path(path).name.lower()
        if (
            base in _CONFIG_DENY
            or (base.startswith("test_") and base.endswith(".py"))
            or base.endswith("_test.py")
        ):
            continue
        safe[path] = content
    return safe


def _normalize(output: str, sandbox: Path) -> str:
    cleaned = output.replace(str(sandbox), "<sandbox>").replace(str(sandbox.resolve()), "<sandbox>")
    cleaned = _TIMING.sub("in <t>s", cleaned)
    cleaned = cleaned.strip()
    return (
        cleaned if len(cleaned) <= 4000 else cleaned[:2000] + "\n…[truncated]…\n" + cleaned[-2000:]
    )


def gate_environment(environment: Mapping[str, str] | None = None) -> dict[str, str]:
    env = dict(os.environ if environment is None else environment)
    first = [sysconfig.get_path("scripts"), str(Path(sys.executable).parent)]
    env["PATH"] = os.pathsep.join([*dict.fromkeys(first), env.get("PATH", "")])
    return env


def run_gate(
    artifacts: dict[str, str],
    gate: str,
    *,
    timeout: float = 60.0,
    environment: Mapping[str, str] | None = None,
) -> GateResult:
    if not artifacts:
        return GateResult(
            passed=False, returncode=-1, summary="no artifacts: the candidate wrote no files"
        )
    with tempfile.TemporaryDirectory(prefix="coding_flow_") as d:
        sandbox = Path(d)
        for rel, content in artifacts.items():
            target = (sandbox / rel).resolve()
            try:
                target.relative_to(sandbox.resolve())
            except ValueError:
                return GateResult(
                    passed=False,
                    returncode=-1,
                    summary=f"candidate wrote a path outside the sandbox: {rel!r}",
                )
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content)
        proc = subprocess.Popen(  # noqa: S602 — the gate is a shell command line by design
            gate,
            shell=True,
            cwd=sandbox,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=gate_environment(environment),
            start_new_session=True,
        )
        try:
            out, err = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            kill_process_group(proc)
            proc.communicate()
            return GateResult(
                passed=False, returncode=-1, summary=f"gate timed out after {timeout:g}s"
            )
        if proc.returncode == 127:
            return GateResult(
                passed=False,
                returncode=127,
                summary="gate tool not installed in this environment: "
                + _normalize(out + err, sandbox),
            )
        return GateResult(
            passed=proc.returncode == 0,
            returncode=proc.returncode,
            summary=_normalize(out + err, sandbox),
        )
