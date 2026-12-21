# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the localizer's suspect-file parser, its recall at k, and its records in a run."""

from example_topologies.recorded_events import recorded
from research.swebench.solver.localize import (
    full_recall_at_k,
    localizer_factory,
    parse_suspect_files,
    recall_at_k,
)
from research.swebench.solver.records import EditLocations, SuspectFiles
from substrate import Initial, Producer, Topology
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import ModelUsage


def test_parse_suspect_files_filters_to_known_and_dedupes() -> None:
    response = "src/app.py\nnonexistent.py\n- src/util.py\njust prose here\nsrc/app.py\n"
    known = {"src/app.py", "src/util.py", "src/other.py"}

    assert parse_suspect_files(response, known) == ["src/app.py", "src/util.py"]


def test_parse_suspect_files_keeps_every_path_when_none_are_known() -> None:
    assert parse_suspect_files("`src/app`\nsetup.py\nprose\n\n") == ["src/app", "setup.py"]


def test_full_recall_at_k_is_the_localization_ceiling() -> None:
    assert full_recall_at_k(("a.py", "b.py", "c.py"), {"a.py", "b.py"}) is True
    assert full_recall_at_k(("a.py", "c.py"), {"a.py", "b.py"}) is False


def test_recall_at_k_is_fractional() -> None:
    assert recall_at_k(("a.py", "c.py"), {"a.py", "b.py"}) == 0.5
    assert recall_at_k(("a.py", "b.py"), {"a.py", "b.py"}) == 1.0
    assert recall_at_k((), {"a.py"}) == 0.0


async def test_localizer_emits_suspects_and_edit_locations(tmp_path) -> None:
    files = ("src/app.py", "src/util.py")
    localizer = Producer(
        localizer_factory(
            DeterministicResponder(seed=0, menu=["src/app.py\nsrc/util.py\n"]),
            "f returns the wrong value",
            "src/app.py\nsrc/util.py\ntests/test_app.py",
            known_files={*files, "tests/test_app.py"},
        ),
        (SuspectFiles, EditLocations, ModelUsage),
        deterministic=False,
    )

    await Topology(producers=(localizer,), initial=(Initial(localizer, None),)).run(tmp_path)

    assert recorded(tmp_path, SuspectFiles) == [SuspectFiles(files=files)]
    assert recorded(tmp_path, EditLocations) == [EditLocations(targets=files)]
    assert len(recorded(tmp_path, ModelUsage)) == 1
