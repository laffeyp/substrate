# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Observation contract for the REPAIR phase (sprint 137).

Runs the shared best-of-N + correction loop with the swebench drafter (deterministic stand-in responders)
+ the applier-as-validator (real git clones of a fixture repo). The record is the observable (#24): a
candidate's SEARCH/REPLACE edit is applied to a pristine clone and an AppliedPatch with the git-diff lands.
"""

import subprocess
from pathlib import Path

from substrate.agents.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate.termination import any_of, threshold_count
from substrate.kernel.termination import quiescence
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.kernel.topology import Initial, Topology
from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.topologies.best_of_n import best_of_n_fragment
from substrate.topologies.coding_flow import Verdict
from research.swebench.solver.records import AppliedPatch
from research.swebench.solver.repair import (
    repair_drafter_factory,
    repair_validate_factory,
)

_FIX = "# path: m.py\n<<<<<<< SEARCH\n    return x\n=======\n    return x + 1\n>>>>>>> REPLACE\n"
_BAD = "# path: m.py\n<<<<<<< SEARCH\n    return NOPE\n=======\n    return x + 1\n>>>>>>> REPLACE\n"


def _fixture_repo(tmp_path: Path) -> str:
    d = str(tmp_path / "repo")
    Path(d).mkdir()
    (Path(d) / "m.py").write_text("def f(x):\n    return x\n")
    for args in (
        ["git", "-C", d, "init", "-q"],
        ["git", "-C", d, "config", "user.email", "t@t"],
        ["git", "-C", d, "config", "user.name", "t"],
        ["git", "-C", d, "add", "-A"],
        ["git", "-C", d, "commit", "-qm", "base"],
    ):
        subprocess.run(args, capture_output=True, check=True)
    return d


def _topology(responders: list, *, max_rounds: int, base: str) -> Topology:
    """The REPAIR loop as a `Topology`: `best_of_n_fragment` plus the seeder Initial and the default
    termination. The repair factories are `lambda: body`, so calling them yields the bodies."""
    frag = best_of_n_fragment(
        n=1,
        max_rounds=max_rounds,
        draft_body=repair_drafter_factory(
            responders, spec="make f add 1", edit_context="m.py: def f"
        )(),
        validate_body=repair_validate_factory(base)(),
        validator_emits=(Verdict, AppliedPatch),
    )
    return Topology(
        producers=frag.producers,
        views=frag.views,
        triggers=frag.triggers,
        initial=(Initial(frag.producers[0], None),),
        termination=any_of(
            threshold_count("Solved", 1),
            threshold_count("Exhausted", 1),
            quiescence(),
        ),
    )


def _applied(events: list[dict]) -> list[dict]:
    return [e["payload"] for e in events if e["kind"] == "AppliedPatch"]


def _outcome(events: list[dict]) -> dict | None:
    return next((e for e in events if e["kind"] in ("Solved", "Exhausted")), None)


async def test_repair_applies_and_emits_applied_patch(tmp_path) -> None:  # type: ignore[no-untyped-def]
    base = _fixture_repo(tmp_path)
    responders = [DeterministicResponder(seed=0, menu=[_FIX])]
    topo = _topology(responders, max_rounds=1, base=base)
    await Runtime(tmp_path / "run").run(topo)
    events = list(read_record(tmp_path / "run"))

    applied = _applied(events)
    assert len(applied) == 1
    assert "+    return x + 1" in applied[0]["model_patch"] and applied[0]["creates_file"] is False
    out = _outcome(events)
    assert out is not None and out["kind"] == "Solved"


class _CorrectingResponder:
    """Emits a non-applying edit on the seed round; the correct one once it sees the apply failure fed
    back — drives the correction loop through REPAIR."""

    def _reply(self, prompt: str) -> str:
        return _FIX if "PRIOR attempt failed" in prompt else _BAD

    async def respond(self, request: ModelRequest) -> ModelResponse:
        text = self._reply(request.prompt)
        usage = ModelUsage(
            model=type(self).__name__,
            prompt_tokens=len(request.prompt.split()),
            completion_tokens=len(text.split()),
            wall_ms=0,
            estimated=True,
        )
        return ModelResponse(text=text, usage=usage)


async def test_repair_correction_loop_fixes_a_non_applying_edit(tmp_path) -> None:  # type: ignore[no-untyped-def]
    base = _fixture_repo(tmp_path)
    responders = [_CorrectingResponder()]
    topo = _topology(responders, max_rounds=2, base=base)
    await Runtime(tmp_path / "run").run(topo)
    events = list(read_record(tmp_path / "run"))

    verdicts = [e["payload"] for e in events if e["kind"] == "Verdict"]
    assert [v["passed"] for v in verdicts] == [
        False,
        True,
    ]  # round 1 failed to apply, round 2 applied
    applied = _applied(events)
    assert len(applied) == 1 and applied[0]["round"] == 2
    out = _outcome(events)
    assert out is not None and out["kind"] == "Solved" and out["payload"]["round"] == 2
