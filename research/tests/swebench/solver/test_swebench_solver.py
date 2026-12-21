# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the SWE-bench repair topology's outcomes and model failures on a fixture repository."""

from pathlib import Path

import pytest

from example_topologies.recorded_events import recorded
from research.swebench.solver.assemble import SwebenchRepair
from research.swebench.solver.firewall import FirewallViolationError
from research.swebench.solver.records import (
    Candidate,
    RepairOutcome,
    RepairSummary,
    SelectedPatch,
    SuspectFiles,
)
from substrate import read_record
from substrate.event.kinds import PRODUCER_FAILED
from tests.support.model_call_stubs import Raises, Remembers, Says

_FIX = "# path: m.py\n<<<<<<< SEARCH\n    return x\n=======\n    return x + 1\n>>>>>>> REPLACE\n"
_BAD = "# path: m.py\n<<<<<<< SEARCH\nNOPE NOT IN FILE\n=======\nx\n>>>>>>> REPLACE\n"


class _Model:
    def __init__(self, located, drafted):
        self._located = located
        self._drafted = drafted

    async def respond(self, request):
        is_localizing = "suspect file" in request.prompt
        return await (self._located if is_localizing else self._drafted).respond(request)


@pytest.fixture
def checkout(git_repository) -> Path:
    return git_repository({"m.py": b"def f(x):\n    return x\n", "README.md": b"a fixture\n"})


async def _repair(checkout: Path, root: Path, model=None, **options) -> Path:
    repair = SwebenchRepair(
        responders=None if model is None else [model, model],
        base_checkout=str(checkout),
        issue="make f(x) return x + 1",
        repo_skeleton="m.py\nREADME.md",
        known_files={"m.py", "README.md"},
        n=2,
        max_rounds=1,
        **options,
    )
    await repair.run(root)
    return root


def _failures(record: Path) -> list[str]:
    return [
        frame["payload"]["producer"]["kind"]
        for frame in read_record(record)
        if frame["kind"] == PRODUCER_FAILED
    ]


async def test_an_edit_that_applies_is_selected(tmp_path, checkout):
    record = await _repair(checkout, tmp_path / "run", _Model(Says("m.py\n"), Says(_FIX)))

    (selected,) = recorded(record, SelectedPatch)
    (summary,) = recorded(record, RepairSummary)
    assert "+    return x + 1" in selected.model_patch
    assert summary.outcome is RepairOutcome.SELECTED
    assert summary.selected_slot == selected.slot
    assert summary.applied >= 1
    assert summary.localized == 1


async def test_an_edit_that_does_not_apply_selects_nothing(tmp_path, checkout):
    record = await _repair(checkout, tmp_path / "run", _Model(Says("m.py\n"), Says(_BAD)))

    assert recorded(record, RepairSummary) == [
        RepairSummary(
            outcome=RepairOutcome.NO_APPLICABLE_EDIT,
            localized=1,
            drafted=2,
            applied=0,
            selected_slot=-1,
        )
    ]
    assert recorded(record, SelectedPatch) == []


async def test_no_suspect_file_is_an_outcome_of_its_own(tmp_path, checkout):
    model = _Model(Says("no idea which file\n"), Says(_BAD))

    record = await _repair(checkout, tmp_path / "run", model)

    (summary,) = recorded(record, RepairSummary)
    assert summary.outcome is RepairOutcome.NO_LOCALIZATION
    assert summary.localized == 0


async def test_without_responders_the_repair_runs_on_stand_ins(tmp_path, checkout):
    record = await _repair(checkout, tmp_path / "run")

    assert len(recorded(record, Candidate)) == 2
    assert len(recorded(record, RepairSummary)) == 1


async def test_a_drafter_is_shown_the_suspect_files_and_is_told_when_they_are_cut(
    tmp_path, git_repository
):
    checkout = git_repository({"m.py": b"def f(x):\n    return x\n", "README.md": b"#" * 15_001})
    drafter = Remembers(_FIX)

    await _repair(checkout, tmp_path / "run", _Model(Says("m.py\nREADME.md\n"), drafter))

    prompt = drafter.requests[0].prompt
    assert "# path: m.py\n```\ndef f(x):\n    return x\n\n```" in prompt
    assert "# ... [truncated at 15000 of 15001 bytes]" in prompt


async def test_drafter_model_error_records_producer_failed(tmp_path, checkout):
    record = await _repair(checkout, tmp_path / "run", _Model(Says("m.py\n"), Raises()))

    assert _failures(record) == ["drafter", "drafter"]
    assert recorded(record, SelectedPatch) == []


async def test_localizer_model_error_records_producer_failed(tmp_path, checkout):
    record = await _repair(checkout, tmp_path / "run", _Model(Raises(), Raises()))

    assert _failures(record) == ["localizer"]
    assert recorded(record, SuspectFiles) == []
    assert recorded(record, SelectedPatch) == []


async def test_a_leaking_instance_is_refused_before_the_run(tmp_path, checkout):
    leaking = {"instance_id": "a__a-1", "FAIL_TO_PASS": ["tests/test_x.py::test_y"]}

    with pytest.raises(FirewallViolationError, match="a__a-1"):
        await _repair(checkout, tmp_path / "run", firewall_instance=leaking)
