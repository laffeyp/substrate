# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Pair coding topology — driver + navigator, chunked instantiation (Sprint 131).

A driver Producer streams code one chunk at a time; a navigator Producer, fired on each of
the driver's CodeChunk emissions, reads a View of the accumulating code and emits a typed
Suggestion; a Route stages the Suggestion into a slot; a Trigger fires the driver's NEXT
chunk instantiation reading the staged suggestion. So the driver "learns" from the navigator
across instantiations — the kernel's route-context-into-a-future-instantiation pattern made
visible as a software ritual.

The honest constraint (kernel input immutability): a Route stages into the NEXT instantiation,
never into a running Producer, so the driver runs in chunked instantiations (one chunk each)
rather than a single continuous stream. That is chunked pair coding, not human live pair
coding — the walkthrough doc says so plainly.

Determinism note (DEVIATION from the sprint card, surfaced to BLACKBOARD): the card gates the
next chunk on a ChunkBoundary event. A driver emits its CodeChunk and ChunkBoundary back to
back, so gating on ChunkBoundary would race the navigator's Suggestion (the boundary often
lands before the suggestion is staged) — nondeterministic, which breaks Level-2 replay. We gate
the next chunk on the navigator's Suggestion instead: a REAL data dependency (chunk N+1 cannot
start until the navigator has reviewed chunk N), so the record is deterministic and the
"driver learns from navigator" claim is load-bearing rather than incidental. ChunkBoundary is
still emitted as a semantic unit-complete marker (and for the TUI), just not as the gate.

Stage 5 of the substrate refactor: `pair_coding_topology` returns a frozen typed `Topology`
declaration (design review r3 "Topology construction"), not a builder-function callback.
Names derive from the code or pin to the closed `_Vocab` enum where a name is
a contract on the record: the driver and navigator kinds derive from their body functions
(`driver`, `navigator`); the `to-navigator` Trigger derives as `navigator-on-code-chunk` and the
`next-chunk` Trigger as `driver-on-suggestion` (`<what-it-starts>-on-<event>`); the Route derives
as `suggestions-on-suggestion`. The accumulating-code View (`code`) and the Route slot the driver
reads from `staged` (`suggestions`) pin to `_Vocab`, since every reader names them. The events are
byte-identical to the pre-conversion builder's under a committed derived-name map (only the derived
Trigger/Route ids and `fingerprint.qualname` differ).
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from enum import StrEnum
from typing import Any

import msgspec
from msgspec import Struct

from substrate.trigger import PerEvent
from substrate.termination.policy import quiescence
from substrate.view.standard import KindBuffer
from substrate.models.model_call import Responder, ModelRequest
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
from substrate.route import Route, Slot
from substrate.trigger import Trigger
from substrate.view.definition import View
from substrate._support.names import ViewName


class CodeChunk(Struct, frozen=True):
    file_path: str
    text: str
    chunk_index: int


class ChunkBoundary(Struct, frozen=True):
    file_path: str
    kind: str


class Suggestion(Struct, frozen=True):
    file_path: str
    anchor_seq: int
    rationale: str
    suggested_text: str | None = None


class _Vocab(StrEnum):
    CODE = "code"
    SUGGESTIONS = "suggestions"
    TO_NAVIGATOR = "to-navigator"
    NEXT_CHUNK = "next-chunk"


CODE: View[tuple[Any, ...]] = View(
    ViewName(_Vocab.CODE.value),
    lambda: KindBuffer("CodeChunk"),
    lambda raw: tuple(raw),
)

SUGGESTIONS: Slot[dict[str, Any]] = Slot(of=dict, name=_Vocab.SUGGESTIONS.value)


def _driver(
    file_path: str, chunks: list[str], responder: Responder, deterministic: bool
) -> Producer[Any, Any]:

    async def driver(inp: Any) -> AsyncIterator[Any]:
        index = int(inp.get("index", 0)) if hasattr(inp, "get") else 0
        if index >= len(chunks):
            return
        suggestions = inp.get("suggestions") if hasattr(inp, "get") else None
        _ = await responder.respond(
            ModelRequest(prompt=f"continue {file_path} given suggestion={suggestions}")
        )
        yield CodeChunk(file_path=file_path, text=chunks[index], chunk_index=index)
        yield ChunkBoundary(file_path=file_path, kind="function")

    return Producer(driver, (CodeChunk, ChunkBoundary), deterministic=deterministic)


def _navigator(responder: Responder, deterministic: bool) -> Producer[Any, Any]:

    async def navigator(inp: Any) -> AsyncIterator[Suggestion]:
        chunk = inp.get("chunk", {}) if hasattr(inp, "get") else {}
        anchor = int(inp.get("anchor_seq", -1)) if hasattr(inp, "get") else -1
        rationale = (
            await responder.respond(ModelRequest(prompt=f"review chunk: {chunk.get('text', '')}"))
        ).text
        yield Suggestion(
            file_path=str(chunk.get("file_path", "")),
            anchor_seq=anchor,
            rationale=rationale[:120],
            suggested_text=None,
        )

    return Producer(navigator, (Suggestion,), deterministic=deterministic)


def pair_coding_topology(
    task: str,
    *,
    driver_model: Responder,
    navigator_model: Responder,
    chunks: list[str] | None = None,
    file_path: str = "solution.py",
    deterministic: bool = True,
) -> Topology:

    chunks = chunks if chunks is not None else ["def solve():\n", "    return 42\n"]
    n_chunks = len(chunks)

    driver = _driver(file_path, chunks, driver_model, deterministic)
    navigator = _navigator(navigator_model, deterministic)

    return Topology(
        producers=(driver, navigator),
        views=(CODE,),
        triggers=(
            Trigger(
                on=CodeChunk,
                start=navigator,
                input=lambda c: {
                    "chunk": msgspec.to_builtins(c.event),
                    "anchor_seq": c.seq,
                    "code_so_far": list(c[CODE]),
                },
                policy=PerEvent(),
                name=_Vocab.TO_NAVIGATOR,
            ),
            Trigger(
                on=Suggestion,
                start=driver,
                when=lambda c: len(c[CODE]) < n_chunks,
                input=lambda c: {
                    "index": len(c[CODE]),
                    "suggestions": c[SUGGESTIONS],
                },
                policy=PerEvent(),
                name=_Vocab.NEXT_CHUNK,
            ),
        ),
        routes=(
            Route(
                on=Suggestion,
                into=SUGGESTIONS,
                transform=lambda ev: {"rationale": ev.rationale, "anchor_seq": ev.anchor_seq},
            ),
        ),
        initial=(Initial(driver, {"index": 0, "suggestions": None}),),
        termination=quiescence(),
    )
