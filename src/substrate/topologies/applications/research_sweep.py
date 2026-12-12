# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""research_sweep — fan out readers over a document set, critique gaps, synthesize
(application-parity W1.3).

The map-reduce of the application library: where fanout_review and best_of_n_verified fan out over
ONE input and select/judge, research_sweep fans out over DIFFERENT inputs (a document set) and
SYNTHESIZES. A seeder emits one ReadRequest per document; a reader extracts findings from each for
the research question; a completeness critic names what is still missing across all findings; a
synthesizer writes the answer grounded in findings + gaps.

No existing whole topology composes cleanly for map-reduce (code_review's reviewers share one
`code`; best_of_n's slots all attempt one task), so this is authored from the typed declaration
primitives — the same way code_review is (stage 5) — rather than by composing another topology's
fragment. The four Structs below are topology-local application event kinds (like code_review's
CritiquePosted), not the locked lifecycle vocabulary.

Names derive from the code: each Producer kind is its body function's name (`seeder` / `reader` /
`critic` / `synthesizer`). The three Trigger ids and the findings View name are a contract on the
committed record (the golden master asserts them), so they pin to the closed `_Vocab` enum rather
than derive — no author-typed string names a part.
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from enum import StrEnum
from pathlib import Path
from typing import Any

from msgspec import Struct

from substrate.kernel.trigger import Once, PerEvent
from substrate.termination import all_completed, any_of, threshold_count
from substrate.kernel.termination import quiescence
from substrate.views import KindBuffer
from ...agents.model_call import Responder, ModelRequest, ModelUsage
from ...kernel.topology import Initial, Topology
from ...kernel.producer import Producer
from ...kernel.trigger import Trigger
from ...kernel.view import View
from ...kernel.names import ViewName
from ...failure import on_failure
from ...joins import Join

# A Producer body: the `start` async-generator the kernel drives. The declaration's `Body` Protocol
# is positional-only, so a body whose single parameter is named `_inp` / `inp` still matches; the
# kind derives from the body's own name.
_Body = Callable[[Any], AsyncIterator[Any]]

# Bound each document so a large corpus cannot blow the reader prompt (the tool-result byte-cap
# lesson).
_MAX_DOC_CHARS = 8_000


class _Vocab(StrEnum):
    """The names this topology pins to a closed enum because they are a contract on the record, not
    a derived name: the three Trigger ids (`read` / `critique` / `synthesize`) and the Bus-view
    every Finding lands in (`findings`, read by the critique and synthesize Triggers). The four
    Producer kinds (`seeder` / `reader` / `critic` / `synthesizer`) derive from the bodies, so they
    are not here."""

    FINDINGS = "findings"
    READ = "read"
    CRITIQUE = "critique"
    SYNTHESIZE = "synthesize"


class ReadRequest(Struct, frozen=True):
    """A document handed to one reader: its index in the sweep, a source label, its (bounded)
    content."""

    index: int
    source: str
    content: str


class Finding(Struct, frozen=True):
    """One reader's finding for the research question, from its own document."""

    index: int
    source: str
    note: str


class Gaps(Struct, frozen=True):
    """The completeness critic's account of what the findings do NOT yet cover."""

    note: str


class Synthesis(Struct, frozen=True):
    """The synthesizer's answer, grounded in the findings and the named gaps."""

    text: str


# A Bus-view over every Finding, decoded as the raw payload tuple (identity) so the critic's and
# synthesizer's input carry the same `[{index, source, note}, ...]` dicts the builder form handed
# them — the bodies index them as dicts. The name pins to `findings` (enum, not an author literal).
FINDINGS: View[tuple[dict[str, Any], ...]] = View(
    ViewName(_Vocab.FINDINGS.value),
    lambda: KindBuffer(Finding.__name__),
    lambda raw: tuple(raw),
)


def gather(paths: list[str | Path]) -> list[tuple[str, str]]:
    """Read each path read-only into (source, bounded-content). A missing path raises
    FileNotFoundError (surfaced, not swallowed). Content over the cap is truncated with a visible
    marker."""
    out: list[tuple[str, str]] = []
    for p in paths:
        path = Path(p).expanduser()
        text = path.read_text(encoding="utf-8", errors="replace")
        if len(text) > _MAX_DOC_CHARS:
            text = text[:_MAX_DOC_CHARS] + f"\n\n[{path.name} truncated at {_MAX_DOC_CHARS} chars]"
        out.append((path.name, text))
    return out


def _seeder_factory(documents: list[tuple[str, str]]) -> _Body:
    async def seeder(_inp: Any) -> AsyncIterator[ReadRequest]:
        for i, (source, content) in enumerate(documents):
            yield ReadRequest(index=i, source=source, content=content)

    return seeder


def _reader_factory(question: str, responder: Responder) -> _Body:
    async def reader(inp: Any) -> AsyncIterator[Finding | ModelUsage]:
        index = int(inp.get("index", 0)) if hasattr(inp, "get") else 0
        source = str(inp.get("source", "")) if hasattr(inp, "get") else ""
        content = str(inp.get("content", "")) if hasattr(inp, "get") else ""
        # Every model call is metered onto the record (F-18) so the sweep is assayable.
        reply = await responder.respond(
            ModelRequest(
                prompt=f"Research question: {question}\n\nRead this source and state, in one or two sentences, "
                f"only what it contributes to the question (or that it contributes nothing).\n\n"
                f"SOURCE {source}:\n{content}"
            )
        )
        note, usage = reply.text, reply.usage
        yield usage
        note = note.strip() or "(no contribution)"
        yield Finding(index=index, source=source, note=note)

    def read_failed(inp: Any, exc: Exception) -> Finding:
        index = int(inp.get("index", 0)) if hasattr(inp, "get") else 0
        source = str(inp.get("source", "")) if hasattr(inp, "get") else ""
        return Finding(index=index, source=source, note=f"(read failed: {type(exc).__name__})")

    # Exactly one Finding per ReadRequest, even on reader failure: the fan-in counts to n, so a
    # single failed/empty read cannot stall the sweep. A dead reader becomes a recorded empty
    # contribution that the completeness critic then names — not a run that finalises with no
    # answer.
    return on_failure(reader, emit=read_failed)


def _critic_factory(question: str, responder: Responder) -> _Body:
    async def critic(inp: Any) -> AsyncIterator[Gaps | ModelUsage]:
        findings = list(inp.get("findings", [])) if hasattr(inp, "get") else []
        joined = "\n".join(f"- {f['source']}: {f['note']}" for f in findings)
        reply = await responder.respond(
            ModelRequest(
                prompt=f"Research question: {question}\n\nHere are the findings gathered so far:\n{joined}\n\n"
                f"In one or two sentences, name what is still MISSING to answer the question well — the "
                f"gaps these findings do not cover."
            )
        )
        note, usage = reply.text, reply.usage
        yield usage  # metered onto the record (F-18)
        note = note.strip() or "(no gaps named)"
        yield Gaps(note=note)

    def critic_failed(inp: Any, exc: Exception) -> Gaps:
        return Gaps(note=f"(critic failed: {type(exc).__name__})")

    # death-resilience, as a SET with the reader (F-4 / KIT_DIARY #16): a failed critic call must
    # still emit Gaps, or the synthesize trigger never fires and the sweep finalises with no answer.
    # K254 retires this (ledger F127): the swallow becomes propagation, and this wrap goes.
    return on_failure(critic, emit=critic_failed)


def _synthesizer_factory(question: str, responder: Responder) -> _Body:
    async def synthesizer(inp: Any) -> AsyncIterator[Synthesis | ModelUsage]:
        findings = list(inp.get("findings", [])) if hasattr(inp, "get") else []
        gaps = str(inp.get("gaps", "")) if hasattr(inp, "get") else ""
        joined = "\n".join(f"- {f['source']}: {f['note']}" for f in findings)
        reply = await responder.respond(
            ModelRequest(
                prompt=f"Research question: {question}\n\nFindings:\n{joined}\n\nKnown gaps: {gaps}\n\n"
                f"Write a concise answer to the question grounded in these findings; note where the gaps "
                f"limit the answer."
            )
        )
        text, usage = reply.text, reply.usage
        yield usage  # metered onto the record (F-18)
        text = text.strip() or "(empty synthesis)"
        yield Synthesis(text=text)

    def synthesis_failed(inp: Any, exc: Exception) -> Synthesis:
        return Synthesis(text=f"(synthesis failed: {type(exc).__name__})")

    # the reduce seam gets the same guard: a failed synthesizer call still emits Synthesis (a
    # recorded failure), so the run reaches its terminal with an honest marker rather than
    # silent-no-answer. K254 retires this (ledger F127): the swallow becomes propagation, and this
    # wrap goes.
    return on_failure(synthesizer, emit=synthesis_failed)


def research_sweep_topology(
    question: str,
    documents: list[tuple[str, str]],
    *,
    reader: Responder,
    critic: Responder,
    synthesizer: Responder,
    deterministic: bool = False,
) -> Topology:
    """Fan a reader over each of `documents` for `question`, run a completeness critic over all the
    findings, then synthesize the answer, as a frozen typed `Topology` declaration (stage 5).
    `reader`/`critic`/`synthesizer` are Responders (may be the same model or different). Authored
    from primitives — seeder-fan-out (best_of_n shape) + fan-in quorum trigger (code_review shape) —
    with the four topology-local Structs above.

    Raises ValueError on an empty document set: with no documents no Finding is ever emitted, the
    critique fan-in never fires, and the run would finalise via `all_completed` with NO Synthesis —
    the same silent-no-answer class as the reader-failure hole (F-4). The library refuses it at
    build time, matching the guard `scripts/run_research_sweep.py` already applies at the CLI
    (2026-08-02 review)."""
    if not documents:
        raise ValueError("research_sweep_topology: `documents` is empty — nothing to sweep")
    n = len(documents)

    seeder: Producer[Any, Any] = Producer(
        _seeder_factory(documents), (ReadRequest,), deterministic=deterministic
    )
    reader_producer: Producer[Any, Any] = Producer(
        _reader_factory(question, reader), (Finding, ModelUsage), deterministic=deterministic
    )
    critic_producer: Producer[Any, Any] = Producer(
        _critic_factory(question, critic), (Gaps, ModelUsage), deterministic=deterministic
    )
    synthesizer_producer: Producer[Any, Any] = Producer(
        _synthesizer_factory(question, synthesizer),
        (Synthesis, ModelUsage),
        deterministic=deterministic,
    )

    # map: one reader per document (PerEvent, exactly code_review's reviewer role but driven by the
    # seeder).
    read: Trigger[ReadRequest, Any] = Trigger(
        on=ReadRequest,
        start=reader_producer,
        input=lambda c: {
            "index": c.event.index,
            "source": c.event.source,
            "content": c.event.content,
        },
        policy=PerEvent(),
        name=_Vocab.READ,
    )
    findings_in = Join(on=Finding, view=FINDINGS, count=n)
    # fan-in: when all N findings are in, the critic fires ONCE (code_review's quorum shape).
    critique: Trigger[Finding, Any] = Trigger(
        on=Finding,
        start=critic_producer,
        when=findings_in.ready_in,
        input=lambda c: {"findings": findings_in.group_in(c)},
        policy=Once(),
        name=_Vocab.CRITIQUE,
    )
    # reduce: the synthesizer fires once on the gaps, reading all findings.
    synthesize: Trigger[Gaps, Any] = Trigger(
        on=Gaps,
        start=synthesizer_producer,
        input=lambda c: {"findings": list(c[FINDINGS]), "gaps": c.event.note},
        policy=Once(),
        name=_Vocab.SYNTHESIZE,
    )

    return Topology(
        producers=(seeder, reader_producer, critic_producer, synthesizer_producer),
        views=(FINDINGS,),
        triggers=(read, critique, synthesize),
        initial=(Initial(seeder, None),),
        termination=any_of(
            threshold_count("Synthesis", 1),
            all_completed(),
            quiescence(),
        ),
    )
