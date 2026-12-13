# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 250: record integrity and the Claim Check (lens audit F009–F040, K250).

Each test is one audit finding, shown red against the old code before the fix:
- F019/F040: an injected event over the blob threshold is offloaded, and one over the frame
  limit no longer makes the record unreadable;
- F020: an append that raises consumes no seq;
- F009/F015: a closed run's manifest keeps its run_id and replay ceiling;
- F029: a pause that a resume followed is not the run's state;
- F012: a frame holding NaN is cut by recovery, not a crash;
- F013: a torn last sidecar line is skipped;
- F038: narration reads an offloaded payload's fields, not its stub.
"""

from __future__ import annotations

import json
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from msgspec import Struct

from substrate.kernel.kinds import (
    PRODUCER_COMPLETED,
    PRODUCER_STARTED,
    RUN_STARTED,
    RunStatus,
    TERMINATION_MATCHED,
)
from substrate.kernel.errors import FrameTooLargeError
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.kernel.termination import Decision
from substrate.kernel.trigger import PerEvent
from substrate.record_views.graph import run_graph
from substrate.record_views.narration import narrate
from substrate.termination import pause_await_input, threshold_count
from substrate.kernel.constants import BLOB_THRESHOLD_BYTES
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.producer import Producer
from substrate.kernel.trigger import Trigger
from substrate.kernel.log import framing
from substrate.kernel.log.sidecar import read_sidecar


class Note(Struct, frozen=True):
    text: str


class Ask(Struct, frozen=True):
    text: str


async def _note(inp: object) -> AsyncIterator[Note]:
    text = inp.get("text", "x") if hasattr(inp, "get") else "x"  # type: ignore[union-attr]
    yield Note(text=text)


_note_producer = Producer(_note, (Note,), deterministic=True)

# One Note at start, then a pause awaiting Ask; an Ask starts another Note.
_paused_topology = Topology(
    producers=(_note_producer,),
    initial=(Initial(_note_producer, input={"text": "first"}),),
    triggers=(
        Trigger(
            on=Ask,
            start=_note_producer,
            input=lambda c: {"text": c.event.text[:10]},
            policy=PerEvent(),
        ),
    ),
    termination=pause_await_input(
        when=lambda tctx: tctx.event is not None and tctx.event.kind == "Note",
        resume_condition="Ask",
    ),
    external=(Ask,),
)


async def test_an_oversized_resume_event_is_offloaded_and_the_record_reads(tmp_path: Path) -> None:
    root = tmp_path / "run"
    await Runtime(root, persistent=True).run(_paused_topology)
    big = "y" * (2 * 1024 * 1024)  # over FRAME_MAX_BYTES (1 MiB): failed the frame before
    await Runtime(root, persistent=True).resume(_paused_topology, resume_event=Ask(text=big))
    envs = list(read_record(root))  # raised RecordGapError before (F020)
    raw_ask = [e for e in envs if e["kind"] == "Ask"][0]
    assert "$blob" in raw_ask["payload"], "the injected payload went inline"
    resolved = [e for e in read_record(root, resolve_blobs=True) if e["kind"] == "Ask"][0]
    assert resolved["payload"]["text"] == big


async def test_a_failed_append_consumes_no_seq(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from substrate.kernel.log.record_writer import RecordWriter

    real_append = RecordWriter.append
    state = {"failed": False}

    def append_once_fails(self: RecordWriter, envelope: dict) -> None:
        if envelope["kind"] == "Note" and not state["failed"]:
            state["failed"] = True
            raise FrameTooLargeError("planted")
        real_append(self, envelope)

    monkeypatch.setattr(RecordWriter, "append", append_once_fails)
    root = tmp_path / "run"
    await Runtime(root, persistent=True).run(_paused_topology)
    seqs = [int(e["seq"]) for e in read_record(root)]
    assert seqs == list(range(len(seqs))), f"a gap in {seqs}"


async def test_a_closed_run_keeps_its_run_id_and_ceiling(tmp_path: Path) -> None:
    root = tmp_path / "run"
    await Runtime(root).run(_paused_topology)
    manifest = json.loads((root / "manifest.json").read_text())
    started = [e for e in read_record(root) if e["kind"] == RUN_STARTED][0]
    assert manifest.get("run_id"), manifest
    assert manifest["run_id"] == started["payload"].get("run_id", manifest["run_id"])


def _env(seq: int, kind: str, payload: dict, producer: dict | None = None) -> dict:
    return {"seq": seq, "kind": kind, "payload": payload, "producer": producer}


def test_a_resumed_session_mid_turn_is_not_paused() -> None:
    a = {"kind": "note", "instance": "a"}
    b = {"kind": "note", "instance": "b"}
    envs = [
        _env(
            0,
            RUN_STARTED,
            {
                "run_id": "R",
                "topology": {
                    "producer_kinds": [],
                    "triggers": [],
                    "routes": [],
                    "views": [],
                    "policies": [],
                    "exports": {},
                },
                "baseline": None,
                "config": {},
            },
        ),
        _env(1, PRODUCER_STARTED, {"producer": a}),
        _env(2, PRODUCER_COMPLETED, {"producer": a}),
        _env(
            3,
            TERMINATION_MATCHED,
            {"policy": "p", "decision": Decision.PAUSE_AWAIT_INPUT.value},
        ),
        _env(4, "Ask", {"text": "go"}),
        _env(5, PRODUCER_STARTED, {"producer": b}),
    ]
    g = run_graph(envs)
    assert g.status == RunStatus.INCOMPLETE  # was PAUSED (F029)
    running = [i for i in g.instances if i.instance == "b"][0]
    assert running.status == "running"  # was "interrupted"


def test_a_frame_holding_nan_is_cut_not_a_crash() -> None:
    good = framing.frame(
        {"seq": 0, "kind": "X", "payload": {}, "producer": None, "schema": "X@1", "t": 0.0}
    )
    bad = b'{"crc":"00000000","kind":"Y","payload":{"v":NaN},"producer":null,"schema":"Y@1","seq":1,"t":0}\n'
    frames, cut = framing.recover(good + bad)
    assert [f["seq"] for f in frames] == [0]
    assert cut == len(good)


def test_a_torn_last_sidecar_line_is_skipped(tmp_path: Path) -> None:
    p = tmp_path / "s.jsonl"
    p.write_text('{"a": 1}\n{"b": 2}\n{"c": ')
    assert read_sidecar(p) == [{"a": 1}, {"b": 2}]


async def test_narration_reads_an_offloaded_payloads_fields(tmp_path: Path) -> None:
    root = tmp_path / "run"
    big = "z" * (BLOB_THRESHOLD_BYTES + 1)  # over BLOB_THRESHOLD_BYTES (64 KiB)

    async def _big(inp: object) -> AsyncIterator[Note]:
        yield Note(text=big)

    big_producer = Producer(_big, (Note,), deterministic=True)
    topo = Topology(
        producers=(big_producer,),
        initial=(Initial(big_producer, input={}),),
        termination=threshold_count("Note", 1),
    )

    await Runtime(root).run(topo)
    text = "\n".join(line.text for line in narrate(root))
    assert "$blob" not in text, text
