# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""R-3 — Code synthesis with overlap, composed (product §8), as frozen ``Topology`` declarations.

A writer Producer streams code in chunks; a checker Producer (the "AST" stand-in) emits a
declaration event from a View on the writer's accumulating buffer when a complete declaration
appears (the chunk-boundary/overlap predicate); a typecheck Producer fires on each complete
declaration WHILE the writer is still streaming. The whole inner pipeline is wrapped as an EMBEDDED
SUBSTRATE that exports only ``ArtifactReady`` onto an OUTER two-stage topology.

Exercises: buffer Views (the checker predicate reads a View over the writer's emitted chunks),
chunk-boundary predicates with overlap (a declaration may span chunks; the predicate fires once per
COMPLETE declaration, not per chunk), composition / export maps (only ArtifactReady crosses the
inner→outer boundary), and ``substrate tail`` (the outer run is followable).

This is a deterministic STAND-IN, not a real toolchain: the "AST" detector is a ``def``-block
splitter over the buffered chunks (no tree-sitter dependency in CI), and the typecheck stage runs a
real but cheap, deterministic ``ast.parse()`` over the accumulated source — emitting ``ok=False`` on
a SyntaxError — so it genuinely checks something while staying reproducible. Swap a real
type/test checker into the typecheck Producer in your own topology; the wiring (a checker firing per
complete declaration as the writer streams) is what R-3 demonstrates.

Converted from the builder-function form at stage 5 of the substrate refactor. The events equal the
pre-conversion builder's under the Golden Master comparator with a derived-name map (only derived
names and ``fingerprint.qualname`` differ). No part is named by an author string: the inner
Producers derive their kinds from their bodies (``write``, ``ast``, ``typecheck``, ``artifact``),
the buffer View is ``buffer-write`` (its Producer), and the outer embedded Producer's kind is pinned
by a closed enum because it is a contract on the composed record.
"""

from __future__ import annotations

import ast
from collections.abc import AsyncIterator
from enum import StrEnum
from typing import Any

from msgspec import Struct

from substrate.kernel.trigger import Once, PerEvent, PerKey
from substrate.termination import all_completed
from substrate.kernel.termination import quiescence
from substrate.views import BufferView
from ...kernel.producer import Producer
from ...kernel.topology import Initial, Topology
from ...kernel.trigger import Trigger
from ...kernel.view import View
from ...kernel.names import ViewName
from ...composition import Embedded, EmbeddedInput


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
    """The outer carrier the inner ``ArtifactReady`` exports to (an OUTER Producer kind may not emit
    a ``substrate.*`` kind, so the export needs an author-named outer Struct)."""

    declarations: int


class _OuterKind(StrEnum):
    """The outer embedded Producer's kind is a contract on the composed record (``substrate tail``
    follows it), so it is pinned by a closed enum rather than derived."""

    CODESYNTH = "codesynth"


# ── inner topology (the composed code-synth pipeline) ──────────────────────────
def _writer(chunks: list[str], deterministic: bool) -> Producer[None, CodeChunk]:
    async def write(_: None, /) -> AsyncIterator[CodeChunk]:
        for c in chunks:
            yield CodeChunk(text=c)

    return Producer(write, (CodeChunk,), deterministic=deterministic)


def _ast_checker(deterministic: bool) -> Producer[dict[str, Any], Declaration]:
    # one Declaration per complete `def ...:` block detected in the accumulated buffer.
    async def ast(inp: dict[str, Any], /) -> AsyncIterator[Declaration]:
        yield Declaration(index=inp["index"], source=inp.get("source", ""))

    return Producer(ast, (Declaration,), deterministic=deterministic)


def _typechecker(deterministic: bool) -> Producer[dict[str, Any], TypecheckOk]:
    async def typecheck(inp: dict[str, Any], /) -> AsyncIterator[TypecheckOk]:
        idx = inp.get("index", 0)
        source = inp.get("source", "")
        # A real but cheap, DETERMINISTIC check: parse the declaration's source. ok=False on a
        # SyntaxError, without running mypy/pytest/a subprocess.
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
    """A stateful PerKey key fn: accumulates the chunk text it has seen (PerKey calls it once per
    matching CodeChunk, in order) and returns the running count of COMPLETE declarations. PerKey
    dedups on this count, so the AST trigger fires once per newly-completed declaration — once when
    the count first reaches 1, once at 2, … — regardless of how many chunks a declaration spanned.
    (PerKey's key fn only sees the event, not the View, so the running buffer is kept here.)"""

    def __init__(self) -> None:
        self._buf = ""

    def __call__(self, event: Any) -> int:
        text = event.payload.get("text", "") if isinstance(event.payload, dict) else ""
        self._buf += text
        return len(_complete_defs([{"text": self._buf}]))


def _complete_defs(buffer_chunks: list[Any]) -> list[str]:
    """The CI chunk-boundary/overlap detector: from the accumulated CodeChunk payloads, return the
    COMPLETE ``def ...:``-headed blocks. A declaration may span chunks (overlap); we join all
    buffered text and split on ``def `` headers, keeping only blocks that have reached the next
    ``def `` or end-of-buffer with a body line — proving the predicate fires once per complete
    declaration, not once per chunk."""
    text = "".join(c.get("text", "") if isinstance(c, dict) else "" for c in buffer_chunks)
    parts = text.split("def ")
    decls: list[str] = []
    for p in parts[1:]:
        block = "def " + p
        # complete = has a colon header AND at least one indented body line
        if ":" in block and "\n " in block:
            decls.append(block.split("def ", 1)[0].join(["def ", p]).strip())
    return decls


def _code_view(writer: Producer[None, CodeChunk]) -> View[list[Any]]:
    """A buffer View over the writer's chunks (the overlap substrate the AST predicate reads):
    as-of-N, it holds every CodeChunk payload appended so far. The name derives from the Producer it
    reads: ``buffer-<writer kind>``."""
    return View(
        ViewName(f"buffer-{writer.kind}"),
        lambda: BufferView(writer.kind),
        lambda v: v,
    )


def codesynth_inner_topology(chunks: list[str], *, deterministic: bool = True) -> Topology:
    """The inner composed pipeline as a frozen declaration: writer → (buffer-View chunk-boundary
    predicate) AST → (PerEvent) typecheck → ArtifactReady on completion."""
    writer = _writer(chunks, deterministic)
    ast_checker = _ast_checker(deterministic)
    typechecker = _typechecker(deterministic)
    artifactor = _artifactor(deterministic)
    code = _code_view(writer)
    return Topology(
        producers=(writer, ast_checker, typechecker, artifactor),
        views=(code,),
        triggers=(
            # chunk-boundary / overlap predicate: fire the AST producer once per NEWLY-complete
            # declaration. PerKey dedups on the declaration COUNT-so-far, so a declaration that
            # spans several chunks fires the AST exactly once — when the chunk that completes it
            # lands — not once per chunk.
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
            # AST -> typecheck (PerEvent per declaration)
            Trigger(
                on=Declaration,
                start=typechecker,
                input=lambda c: {"index": c.event.index, "source": c.event.source},
                policy=PerEvent(),
            ),
            # once a typecheck PASSES (ok), the artifact is ready
            Trigger(
                on=TypecheckOk,
                start=artifactor,
                when=lambda c: c.event.ok,
                input=lambda c: {"declarations": c.event.index + 1},
                policy=Once(),
            ),
        ),
        initial=(Initial(writer, None),),  # the writer is the inner run's initial Producer
        termination=all_completed(),
    )


# ── outer two-stage topology embedding the inner pipeline ──────────────────────
def codesynth_composed_topology(
    chunks: list[str], inner_root: str, *, deterministic: bool = True
) -> Topology:
    """The OUTER topology: a single embedded-substrate Producer running the inner code-synth
    pipeline, exporting ONLY ArtifactReady (composition / export map). The outer run is what
    ``substrate tail`` follows. The export map on the embedded Producer is the single source; the
    manifest derives it automatically."""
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
