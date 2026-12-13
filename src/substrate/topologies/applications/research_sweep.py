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

_Body = Callable[[Any], AsyncIterator[Any]]

_MAX_DOC_CHARS = 8_000


class _Vocab(StrEnum):
    FINDINGS = "findings"
    READ = "read"
    CRITIQUE = "critique"
    SYNTHESIZE = "synthesize"


class ReadRequest(Struct, frozen=True):
    index: int
    source: str
    content: str


class Finding(Struct, frozen=True):
    index: int
    source: str
    note: str


class Gaps(Struct, frozen=True):
    note: str


class Synthesis(Struct, frozen=True):
    text: str


FINDINGS: View[tuple[dict[str, Any], ...]] = View(
    ViewName(_Vocab.FINDINGS.value),
    lambda: KindBuffer(Finding.__name__),
    lambda raw: tuple(raw),
)


def gather(paths: list[str | Path]) -> list[tuple[str, str]]:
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
        yield usage
        note = note.strip() or "(no gaps named)"
        yield Gaps(note=note)

    def critic_failed(inp: Any, exc: Exception) -> Gaps:
        return Gaps(note=f"(critic failed: {type(exc).__name__})")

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
        yield usage
        text = text.strip() or "(empty synthesis)"
        yield Synthesis(text=text)

    def synthesis_failed(inp: Any, exc: Exception) -> Synthesis:
        return Synthesis(text=f"(synthesis failed: {type(exc).__name__})")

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
    critique: Trigger[Finding, Any] = Trigger(
        on=Finding,
        start=critic_producer,
        when=findings_in.ready_in,
        input=lambda c: {"findings": findings_in.group_in(c)},
        policy=Once(),
        name=_Vocab.CRITIQUE,
    )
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
