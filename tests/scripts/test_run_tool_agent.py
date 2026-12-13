# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The script the tool-loop guide names builds both of its tool suites."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "run_tool_agent.py"


def script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("run_tool_agent", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_script_builds_the_whole_suite_and_the_read_only_one(tmp_path: Path) -> None:
    module = script()
    assert {"bash", "write_file", "read_file"} <= set(module._workspace_suite(tmp_path))
    read_only = set(module._read_only_suite(tmp_path))
    assert "read_file" in read_only and not read_only & {"bash", "write_file", "edit_file"}
