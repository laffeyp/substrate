# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the line a smoke run prints of a cell, for each state its record can be in."""

from __future__ import annotations

import json

from research.scripts.smoke_shim_under_load import cell_line

STARTED = {"kind": "substrate.RunStarted", "t": 1000.0}
PATCH = {"kind": "SelectedPatch", "t": 1000.5}
FINALISED = {"kind": "substrate.RunFinalised", "t": 1002.0}


def _line(root, *events):
    (root / "events-000001.jsonl").write_text("".join(json.dumps(e) + "\n" for e in events))
    return cell_line({"case_id": "c1", "verdict": "pass", "root": str(root)})


def test_a_cell_is_told_by_its_events_and_the_time_of_its_run(tmp_path):
    line = _line(tmp_path, STARTED, PATCH, FINALISED)

    assert line == "  c1 verdict=      pass selected=1 usage=0 wall=2000ms"


def test_a_segment_without_the_start_of_the_run_has_no_time(tmp_path):
    line = _line(tmp_path, PATCH, FINALISED)

    assert line == "  c1 verdict=      pass selected=1 usage=0 wall=0ms"


def test_an_empty_segment_is_told_as_a_cell_without_events(tmp_path):
    assert _line(tmp_path) == "  c1 verdict=      pass selected=0 usage=0 wall=0ms"


def test_a_folder_without_a_segment_is_told_so(tmp_path):
    assert cell_line({"case_id": "c1", "root": str(tmp_path)}) == (
        f"  c1: no segments in {tmp_path}"
    )


def test_a_record_that_is_gone_is_told_so(tmp_path):
    assert cell_line({"case_id": "c1", "root": str(tmp_path / "gone")}) == "  c1: root absent"
