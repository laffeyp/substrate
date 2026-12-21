# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the helpers the SWE-bench modules share."""

from research.swebench.utils import BoundaryEvents, added_files, instance_id_of, touched_files

_DIFF = "--- a/src/old.py\n+++ b/src/new.py\n--- /dev/null\n+++ b/src/added.py\n"


def test_an_event_names_its_boundary_and_its_subject(boundary_events):
    BoundaryEvents("container", image="i:1").write("ContainerRequested", timeout_s=60)

    (event,) = boundary_events("container")
    assert event["kind"] == "ContainerRequested"
    assert event["payload"] == {"image": "i:1", "timeout_s": 60}
    assert event["t"] > 0


def test_a_timed_event_says_how_long_its_subject_has_taken(boundary_events):
    BoundaryEvents("container", image="i:1").write_timed("ContainerExited", exit_code=0)

    (event,) = boundary_events("container")
    assert event["payload"].pop("wall_ms") >= 0
    assert event["payload"] == {"image": "i:1", "exit_code": 0}


def test_the_added_files_are_those_after_the_change():
    assert added_files(_DIFF) == {"src/new.py", "src/added.py"}


def test_the_touched_files_are_those_before_and_after_the_change():
    assert touched_files(_DIFF) == {"src/old.py", "src/new.py", "src/added.py"}


def test_a_deleted_file_is_touched_and_not_added():
    diff = "--- a/src/gone.py\n+++ b/dev/null\n"

    assert added_files(diff) == set()
    assert touched_files(diff) == {"src/gone.py"}


def test_an_instance_is_known_by_its_row_or_by_its_id():
    assert instance_id_of({"instance_id": "pallets__flask-4045"}) == "pallets__flask-4045"
    assert instance_id_of("pallets__flask-4045") == "pallets__flask-4045"
