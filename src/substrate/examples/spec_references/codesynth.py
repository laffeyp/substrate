# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Reference topology for code synthesis: a checker fires per declaration as the code streams."""

from __future__ import annotations

import ast
from collections.abc import AsyncIterator
from enum import StrEnum
from typing import Any

from msgspec import Struct

from substrate.trigger import Once, PerEvent, PerKey
from substrate.termination.recipes import all_completed
from substrate.termination.policy import quiescence
from substrate.view.standard import BufferView
from substrate.producer.definition import Producer
from substrate.topology.definition import Initial, Topology
from substrate.trigger import Trigger
from substrate.view.definition import View, ViewName
from substrate.producer.embedded import Embedded, EmbeddedInput


class CodeChunk(Struct, frozen=True):
    text: str


class Declaration(Struct, frozen=True):
    index: int
    source: str


class TypecheckOk(Struct, frozen=True):
    index: int
    ok: bool


class ArtifactReady(Struct, frozen=True):
    declarations: int


class OuterArtifact(Struct, frozen=True):
    declarations: int


class _OuterKind(StrEnum):
    CODESYNTH = "codesynth"


def _writer(chunks: list[str], deterministic: bool) -> Producer[None, CodeChunk]:
    async def write(_: None, /) -> AsyncIterator[CodeChunk]:
        for c in chunks:
            yield CodeChunk(text=c)

    return Producer(write, (CodeChunk,), deterministic=deterministic)


def _ast_checker(deterministic: bool) -> Producer[dict[str, Any], Declaration]:
    async def ast(inp: dict[str, Any], /) -> AsyncIterator[Declaration]:
        yield Declaration(index=inp["index"], source=inp.get("source", ""))

    return Producer(ast, (Declaration,), deterministic=deterministic)


def _typechecker(deterministic: bool) -> Producer[dict[str, Any], TypecheckOk]:
    async def typecheck(inp: dict[str, Any], /) -> AsyncIterator[TypecheckOk]:
        idx = inp.get("index", 0)
        source = inp.get("source", "")
        try:
            ast.parse(source)
            ok = True
        except SyntaxError:
            ok = False
        yield TypecheckOk(index=idx, ok=ok)

    return Producer(typecheck, (TypecheckOk,), deterministic=deterministic)


def _artifactor(deterministic: bool) -> Producer[dict[str, Any], ArtifactReady]:
    async def artifact(inp: dict[str, Any], /) -> AsyncIterator[ArtifactReady]:
        yield ArtifactReady(declarations=inp["declarations"])

    return Producer(artifact, (ArtifactReady,), deterministic=deterministic)


class _DeclCountKey:
    def __init__(self) -> None:
        self._buf = ""

    def __call__(self, event: Any) -> int:
        text = event.payload.get("text", "") if isinstance(event.payload, dict) else ""
        self._buf += text
        return len(_complete_defs([{"text": self._buf}]))


def _complete_defs(buffer_chunks: list[Any]) -> list[str]:
    text = "".join(c.get("text", "") if isinstance(c, dict) else "" for c in buffer_chunks)
    parts = text.split("def ")
    decls: list[str] = []
    for p in parts[1:]:
        block = "def " + p
        if ":" in block and "\n " in block:
            decls.append(block.split("def ", 1)[0].join(["def ", p]).strip())
    return decls


def _code_view(writer: Producer[None, CodeChunk]) -> View[list[Any]]:
    return View(
        ViewName(f"buffer-{writer.kind}"),
        lambda: BufferView(writer.kind),
        lambda v: v,
    )


def codesynth_inner_topology(chunks: list[str], *, deterministic: bool = True) -> Topology:
    writer = _writer(chunks, deterministic)
    ast_checker = _ast_checker(deterministic)
    typechecker = _typechecker(deterministic)
    artifactor = _artifactor(deterministic)
    code = _code_view(writer)
    return Topology(
        producers=(writer, ast_checker, typechecker, artifactor),
        views=(code,),
        triggers=(
            Trigger(
                on=CodeChunk,
                start=ast_checker,
                when=lambda c: len(_complete_defs(c[code])) > 0,
                input=lambda c: {
                    "index": len(_complete_defs(c[code])) - 1,
                    "source": _complete_defs(c[code])[-1],
                },
                policy=PerKey(_DeclCountKey()),
            ),
            Trigger(
                on=Declaration,
                start=typechecker,
                input=lambda c: {"index": c.event.index, "source": c.event.source},
                policy=PerEvent(),
            ),
            Trigger(
                on=TypecheckOk,
                start=artifactor,
                when=lambda c: c.event.ok,
                input=lambda c: {"declarations": c.event.index + 1},
                policy=Once(),
            ),
        ),
        initial=(Initial(writer, None),),
        termination=all_completed(),
    )


def codesynth_composed_topology(
    chunks: list[str], inner_root: str, *, deterministic: bool = True
) -> Topology:
    codesynth: Embedded[Any, OuterArtifact] = Embedded.of(
        codesynth_inner_topology(chunks, deterministic=deterministic),
        (OuterArtifact,),
        exports={ArtifactReady: OuterArtifact},
        name=_OuterKind.CODESYNTH,
        deterministic=deterministic,
    )
    return Topology(
        producers=(codesynth,),
        initial=(Initial(codesynth, EmbeddedInput(inner_root=inner_root)),),
        termination=quiescence(),
    )
