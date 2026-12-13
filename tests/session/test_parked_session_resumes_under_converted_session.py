# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The committed parked-session fixture resumes under the converted session topology.

The SEQUENCE plan's stage-5 done-when: "the session record parked by the old code, kept as a
fixture in stage 1, resumes under the converted topology in a test." `tests/golden/
parked_session.record` is a session left mid-conversation — one turn replied, `pause_await_input`
parked the run awaiting the next `UserMessage`, no `SessionEnded`. This test copies that committed
record to a persistent root and resumes it under the current (converted, frozen `Topology`)
`session_topology`, proving a run parked by earlier code continues under the typed declaration.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.session import UserMessage

from scripts.gen_parked_session_record import _parked_session_topology

_PARKED = Path(__file__).parent.parent / "golden" / "parked_session.record"


@pytest.mark.timeout(30)
async def test_parked_session_resumes_under_converted_topology(tmp_path: Path) -> None:
    assert _PARKED.exists(), f"committed parked fixture missing at {_PARKED}"

    before = list(read_record(_PARKED))
    assert before, "the parked fixture is empty"
    assert not any("SessionEnded" in e["kind"] for e in before), "fixture is not parked"
    run_id_before = before[0]["payload"]["run_id"]
    last_seq_before = before[-1]["seq"]

    root = tmp_path / "parked.record"
    shutil.copytree(_PARKED, root)
    resumed = await Runtime(root, persistent=True).resume(
        _parked_session_topology(),
        resume_event=UserMessage(
            text="what is 5 plus 6?",
            turn_index=1,
            assembled_prompt="",
            slash_source="ci",
        ),
    )

    assert resumed.run_id == run_id_before, "resume must continue the same run"
    assert resumed.status in {"paused", "finalised"}, f"unexpected status {resumed.status}"

    after = list(read_record(root))
    assert len(after) > len(before), "resume appended no frames"
    um = next(e for e in after if e["kind"] == "UserMessage" and e["seq"] > last_seq_before)
    assert um["producer"] is None
    assert any(e["kind"] == "Returned" and e["seq"] > last_seq_before for e in after), (
        "the resumed session ran no turn"
    )
    seqs = [e["seq"] for e in after]
    assert seqs == list(range(len(seqs))), "resume broke dense seq continuity"
