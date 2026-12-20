# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A Topology that writes code in chunks and checks each declaration as soon as it is whole."""

from __future__ import annotations

import ast
import asyncio
import tokenize
from collections.abc import AsyncIterator, Iterator, Sequence
from io import StringIO

from jinja2 import Environment
from msgspec import Struct, convert

from substrate import (
    Ctx,
    Event,
    Initial,
    Once,
    Predicate,
    Producer,
    Topology,
    Trigger,
    View,
    ViewName,
    kind_buffer,
)
from substrate_language_models.model_call import ModelRequest, ModelUsage, Responder

CHUNK_CHARS = 10

_DECLARATION_WORDS = frozenset({"async", "class", "def"})
_INDENTATION = {tokenize.INDENT: 1, tokenize.DEDENT: -1}
_BETWEEN_STATEMENTS = frozenset({tokenize.COMMENT, tokenize.NL, tokenize.ENDMARKER})


class CodeChunk(Struct, frozen=True):
    text: str
    is_last: bool


class Declaration(Struct, frozen=True):
    index: int
    source: str


class DeclarationChecked(Struct, frozen=True):
    index: int
    is_valid: bool


class ArtifactReady(Struct, frozen=True):
    declarations: int


class Announce(Struct, frozen=True):
    declarations: tuple[Declaration, ...]


class WrittenCode(Struct, frozen=True):
    unfinished: str = ""
    declared: int = 0
    new: tuple[Declaration, ...] = ()
    is_whole: bool = False


class Statement(Struct):
    first_word: str
    first_line: int
    last_line: int = 0


def _statements_in(code: str) -> tuple[list[Statement], bool]:
    statements: list[Statement] = []
    depth, begins = 0, True
    try:
        for token in tokenize.generate_tokens(StringIO(code).readline):
            if token.type in _INDENTATION:
                depth += _INDENTATION[token.type]
            elif token.type == tokenize.NEWLINE:
                begins = True
                if statements:
                    statements[-1].last_line = token.start[0]
            elif begins and token.type not in _BETWEEN_STATEMENTS:
                begins = False
                if depth == 0 and statements and statements[-1].first_word == "@":
                    statements[-1].first_word = token.string
                elif depth == 0:
                    statements.append(Statement(token.string, first_line=token.start[0]))
    except (tokenize.TokenError, SyntaxError):
        return statements, False
    return statements, True


def _declarations(statements: list[Statement], code: str) -> list[str]:
    lines = StringIO(code).readlines()
    return [
        "".join(lines[statement.first_line - 1 : statement.last_line]).rstrip()
        for statement in statements
        if statement.first_word in _DECLARATION_WORDS
    ]


def _whole_and_unfinished(code: str) -> tuple[list[str], str]:
    statements, _ = _statements_in(code)
    if not statements:
        return [], code
    unfinished = StringIO(code).readlines()[statements[-1].first_line - 1 :]
    return _declarations(statements[:-1], code), "".join(unfinished)


def _ended(unfinished: str) -> list[str]:
    statements, is_readable = _statements_in(unfinished)
    return _declarations(statements, unfinished) if is_readable else [unfinished.strip()]


def _add_chunk(code: WrittenCode, event: Event) -> WrittenCode:
    chunk = convert(event.payload, CodeChunk)
    whole, unfinished = _whole_and_unfinished(code.unfinished + chunk.text)
    if chunk.is_last:
        whole += _ended(unfinished)
    new = enumerate(whole, start=code.declared)
    return WrittenCode(
        unfinished=unfinished,
        declared=code.declared + len(whole),
        new=tuple(Declaration(index=index, source=source) for index, source in new),
        is_whole=chunk.is_last,
    )


def _parses(source: str) -> bool:
    try:
        ast.parse(source)
    except SyntaxError:
        return False
    return True


async def announce(given: Announce, /) -> AsyncIterator[Declaration]:
    for declaration in given.declarations:
        yield declaration


async def check(declaration: Declaration, /) -> AsyncIterator[DeclarationChecked]:
    yield DeclarationChecked(index=declaration.index, is_valid=_parses(declaration.source))


async def publish(artifact: ArtifactReady, /) -> AsyncIterator[ArtifactReady]:
    yield artifact


def model_writing(
    task: str, *, writer: Responder, prompts: Environment, deterministic: bool = False
) -> Producer[None, CodeChunk | ModelUsage]:
    async def write(_: None, /) -> AsyncIterator[CodeChunk | ModelUsage]:
        prompt = prompts.get_template("write.j2").render(task=task)
        reply = await writer.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        starts = range(0, len(reply.text), CHUNK_CHARS)
        for chunk in _chunks([reply.text[start : start + CHUNK_CHARS] for start in starts]):
            yield chunk
            await asyncio.sleep(0)

    return Producer(write, (CodeChunk, ModelUsage), deterministic=deterministic)


def given_writing(chunks: Sequence[str]) -> Producer[None, CodeChunk | ModelUsage]:
    async def write(_: None, /) -> AsyncIterator[CodeChunk | ModelUsage]:
        for chunk in _chunks(chunks):
            yield chunk
            await asyncio.sleep(0)

    return Producer(write, (CodeChunk, ModelUsage), deterministic=True)


def _chunks(texts: Sequence[str]) -> Iterator[CodeChunk]:
    for number, text in enumerate(texts, start=1):
        yield CodeChunk(text=text, is_last=number == len(texts))


ANNOUNCER = Producer(announce, (Declaration,), deterministic=True)
CHECKER = Producer(check, (DeclarationChecked,), deterministic=True)
PUBLISHER = Producer(publish, (ArtifactReady,), deterministic=True)

CODE: View[WrittenCode] = View(
    ViewName("written-code"), WrittenCode, lambda code: code, on=CodeChunk, fold=_add_chunk
)
CHECKS = kind_buffer(DeclarationChecked)


def has_new_declarations(context: Ctx[CodeChunk]) -> bool:
    return bool(context[CODE].new)


def is_whole_and_valid(context: Ctx[DeclarationChecked]) -> bool:
    code, checks = context[CODE], context[CHECKS]
    return (
        code.is_whole
        and len(checks) == code.declared
        and all(checked.is_valid for checked in checks)
    )


class CheckedWriting(Topology):
    def __init__(self, writing: Producer[None, CodeChunk | ModelUsage]) -> None:
        super().__init__(
            producers=(writing, ANNOUNCER, CHECKER, PUBLISHER),
            views=(CODE, CHECKS),
            triggers=(
                Trigger(
                    on=CodeChunk,
                    start=ANNOUNCER,
                    when=Predicate(has_new_declarations),
                    input=lambda context: Announce(declarations=context[CODE].new),
                ),
                Trigger(on=Declaration, start=CHECKER, input=lambda context: context.event),
                Trigger(
                    on=DeclarationChecked,
                    start=PUBLISHER,
                    when=Predicate(is_whole_and_valid),
                    input=lambda context: ArtifactReady(declarations=context[CODE].declared),
                    policy=Once(),
                ),
            ),
            initial=(Initial(writing, None),),
        )
