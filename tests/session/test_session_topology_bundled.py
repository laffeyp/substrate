# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 209b — the CI session runs and its committed record is reproducible.

Two checks:
  1. The CI session factory runs to `finalised` in one `.run()` and produces the
     expected event sequence: three UserMessage / ModelReply / Returned
     turns plus one SessionEnded, with the last UserMessage carrying `/exit`.
  2. The committed CI record at `session/records/ci_mode.record/` matches
     what the factory produces on a fresh `.run()`. `first_divergence`
     against the committed record returns `None` — the record is a byte-stable
     regression fixture for the piece-A wiring.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.record_views.divergence import first_divergence
from substrate.replay import assert_replayable
from substrate.testing import assert_event, assert_sequence
from tests.support.ci_session import calculator_ci_session

_COMMITTED_RECORD = (
    Path(__file__).resolve().parent.parent.parent
    / "src"
    / "substrate"
    / "session"
    / "records"
    / "ci_mode.record"
)


@pytest.mark.asyncio
async def test_bundled_session_runs_to_finalised(tmp_path: Path) -> None:
    root = tmp_path / "sess-bundled"
    result = await Runtime(root).run(calculator_ci_session())
    assert result.status == "finalised"
    assert_event(root, "UserMessage", turn_index=0)
    assert_event(root, "UserMessage", turn_index=1)
    assert_event(root, "UserMessage", turn_index=2, text="/exit")
    assert_event(root, "Returned", reason="replied", turn_index=0)
    assert_event(root, "Returned", reason="replied", turn_index=1)
    assert_event(root, "SessionEnded", reason="user_exit")
    assert_replayable(root, "3a")


@pytest.mark.asyncio
async def test_bundled_session_matches_committed_record(tmp_path: Path) -> None:
    assert _COMMITTED_RECORD.exists(), (
        f"committed CI record not present at {_COMMITTED_RECORD} — regenerate with "
        "`uv run python scripts/gen_topology_records.py`"
    )
    root = tmp_path / "sess-bundled"
    await Runtime(root).run(calculator_ci_session())
    divergence = first_divergence(root, _COMMITTED_RECORD)
    assert divergence is None, (
        f"bundled session run diverges from committed CI record at seq {divergence}"
    )
    fresh_kinds = [e["kind"] for e in read_record(root) if not e["kind"].startswith("substrate.")]
    committed_kinds = [
        e["kind"] for e in read_record(_COMMITTED_RECORD) if not e["kind"].startswith("substrate.")
    ]
    assert fresh_kinds == committed_kinds


def test_committed_record_carries_the_expected_sequence() -> None:
    assert _COMMITTED_RECORD.exists(), (
        f"committed CI record not present at {_COMMITTED_RECORD} — regenerate with "
        "`uv run python scripts/gen_topology_records.py`"
    )
    envs = list(read_record(_COMMITTED_RECORD))
    payload_kinds = [e["kind"] for e in envs if not e["kind"].startswith("substrate.")]
    assert payload_kinds.count("UserMessage") == 3
    assert 2 <= payload_kinds.count("ModelReply") <= 3
    assert "FinalAnswer" not in payload_kinds
    assert payload_kinds.count("SessionEnded") == 1
    assert 2 <= payload_kinds.count("Returned") <= 3
    assert_sequence(
        envs[:12],
        [
            "substrate.RunStarted",
            "substrate.TriggerFired",
            "substrate.TriggerFired",
            "substrate.TriggerFired",
            "substrate.ProducerStarted",
            "SessionStarted",
            "substrate.ProducerCompleted",
            "substrate.ProducerStarted",
            "PromptFragment",
            "substrate.ProducerCompleted",
            "substrate.ProducerStarted",
            "UserMessage",
        ],
    )
    assert envs[0]["kind"] == "substrate.RunStarted"
