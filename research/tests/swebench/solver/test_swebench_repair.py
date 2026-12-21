# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the repair loop: a drafted edit is applied to a clone, and a failed edit is corrected."""

from pathlib import Path

import pytest

from example_topologies.best_of_n import BestOfN, Candidate, Solved, Verdict
from example_topologies.recorded_events import recorded
from research.swebench.solver.records import AppliedPatch
from research.swebench.solver.repair import repair_drafter_factory, repair_validate_factory
from substrate import Initial, Topology
from tests.support.model_call_stubs import Remembers, Says

_FIX = "# path: m.py\n<<<<<<< SEARCH\n    return x\n=======\n    return x + 1\n>>>>>>> REPLACE\n"
_BAD = "# path: m.py\n<<<<<<< SEARCH\n    return NOPE\n=======\n    return x + 1\n>>>>>>> REPLACE\n"


class _Corrects:
    async def respond(self, request):
        text = _FIX if "PRIOR attempt failed" in request.prompt else _BAD
        return await Says(text).respond(request)


@pytest.fixture
def checkout(git_repository) -> Path:
    return git_repository({"m.py": b"def f(x):\n    return x\n"})


async def _repair(root: Path, checkout: Path, *responders, n: int = 1, max_rounds: int = 1):
    rounds = BestOfN(
        n=n,
        max_rounds=max_rounds,
        draft_body=repair_drafter_factory(
            responders, spec="make f add 1", edit_context="m.py: def f"
        ),
        validate_body=repair_validate_factory(str(checkout)),
        validator_emits=(Verdict, AppliedPatch),
    )
    await Topology(initial=(Initial(rounds.producers[0], None),), includes=(rounds,)).run(root)


async def test_repair_applies_and_emits_applied_patch(tmp_path, checkout):
    await _repair(tmp_path / "run", checkout, Says(_FIX))

    (applied,) = recorded(tmp_path / "run", AppliedPatch)
    assert "+    return x + 1" in applied.model_patch
    assert applied.creates_file is False
    assert recorded(tmp_path / "run", Solved) == [Solved(round=1, slot=0)]
    assert (checkout / "m.py").read_text() == "def f(x):\n    return x\n"


async def test_repair_correction_loop_fixes_a_non_applying_edit(tmp_path, checkout):
    await _repair(tmp_path / "run", checkout, _Corrects(), max_rounds=2)

    verdicts = recorded(tmp_path / "run", Verdict)
    assert [verdict.passed for verdict in verdicts] == [False, True]
    assert [patch.round for patch in recorded(tmp_path / "run", AppliedPatch)] == [2]
    assert recorded(tmp_path / "run", Solved) == [Solved(round=2, slot=0)]


async def test_a_draft_is_asked_for_with_the_issue_and_the_files(tmp_path, checkout):
    model = Remembers(_FIX)

    await _repair(tmp_path / "run", checkout, model)

    (request,) = model.requests
    assert "make f add 1" in request.prompt
    assert "m.py: def f" in request.prompt


async def test_the_verdicts_of_a_round_come_in_the_order_of_their_slots(tmp_path, checkout):
    await _repair(tmp_path / "run", checkout, Says(_BAD), Says(_FIX), Says(_FIX), n=3)

    verdicts = recorded(tmp_path / "run", Verdict)
    assert [(verdict.slot, verdict.passed) for verdict in verdicts] == [
        (0, False),
        (1, True),
        (2, True),
    ]
    drafted = {
        candidate.slot: candidate.response for candidate in recorded(tmp_path / "run", Candidate)
    }
    assert drafted == {0: _BAD, 1: _FIX, 2: _FIX}
