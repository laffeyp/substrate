# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the events the SWE-bench harness call writes to stderr and names in its source."""

from __future__ import annotations

import importlib
import json
from pathlib import Path


def _load_events(captured: str) -> list[dict]:
    events = []
    for line in captured.splitlines():
        try:
            obj = json.loads(line)
        except ValueError:
            continue
        if isinstance(obj, dict) and obj.get("boundary") == "harness":
            events.append(obj)
    return events


def test_empty_patch_emits_call_fired_then_completed(capsys, tmp_path):
    from substrate.evaluation.assay_format import Verdict
    from research.swebench.harness import run_swebench_one

    outcome = run_swebench_one(
        instance_id="test__instance",
        model_patch="",
        dataset_name="princeton-nlp/SWE-bench_Lite",
        model_name="test-model",
        run_id="test-run",
        report_dir=tmp_path / "reports",
        timeout_seconds=60,
    )
    assert outcome.verdict is Verdict.FAIL

    captured = capsys.readouterr()
    events = _load_events(captured.err)
    kinds = [e["kind"] for e in events]
    assert kinds == ["HarnessCallFired", "HarnessCompleted"], (
        f"expected [HarnessCallFired, HarnessCompleted] on the empty-patch fast path; got {kinds}"
    )
    assert events[0]["payload"]["instance_id"] == "test__instance"
    assert events[0]["payload"]["patch_bytes"] == 0
    assert events[1]["payload"]["verdict"] == "fail"
    assert events[1]["payload"]["reason"] == ""
    assert events[1]["payload"]["wall_ms"] >= 0


def test_harness_source_contains_five_event_kinds() -> None:
    src = Path(importlib.import_module("research.swebench.harness").__file__ or "").read_text()
    for kind in (
        "HarnessCallFired",
        "HarnessReportRead",
        "HarnessCompleted",
        "HarnessTimeout",
        "HarnessError",
    ):
        assert kind in src, (
            f"expected {kind!r} event kind at the harness boundary; Sprint 193 wired all five"
        )
    assert '"harness"' in src, "expected the boundary marker `harness` in the emit helper"
