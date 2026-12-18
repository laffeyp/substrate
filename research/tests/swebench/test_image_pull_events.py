# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the confirmatory runner's source names its three image-pull events."""

from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture
def runner(research_root: Path) -> Path:
    return research_root / "scripts" / "assay_swebench_confirmatory.py"


def test_runner_emits_three_image_pull_event_kinds(runner: Path) -> None:
    src = runner.read_text()
    for kind in ("ImageRequested", "ImagePulled", "ImageMissing"):
        assert kind in src, (
            f"expected {kind!r} event kind at the image-pull boundary in {runner}; "
            "Sprint 192 wired all three. A refactor that drops any of the three trips this."
        )
    assert '"image_pull"' in src, (
        f"expected the boundary marker `image_pull` in the runner's emit; got no match in {runner}"
    )


def test_runner_emits_wall_ms_on_pull_events(runner: Path) -> None:
    src = runner.read_text()
    assert "wall_ms" in src
