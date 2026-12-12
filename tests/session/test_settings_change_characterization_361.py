# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 361 — the one gap path with no test: a settings change on a running session.

Turn 0 runs the session with length "short" / tone "plain"; turn 1 resumes it with length
"long" / tone "warm". Each setting that differs from what the record last held makes the
session emit a `SessionChanged(field, old, new)` (session __init__ `_pending_changes`, §V/K299).
The run is otherwise deterministic — `DeterministicResponder(seed=0)`, empty tool suite, fixed
session id and user text — so its whole frame stream pins against a committed fixture.

This file also carries the card's planted-frame-change demonstration: it takes the committed
fixture, flips one `SessionChanged.new` value in a copy, and shows `all_divergences` reports
exactly that frame and field — the pin catches a change a refactor could introduce.
"""

from __future__ import annotations

import asyncio
import copy
import json
from pathlib import Path
from typing import Any

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.record_views.divergence import all_divergences
from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.session import UserMessage, session_topology
from substrate.testing import normalize
from substrate.testing import pin_frames
from tests.support.session_build import session_config

_FIXTURE_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "characterization"
_FIXTURE = "settings_change.frames.json"


def _one_turn(root: Path, ws: str, text: str, turn_index: int, length: str, tone: str) -> None:
    um = UserMessage(text=text, turn_index=turn_index, assembled_prompt="", slash_source="chat")
    topo = session_topology(
        config=session_config(
            driver=DeterministicResponder(seed=0),
            driver_context_tokens=100_000,
            seed="SEED",
            tools={},
            session_id="s_settings_361",
            workspace_path=ws,
            first_turn_user_message=um if turn_index == 0 else None,
            length=length,
            tone=tone,
        )
    )
    rt = Runtime(root, persistent=True)
    if turn_index == 0:
        asyncio.run(rt.run(topo, name="session"))
    else:
        asyncio.run(rt.resume(topo, resume_event=um))


def _run_settings_change(tmp_path: Path) -> tuple[Path, str]:
    ws = str(tmp_path / "ws")
    (tmp_path / "ws").mkdir()
    root = tmp_path / "record"
    _one_turn(root, ws, "hello", 0, length="short", tone="plain")
    _one_turn(root, ws, "again", 1, length="long", tone="warm")
    return root, ws


def test_settings_change_emits_session_changed(tmp_path: Path) -> None:
    """The behaviour: changing length and tone on turn 1 records a SessionChanged for each."""
    root, _ws = _run_settings_change(tmp_path)
    changed = [e["payload"] for e in read_record(root) if e["kind"] == "SessionChanged"]
    by_field = {c["field"]: (c["old"], c["new"]) for c in changed}
    assert by_field["length"] == ("short", "long")
    assert by_field["tone"] == ("plain", "warm")


def test_settings_change_frame_stream_is_pinned(tmp_path: Path) -> None:
    """The pin: the whole two-turn frame stream matches the committed fixture via 359's
    comparator. A refactor that changes the frames a settings change writes fails here."""
    root, ws = _run_settings_change(tmp_path)
    fresh = normalize(list(read_record(root)), workspace_paths=(ws,))
    diffs = pin_frames(fresh, _FIXTURE_DIR / _FIXTURE)
    assert diffs == [], f"settings-change frame stream diverged from the fixture: {diffs[:5]}"


def test_planted_frame_change_is_caught() -> None:
    """Observation contract (card 361): alter one frame the pin covers and the comparator
    reports it, naming the frame seq and the field. The committed fixture is read-only; the
    mutation is on an in-memory deep copy."""
    fixture = _FIXTURE_DIR / _FIXTURE
    assert fixture.exists(), f"settings-change fixture missing at {fixture}"
    committed: list[dict[str, Any]] = json.loads(fixture.read_text(encoding="utf-8"))

    planted = copy.deepcopy(committed)
    target = next(
        i
        for i, e in enumerate(planted)
        if e["kind"] == "SessionChanged" and e["payload"]["field"] == "length"
    )
    planted_seq = int(planted[target]["seq"])
    original = planted[target]["payload"]["new"]
    planted[target]["payload"]["new"] = original + "-planted"

    diffs = all_divergences(committed, planted, {})
    print(
        f"[planted] flipped SessionChanged(length).new at seq {planted_seq} -> "
        f"{[(d.seq, d.field, d.value_a, d.value_b) for d in diffs]}"
    )
    assert len(diffs) == 1
    (d,) = diffs
    assert d.seq == planted_seq
    assert d.field == "new"
    assert d.value_a == original and d.value_b == original + "-planted"
    # the committed fixture on disk is untouched
    assert json.loads(fixture.read_text(encoding="utf-8"))[target]["payload"]["new"] == original
