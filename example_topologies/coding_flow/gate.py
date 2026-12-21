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

from substrate_tools.shell_tool import kill_process_group

_FENCE = re.compile(r"```[A-Za-z0-9_+.-]*[ \t]*\r?\n(?P<body>.*?)\r?\n```", re.DOTALL)
_PATH = re.compile(r"^\s*(?:#|//|<!--|;|--)?\s*path:\s*(?P<path>[\w./-]+)", re.IGNORECASE)
_TIMING = re.compile(r"\bin \d+\.\d+s\b")
_COLOR = re.compile(r"\x1b\[[0-9;]*m")
_COMMAND_NOT_FOUND = 127
_NO_EXIT_CODE = -1
_SUMMARY_CHARS = 4000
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


class GateResult(Struct, frozen=True):
    passed: bool
    returncode: int
    summary: str


def parse_artifacts(text: str) -> dict[str, str]:
    artifacts: dict[str, str] = {}
    end_of_last = 0
    for fence in _FENCE.finditer(text):
        path, content = _named_block(text[end_of_last : fence.start()], fence.group("body"))
        if path is not None:
            artifacts[path] = content
        end_of_last = fence.end()
    return artifacts


def _named_block(before: str, body: str) -> tuple[str | None, str]:
    for line in reversed(before.rstrip().splitlines()[-2:]):
        if header := _PATH.match(line):
            return header.group("path"), body
    lines = body.splitlines()
    if lines and (header := _PATH.match(lines[0])):
        return header.group("path"), "\n".join(lines[1:]).lstrip("\n")
    return None, body


def sanitize_candidate_artifacts(artifacts: dict[str, str]) -> dict[str, str]:
    return {
        path: content
        for path, content in artifacts.items()
        if not _could_steer_the_gate(Path(path).name.lower())
    }


def _could_steer_the_gate(name: str) -> bool:
    is_test = name.endswith("_test.py") or (name.startswith("test_") and name.endswith(".py"))
    return is_test or name in _CONFIG_DENY


def gate_environment(environment: Mapping[str, str] | None = None) -> dict[str, str]:
    env = dict(os.environ if environment is None else environment)
    first = [sysconfig.get_path("scripts"), str(Path(sys.executable).parent)]
    env["PATH"] = os.pathsep.join([*dict.fromkeys(first), env.get("PATH", "")])
    env["NO_COLOR"] = "1"
    env.pop("FORCE_COLOR", None)
    env.pop("CLICOLOR_FORCE", None)
    return env


def run_gate(
    artifacts: dict[str, str],
    gate: str,
    *,
    timeout: float = 60.0,
    environment: Mapping[str, str] | None = None,
) -> GateResult:
    if not artifacts:
        return _failed("no artifacts: the candidate wrote no files")
    with tempfile.TemporaryDirectory(prefix="coding_flow_") as folder:
        sandbox = Path(folder)
        for path, content in artifacts.items():
            target = (sandbox / path).resolve()
            if not target.is_relative_to(sandbox.resolve()):
                return _failed(f"candidate wrote a path outside the sandbox: {path!r}")
            _write(target, content)
        return _result_of(gate, sandbox, timeout=timeout, environment=gate_environment(environment))


def _failed(summary: str) -> GateResult:
    return GateResult(passed=False, returncode=_NO_EXIT_CODE, summary=summary)


def _write(target: Path, content: str) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content)


def _result_of(
    gate: str, sandbox: Path, *, timeout: float, environment: dict[str, str]
) -> GateResult:
    process = subprocess.Popen(  # noqa: S602 — the gate is a shell command line by design
        gate,
        shell=True,
        cwd=sandbox,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=environment,
        start_new_session=True,
    )
    try:
        output, errors = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        kill_process_group(process)
        process.communicate()
        return _failed(f"gate timed out after {timeout:g}s")
    summary = _normalize(output + errors, sandbox)
    if process.returncode == _COMMAND_NOT_FOUND:
        summary = f"gate tool not installed in this environment: {summary}"
    return GateResult(
        passed=process.returncode == 0, returncode=process.returncode, summary=summary
    )


def _normalize(output: str, sandbox: Path) -> str:
    unplaced = output.replace(str(sandbox), "<sandbox>").replace(
        str(sandbox.resolve()), "<sandbox>"
    )
    cleaned = _COLOR.sub("", _TIMING.sub("in <t>s", unplaced)).strip()
    if len(cleaned) <= _SUMMARY_CHARS:
        return cleaned
    half = _SUMMARY_CHARS // 2
    return f"{cleaned[:half]}\n…[truncated]…\n{cleaned[-half:]}"
