# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what code synthesis checks while code is written, and what leaves the inner run."""

import pytest

from example_topologies.code_synthesis import (
    CodeChunk,
    CodeSynthesis,
    Declaration,
    DeclarationChecked,
    OuterArtifact,
    given_writing,
    model_writing,
)
from example_topologies.code_synthesis.ci_configuration import CODE, TASK
from example_topologies.prompts import prompt_environment
from substrate import read_record
from substrate.event.kinds import RUN_FINALISED
from substrate.event.lifecycle import RunStarted
from substrate_language_models.deterministic_responder import DeterministicResponder
from example_topologies.recorded_events import recorded


async def _run(tmp_path, code=CODE):
    writing = model_writing(
        TASK,
        writer=DeterministicResponder(menu=[code]),
        prompts=prompt_environment("example_topologies.code_synthesis"),
    )
    return await CodeSynthesis(writing, inner_record=tmp_path / "inner").run(tmp_path / "outer")


async def test_only_the_artifact_leaves_the_inner_run(tmp_path):
    result = await _run(tmp_path)

    kinds = [event["kind"] for event in read_record(tmp_path / "outer")]
    assert [kind for kind in kinds if not kind.startswith("substrate.")] == ["OuterArtifact"]
    (started,) = recorded(tmp_path / "outer", RunStarted)
    assert started.topology.exports == {"ArtifactReady": "OuterArtifact"}
    assert result.status == "finalised"


async def test_the_inner_run_has_a_whole_record_of_its_own(tmp_path):
    await _run(tmp_path)

    assert list(read_record(tmp_path / "inner"))[-1]["kind"] == RUN_FINALISED
    assert "".join(chunk.text for chunk in recorded(tmp_path / "inner", CodeChunk)) == CODE


async def test_a_declaration_split_between_chunks_is_announced_whole_and_once(tmp_path):
    await _run(tmp_path)

    assert recorded(tmp_path / "inner", Declaration) == [
        Declaration(index=0, source="def add(a, b):\n    return a + b"),
        Declaration(index=1, source="def mul(a, b):\n    return a * b"),
    ]


async def test_two_declarations_that_one_chunk_completes_are_both_announced(tmp_path):
    await _run(tmp_path, "def a(): pass\ndef b(): pass\n")

    announced = recorded(tmp_path / "inner", Declaration)
    sources = [declaration.source for declaration in announced]
    assert sources == ["def a(): pass", "def b(): pass"]


SHAPES = {
    "a signature over lines": "def add(\n    a: int,\n    b: int,\n) -> int:\n    return a + b",
    "a class": "class Stack:\n    def __init__(self):\n        self.items = []",
    "a decorated function": "@cache\n@traced\ndef add(a, b):\n    return a + b",
    "a comment at the margin": "def add(a, b):\n    total = a + b\n# the sum\n    return total",
    "a text at the margin": 'def usage():\n    return """\nadd a b\ndef is a word\n"""',
}


@pytest.mark.parametrize("declaration", SHAPES.values(), ids=SHAPES)
async def test_a_declaration_of_any_shape_is_announced_whole_and_once(tmp_path, declaration):
    await _run(tmp_path, f"import os\n\n{declaration}\n\n# the second\n{declaration}\n")

    announced = recorded(tmp_path / "inner", Declaration)
    assert [found.source for found in announced] == [declaration] * 2
    assert all(checked.is_valid for checked in recorded(tmp_path / "inner", DeclarationChecked))
    assert recorded(tmp_path / "outer", OuterArtifact) == [OuterArtifact(declarations=2)]


@pytest.mark.parametrize("opening", ["\\\n\n", "    x = 1\n"], ids=["a backslash", "an indent"])
async def test_text_before_the_first_statement_does_not_stop_the_reading(tmp_path, opening):
    result = await _run(tmp_path, f"{opening}def add(a, b):\n    return a + b\n")

    (declaration,) = recorded(tmp_path / "inner", Declaration)
    assert "return a + b" in declaration.source
    assert result.status == "finalised"


async def test_a_declaration_is_checked_before_the_writing_ends(tmp_path):
    await _run(tmp_path, CODE)

    kinds = [event["kind"] for event in read_record(tmp_path / "inner")]
    last_chunk = len(kinds) - 1 - kinds[::-1].index("CodeChunk")
    assert kinds.index("DeclarationChecked") < last_chunk


async def test_the_artifact_counts_every_declaration(tmp_path):
    await _run(tmp_path)

    assert recorded(tmp_path / "outer", OuterArtifact) == [OuterArtifact(declarations=2)]


@pytest.mark.parametrize(
    "broken",
    ["def mul(a, b:\n    return a * b", "def mul(a, b):\n    return 'a * b", "def mul(a, b)\n"],
    ids=["an open bracket", "an open string", "no colon"],
)
async def test_code_that_does_not_parse_is_refused_and_gives_no_artifact(tmp_path, broken):
    await _run(tmp_path, f"def add(a, b):\n    return a + b\n{broken}")

    checks = recorded(tmp_path / "inner", DeclarationChecked)
    assert [checked.is_valid for checked in checks] == [True, False]
    assert recorded(tmp_path / "outer", OuterArtifact) == []


async def test_code_that_is_given_in_chunks_is_checked_as_it_comes(tmp_path):
    chunks = ["def add(a, b):\n", "    return a + b\ndef mul", "(a, b):\n    return a * b\n"]
    synthesis = CodeSynthesis(given_writing(chunks), inner_record=tmp_path / "inner")

    await synthesis.run(tmp_path / "outer")

    assert [chunk.text for chunk in recorded(tmp_path / "inner", CodeChunk)] == chunks
    assert recorded(tmp_path / "outer", OuterArtifact) == [OuterArtifact(declarations=2)]
