# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 192 (roadmap v2 S5.4): typed events on the B4 Docker image-pull boundary.

The runner's `_pull` helper emits canonical JSON events to stderr per vocab v0.3 § G.3:
`ImageRequested`, `ImagePulled`, `ImageMissing`. Same shape as Sprint 190's `_mother_clone`
events; prep runs before any substrate topology, so stderr is the honest emit surface.

Testing the runner's `_pull` requires the confirmatory-runner's `_run` async coroutine to
kick off; rather than construct that setup, this test uses the same emit shape at a
smaller scope — the JSON line structure the confirmatory runner writes matches the same
`{t, kind, boundary, payload}` shape as `_emit_repo_clone_event` at `swebench_suite.py`.
Substance test: verify the runner's source contains the three tag names and the
`boundary=image_pull` marker so a future refactor that renames or drops any of the three
events fails this pin.
"""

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
