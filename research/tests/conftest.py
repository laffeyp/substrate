# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Fixtures and collection rules for the research tests."""

from __future__ import annotations

import json
import os
import subprocess
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

import pytest


@pytest.fixture
def research_root() -> Path:
    return Path(__file__).resolve().parent.parent


@pytest.fixture
def git_repository(tmp_path: Path) -> Callable[[Mapping[str, bytes]], Path]:
    def commit(files: Mapping[str, bytes]) -> Path:
        root = tmp_path / "repository"
        for name, content in files.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        for command in (
            ["init", "-q"],
            ["add", "-A"],
            ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "base"],
        ):
            subprocess.run(["git", "-C", str(root), *command], capture_output=True, check=True)
        return root

    return commit


@pytest.fixture
def boundary_events(
    capsys: pytest.CaptureFixture[str],
) -> Callable[[str], list[dict[str, Any]]]:
    def read(boundary: str) -> list[dict[str, Any]]:
        lines = capsys.readouterr().err.splitlines()
        events = [json.loads(line) for line in lines if line.startswith("{")]
        return [event for event in events if event["boundary"] == boundary]

    return read


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    if os.environ.get("SWEBENCH_HARNESS_ENABLE") == "1":
        return
    skip = pytest.mark.skip(
        reason="SWEBENCH_HARNESS_ENABLE=1 not set — the Docker tier is opt-in "
        "(a swebench Docker run can take 10+ minutes under emulation)"
    )
    for item in items:
        if item.get_closest_marker("swebench_harness"):
            item.add_marker(skip)
