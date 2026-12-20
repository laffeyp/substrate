---
id: 167
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 167 — the gate of the coding flow names its steps

## scope

In `example_topologies/coding_flow/gate.py`, `run_gate` refuses, writes the files and runs the gate in named steps, and `parse_artifacts` and `sanitize_candidate_artifacts` each ask one question of a block or of a file name. Every result and every text stays.

## prerequisites

- 162 (moves the folder)
- 065, 066 (`kill_process_group`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `example_topologies/coding_flow/gate.py`, as card 162 leaves it
- `src/substrate_tools/shell_tool.py`, `kill_process_group`
- `tests/example_topologies/coding_flow/test_coding_flow.py`, `test_coding_gate_kills_its_group.py` and `test_coding_gate_python_home.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `GateResult`, `parse_artifacts`, `sanitize_candidate_artifacts`, `gate_environment` and `run_gate` keep their names, parameters and defaults.
- Every `GateResult` is the same: its exit code, -1 where no gate ran to its end, and its summary.
- A gate that runs too long is killed with its whole process group.

## artifact contract

### Files created

- none

### Files modified

- `example_topologies/coding_flow/gate.py`

### Edits

The whole file. New:

```python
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
        outside = _first_path_outside(sandbox, artifacts)
        if outside is not None:
            return _failed(f"candidate wrote a path outside the sandbox: {outside!r}")
        _write(artifacts, sandbox)
        return _result_of(gate, sandbox, timeout=timeout, environment=gate_environment(environment))


def _failed(summary: str) -> GateResult:
    return GateResult(passed=False, returncode=_NO_EXIT_CODE, summary=summary)


def _first_path_outside(sandbox: Path, artifacts: dict[str, str]) -> str | None:
    inside = sandbox.resolve()
    return next((p for p in artifacts if not (inside / p).resolve().is_relative_to(inside)), None)


def _write(artifacts: dict[str, str], sandbox: Path) -> None:
    for path, content in artifacts.items():
        target = sandbox / path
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
    cleaned = _TIMING.sub("in <t>s", unplaced).strip()
    if len(cleaned) <= _SUMMARY_CHARS:
        return cleaned
    half = _SUMMARY_CHARS // 2
    return f"{cleaned[:half]}\n…[truncated]…\n{cleaned[-half:]}"
```

The format:

```
uv run --locked --extra dev --python 3.12 ruff format example_topologies/coding_flow/gate.py
```

### Content assertions

- `sh -c 'test "$(grep -c "GateResult(" example_topologies/coding_flow/gate.py)" -eq 3'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check example_topologies/coding_flow/gate.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check example_topologies/coding_flow/gate.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel" tests/example_topologies/coding_flow tests/example_topologies/code_evolution tests/test_structure.py research/tests/assay/test_assay_coding.py research/tests/assay/test_coding_problems.py` returns 0

## observation contract

The tests run real gates on real files: one that passes, one that fails, one that is missing, one that leaves the sandbox and one that runs too long.

## rules

- 7: -1, 127 and 4000 have names in the module they configure.
- 14: `run_gate` names its steps, and a refusal returns first. It was one function of 55 lines.
- 19: the one error caught is the time limit, where the group is killed.

## done criteria

Each refusal of the gate is one line.

## notes

A path outside the sandbox is now found before any file is written. The files that came before it went into the sandbox, which is deleted, so nothing that can be seen changes.

`example_topologies/coding_flow/task.py` was read and does not change. It holds one Struct, four texts and the task they make.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
