# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A driver adds its own or given code in chunks, each on a navigator's suggestion."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable, Sequence
from enum import StrEnum

from jinja2 import Environment
from msgspec import Struct

from substrate import (
    Ctx,
    Initial,
    Predicate,
    Producer,
    Route,
    Slot,
    Topology,
    Trigger,
    kind_buffer,
)
from substrate_language_models.model_call import ModelRequest, ModelUsage, Responder

_RATIONALE_LENGTH = 120


class CodeChunk(Struct, frozen=True):
    file_path: str
    text: str
    chunk_index: int


class BoundaryKind(StrEnum):
    FUNCTION = "function"


class ChunkBoundary(Struct, frozen=True):
    file_path: str
    kind: BoundaryKind


class Suggestion(Struct, frozen=True):
    file_path: str
    anchor_seq: int
    rationale: str
    suggested_text: str | None = None


class DriverTurn(Struct, frozen=True):
    written: tuple[CodeChunk, ...] = ()
    suggestion: Suggestion | None = None


class NavigatorTurn(Struct, frozen=True):
    chunk: CodeChunk
    written: tuple[CodeChunk, ...]
    anchor_seq: int


class _TriggerName(StrEnum):
    TO_NAVIGATOR = "to-navigator"
    NEXT_CHUNK = "next-chunk"


_CODE = kind_buffer(CodeChunk)
_SUGGESTION = Slot(of=Suggestion)


class PairCoding(Topology):
    def __init__(
        self,
        task: str,
        *,
        driver: Responder,
        navigator: Responder,
        prompts: Environment,
        chunks: int = 3,
        code: Sequence[str] = (),
        file_path: str = "solution.py",
        deterministic: bool = False,
    ) -> None:
        if chunks < 1:
            raise ValueError(f"chunks must be >= 1, got {chunks}")
        drive = Producer(
            _driver(driver, prompts, task, file_path, code),
            (CodeChunk, ChunkBoundary, ModelUsage),
            deterministic=deterministic,
        )
        navigate = Producer(
            _navigator(navigator, prompts), (Suggestion, ModelUsage), deterministic=deterministic
        )
        super().__init__(
            producers=(drive, navigate),
            views=(_CODE,),
            triggers=(
                Trigger(
                    on=CodeChunk,
                    start=navigate,
                    input=_navigator_turn,
                    name=_TriggerName.TO_NAVIGATOR,
                ),
                Trigger(
                    on=Suggestion,
                    start=drive,
                    when=_has_chunks_left(len(code) or chunks),
                    input=_driver_turn,
                    name=_TriggerName.NEXT_CHUNK,
                ),
            ),
            routes=(
                Route(on=Suggestion, into=_SUGGESTION, transform=lambda suggestion: suggestion),
            ),
            initial=(Initial(drive, DriverTurn()),),
        )


def _has_chunks_left(chunks: int) -> Predicate[Ctx[Suggestion]]:
    return Predicate(lambda context: len(context[_CODE]) < chunks)


def _navigator_turn(context: Ctx[CodeChunk]) -> NavigatorTurn:
    return NavigatorTurn(chunk=context.event, written=context[_CODE], anchor_seq=context.seq)


def _driver_turn(context: Ctx[Suggestion]) -> DriverTurn:
    return DriverTurn(written=context[_CODE], suggestion=context[_SUGGESTION])


def _driver(
    responder: Responder, prompts: Environment, task: str, file_path: str, code: Sequence[str]
) -> Callable[[DriverTurn], AsyncIterator[ModelUsage | CodeChunk | ChunkBoundary]]:

    async def drive(turn: DriverTurn) -> AsyncIterator[ModelUsage | CodeChunk | ChunkBoundary]:
        index = len(turn.written)
        prompt = prompts.get_template("drive.j2").render(
            task=task,
            file_path=file_path,
            chunks=[chunk.text for chunk in turn.written],
            suggestion=turn.suggestion.rationale if turn.suggestion else "",
        )
        reply = await responder.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        text = code[index] if code else reply.text
        yield CodeChunk(file_path=file_path, text=text, chunk_index=index)
        yield ChunkBoundary(file_path=file_path, kind=BoundaryKind.FUNCTION)

    return drive


def _navigator(
    responder: Responder, prompts: Environment
) -> Callable[[NavigatorTurn], AsyncIterator[ModelUsage | Suggestion]]:

    async def navigate(turn: NavigatorTurn) -> AsyncIterator[ModelUsage | Suggestion]:
        prompt = prompts.get_template("navigate.j2").render(chunk=turn.chunk.text)
        reply = await responder.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        yield Suggestion(
            file_path=turn.chunk.file_path,
            anchor_seq=turn.anchor_seq,
            rationale=reply.text[:_RATIONALE_LENGTH],
        )

    return navigate
