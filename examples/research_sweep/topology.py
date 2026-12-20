# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A Topology that reads each document, names the gaps between them, and answers a question."""

from __future__ import annotations

from collections.abc import AsyncIterator, Sequence

from jinja2 import Environment
from msgspec import Struct

from substrate import (
    Initial,
    Join,
    Once,
    Predicate,
    Producer,
    Topology,
    Trigger,
    any_of,
    kind_buffer,
    on_failure,
    quiescence,
    threshold_count,
)
from substrate_language_models.model_call import ModelRequest, ModelUsage, Responder


class Document(Struct, frozen=True):
    source: str
    content: str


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


class Sweep(Struct, frozen=True):
    documents: tuple[Document, ...]


class Critique(Struct, frozen=True):
    findings: tuple[Finding, ...]


class Synthesize(Struct, frozen=True):
    findings: tuple[Finding, ...]
    gaps: str


async def hand_out(sweep: Sweep, /) -> AsyncIterator[ReadRequest]:
    for index, document in enumerate(sweep.documents):
        yield ReadRequest(index=index, source=document.source, content=document.content)


SEEDER = Producer(hand_out, (ReadRequest,), deterministic=True)
FINDINGS = kind_buffer(Finding)


def _read_failed(request: ReadRequest, error: Exception) -> Finding:
    note = f"(read failed: {type(error).__name__})"
    return Finding(index=request.index, source=request.source, note=note)


def _critique_failed(_: Critique, error: Exception) -> Gaps:
    return Gaps(note=f"(critic failed: {type(error).__name__})")


def _synthesis_failed(_: Synthesize, error: Exception) -> Synthesis:
    return Synthesis(text=f"(synthesis failed: {type(error).__name__})")


def _reader(
    question: str, responder: Responder, prompts: Environment, *, deterministic: bool
) -> Producer[ReadRequest, Finding | ModelUsage]:
    async def read(request: ReadRequest) -> AsyncIterator[Finding | ModelUsage]:
        prompt = prompts.get_template("read.j2").render(
            question=question, source=request.source, content=request.content
        )
        reply = await responder.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        note = reply.text.strip() or "(no contribution)"
        yield Finding(index=request.index, source=request.source, note=note)

    body = on_failure(read, emit=_read_failed)
    return Producer(body, (Finding, ModelUsage), deterministic=deterministic)


def _critic(
    question: str, responder: Responder, prompts: Environment, *, deterministic: bool
) -> Producer[Critique, Gaps | ModelUsage]:
    async def criticize(given: Critique) -> AsyncIterator[Gaps | ModelUsage]:
        prompt = prompts.get_template("critique.j2").render(
            question=question, findings=given.findings
        )
        reply = await responder.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        yield Gaps(note=reply.text.strip() or "(no gaps named)")

    body = on_failure(criticize, emit=_critique_failed)
    return Producer(body, (Gaps, ModelUsage), deterministic=deterministic)


def _synthesizer(
    question: str, responder: Responder, prompts: Environment, *, deterministic: bool
) -> Producer[Synthesize, Synthesis | ModelUsage]:
    async def synthesize(given: Synthesize) -> AsyncIterator[Synthesis | ModelUsage]:
        prompt = prompts.get_template("synthesize.j2").render(
            question=question, findings=given.findings, gaps=given.gaps
        )
        reply = await responder.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        yield Synthesis(text=reply.text.strip() or "(empty synthesis)")

    body = on_failure(synthesize, emit=_synthesis_failed)
    return Producer(body, (Synthesis, ModelUsage), deterministic=deterministic)


class ResearchSweep(Topology):
    def __init__(
        self,
        question: str,
        documents: Sequence[Document],
        *,
        reader: Responder,
        critic: Responder,
        synthesizer: Responder,
        prompts: Environment,
        deterministic: bool = False,
    ) -> None:
        if not documents:
            raise ValueError("`documents` is empty: there is nothing to sweep")
        reading = _reader(question, reader, prompts, deterministic=deterministic)
        criticizing = _critic(question, critic, prompts, deterministic=deterministic)
        synthesizing = _synthesizer(question, synthesizer, prompts, deterministic=deterministic)
        all_read = Join(on=Finding, view=FINDINGS, count=len(documents))
        super().__init__(
            producers=(SEEDER, reading, criticizing, synthesizing),
            views=(FINDINGS,),
            triggers=(
                Trigger(on=ReadRequest, start=reading, input=lambda context: context.event),
                Trigger(
                    on=Finding,
                    start=criticizing,
                    when=Predicate(all_read.ready),
                    input=lambda context: Critique(findings=context[FINDINGS]),
                    policy=Once(),
                ),
                Trigger(
                    on=Gaps,
                    start=synthesizing,
                    input=lambda context: Synthesize(
                        findings=context[FINDINGS], gaps=context.event.note
                    ),
                    policy=Once(),
                ),
            ),
            initial=(Initial(SEEDER, Sweep(documents=tuple(documents))),),
            termination=any_of(threshold_count("Synthesis", 1), quiescence()),
        )
