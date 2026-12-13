# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 213b — delegate path 1 routes into a standing session via SessionRegistry.turn_sync.

The reviewer session is a real `session_topology` running under `Runtime.resume`;
the delegate's parent thread calls `session_registry.turn_sync(session_id, UserMessage(...))`,
which serializes on the per-session `threading.Lock`, drives the resume in a
fresh worker event loop, and returns the reviewer's manifest + record_root. The
parent reads the turn's reply off that record and folds the answer back.

Two behaviors under test:
  1. A first turn opens the reviewer via `.run()` (writes RunStarted), pauses on
     Returned. A delegate call with `child_session_name="reviewer"` runs a second
     turn on the same record; the reviewer's record grows with the delegated
     UserMessage + reply.
  2. Two concurrent parents both delegating to the reviewer FIFO-queue on the
     per-session threading lock — both complete, no interleaved writes on the
     reviewer's record.

"""

from __future__ import annotations

import asyncio
import os
import threading
from pathlib import Path

import pytest

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.termination import threshold_count
from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.producer import Producer
from substrate.session import (
    UserMessage,
    session_topology,
)
from substrate.session.vocabulary import turn_replies
from substrate.session.registry import SessionManifest, SessionRegistry
from substrate.session.delegate import make_delegate
from tests.support.session_build import session_config
from substrate.agents.testing.tool_arguments import run_decoded


def scratch_ws(name: str) -> str:
    return os.path.join(os.environ["SUBSTRATE_HOME"], "workspaces", name)


def _reviewer_factory(
    manifest: SessionManifest, first_turn_user_message: object = None
) -> Topology:
    del first_turn_user_message
    return _reviewer_topology(Path(manifest.record_root))


def _reviewer_topology(record_root: Path) -> Topology:
    return session_topology(
        config=session_config(
            driver=DeterministicResponder(seed=7),
            seed="you are the reviewer",
            tools={},
            turn_max_steps=4,
            session_id="s_reviewer",
            workspace_path=scratch_ws("reviewer"),
        )
    )


async def _open_reviewer(record_root: Path) -> None:
    await Runtime(record_root, persistent=True).resume(
        _reviewer_topology(record_root),
        resume_event=UserMessage(
            text="hello",
            turn_index=0,
            assembled_prompt="hello",
            slash_source="chat",
        ),
    )


@pytest.mark.asyncio
async def test_delegate_routes_into_standing_session(tmp_path: Path) -> None:
    base = tmp_path / "sessions"
    base.mkdir()
    registry = SessionRegistry(base=base, session_topology_factory=_reviewer_factory)
    registry.create(
        session_id="s_reviewer",
        name="reviewer",
        driver="deterministic",
        workspace=scratch_ws("reviewer"),
        workspace_shape="flat",
        bundle=None,
        seed="you are the reviewer",
    )
    reviewer_record = base / "s_reviewer" / "record"
    await _open_reviewer(reviewer_record)

    d = make_delegate(
        session_registry=registry,
        parent_session_id="s_parent",
    )
    loop = asyncio.get_running_loop()
    result = await loop.run_in_executor(
        None,
        lambda: run_decoded(
            d, [{"task": "please review this diff", "child_session_name": "reviewer"}]
        ),
    )
    assert result["via"] == "standing_session:reviewer"
    assert Path(result["child_root"]) == reviewer_record
    user_msgs = [e for e in read_record(reviewer_record) if e["kind"] == "UserMessage"]
    assert len(user_msgs) == 2
    assert user_msgs[1]["payload"]["text"] == "please review this diff"
    assert user_msgs[1]["payload"]["slash_source"] == "delegate"
    replies = turn_replies(read_record(reviewer_record))
    assert result["answer"] == replies[-1][1]


@pytest.mark.asyncio
async def test_delegated_turn_index_comes_from_reviewer_not_parent(tmp_path: Path) -> None:
    base = tmp_path / "sessions"
    base.mkdir()
    registry = SessionRegistry(base=base, session_topology_factory=_reviewer_factory)
    registry.create(
        session_id="s_reviewer",
        name="reviewer",
        driver="deterministic",
        workspace=scratch_ws("reviewer"),
        workspace_shape="flat",
        bundle=None,
        seed="x",
    )
    reviewer_record = base / "s_reviewer" / "record"
    await _open_reviewer(reviewer_record)

    parent_record = tmp_path / "parent-record"

    from collections.abc import AsyncIterator

    from msgspec import Struct

    class Tick(Struct, frozen=True):
        n: int

    async def _emit(inp: object) -> AsyncIterator[Tick]:
        del inp
        for i in range(46):
            yield Tick(n=i)

    emitter = Producer(_emit, (Tick,), deterministic=True)
    parent_topology = Topology(
        producers=(emitter,),
        initial=(Initial(emitter, input={}),),
        termination=threshold_count("Tick", 46),
    )

    await Runtime(parent_record).run(parent_topology)

    d = make_delegate(
        session_registry=registry,
        parent_session_id="s_parent",
        parent_record_root=parent_record,
    )
    import asyncio

    loop = asyncio.get_running_loop()
    result = await loop.run_in_executor(
        None,
        lambda: run_decoded(d, [{"task": "hi via delegate", "child_session_name": "reviewer"}]),
    )
    assert result["via"] == "standing_session:reviewer"
    user_msgs = [e for e in read_record(reviewer_record) if e["kind"] == "UserMessage"]
    assert user_msgs[-1]["payload"]["text"] == "hi via delegate"
    assert user_msgs[-1]["payload"]["turn_index"] == 1


@pytest.mark.asyncio
async def test_delegate_reads_only_this_turns_final_answer(tmp_path: Path) -> None:
    base = tmp_path / "sessions"
    base.mkdir()
    registry = SessionRegistry(base=base, session_topology_factory=_reviewer_factory)
    registry.create(
        session_id="s_reviewer",
        name="reviewer",
        driver="deterministic",
        workspace=scratch_ws("reviewer"),
        workspace_shape="flat",
        bundle=None,
        seed="x",
    )
    reviewer_record = base / "s_reviewer" / "record"
    await _open_reviewer(reviewer_record)
    from substrate.session import UserMessage as SessionUserMessage

    await Runtime(reviewer_record, persistent=True).resume(
        _reviewer_topology(reviewer_record),
        resume_event=SessionUserMessage(
            text="prior turn one",
            turn_index=1,
            assembled_prompt="prior turn one",
            slash_source="chat",
        ),
    )
    prior_last_final_seq, prior_last_final_text = turn_replies(read_record(reviewer_record))[-1]

    d = make_delegate(
        session_registry=registry,
        parent_session_id="s_parent",
    )
    import asyncio

    loop = asyncio.get_running_loop()
    result = await loop.run_in_executor(
        None,
        lambda: run_decoded(
            d, [{"task": "the delegated question", "child_session_name": "reviewer"}]
        ),
    )
    all_finals = turn_replies(read_record(reviewer_record))
    delegated_finals = [(seq, text) for seq, text in all_finals if seq > prior_last_final_seq]
    assert len(delegated_finals) == 1
    assert result["answer"] == delegated_finals[-1][1]
    assert result["answer"] != prior_last_final_text


@pytest.mark.asyncio
async def test_two_parents_delegating_to_same_reviewer_serialize(tmp_path: Path) -> None:
    base = tmp_path / "sessions"
    base.mkdir()
    registry = SessionRegistry(base=base, session_topology_factory=_reviewer_factory)
    registry.create(
        session_id="s_reviewer",
        name="reviewer",
        driver="deterministic",
        workspace=scratch_ws("reviewer"),
        workspace_shape="flat",
        bundle=None,
        seed="you are the reviewer",
    )
    reviewer_record = base / "s_reviewer" / "record"
    await _open_reviewer(reviewer_record)

    d1 = make_delegate(
        session_registry=registry,
        parent_session_id="s_parent",
    )
    d2 = make_delegate(
        session_registry=registry,
        parent_session_id="s_parent",
    )
    results: list[object] = [None, None]  # type: ignore[list-item]
    errors: list[BaseException] = []

    def _call(idx: int, tool: object, text: str) -> None:
        try:
            results[idx] = run_decoded(
                tool,  # type: ignore[arg-type]
                [{"task": text, "child_session_name": "reviewer"}],
            )
        except BaseException as exc:  # noqa: BLE001 — a worker thread: any failure is collected and asserted on the main thread
            errors.append(exc)

    t1 = threading.Thread(target=_call, args=(0, d1, "review diff A"))
    t2 = threading.Thread(target=_call, args=(1, d2, "review diff B"))
    loop = asyncio.get_running_loop()
    await loop.run_in_executor(None, lambda: (t1.start(), t2.start(), t1.join(), t2.join()))
    assert errors == [], f"unexpected errors under concurrent delegate: {errors[:2]}"
    assert all(r is not None for r in results)
    user_msgs = [e for e in read_record(reviewer_record) if e["kind"] == "UserMessage"]
    assert len(user_msgs) == 3
    texts = {u["payload"]["text"] for u in user_msgs[1:]}
    assert texts == {"review diff A", "review diff B"}
    _assert_turns_serialized(list(read_record(reviewer_record)), 3)


def _assert_turns_serialized(envs: list[dict], n_turns: int) -> None:
    marks = [e for e in envs if e["kind"] in ("UserMessage", "Returned")]
    assert [e["kind"] for e in marks] == ["UserMessage", "Returned"] * n_turns, [
        e["kind"] for e in marks
    ]
    indexes = [e["payload"]["turn_index"] for e in marks if e["kind"] == "UserMessage"]
    assert indexes == list(range(indexes[0], indexes[0] + n_turns)), indexes
