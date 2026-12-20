# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests how the research sweep reads a document, and that its command sweeps the files named."""

import pytest

from example_topologies.research_sweep import Document, ReadRequest, Synthesis
from example_topologies.research_sweep.ci_configuration import DOCUMENTS
from example_topologies.research_sweep.command_line import MAX_DOCUMENT_CHARS, main, read_document
from example_topologies.recorded_events import recorded


def test_a_document_is_the_name_and_the_text_of_its_file(tmp_path):
    path = tmp_path / "sky.md"
    path.write_text("the sky is blue")

    assert read_document(path) == Document(source="sky.md", content="the sky is blue")


def test_a_long_document_is_cut_and_says_so(tmp_path):
    path = tmp_path / "big.md"
    path.write_text("x" * 2 * MAX_DOCUMENT_CHARS)

    content = read_document(path).content

    assert len(content) < MAX_DOCUMENT_CHARS + 100
    assert content.endswith(f"[big.md truncated at {MAX_DOCUMENT_CHARS} chars]")


def test_a_document_that_does_not_exist_is_an_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        read_document(tmp_path / "nowhere.md")


def test_the_command_sweeps_the_files_it_is_given(tmp_path):
    path = tmp_path / "sky.md"
    path.write_text("the sky is blue")

    assert main(["--question", "which color?", "--root", str(tmp_path / "run"), str(path)]) == 0

    (request,) = recorded(tmp_path / "run", ReadRequest)
    assert request == ReadRequest(index=0, source="sky.md", content="the sky is blue")
    assert len(recorded(tmp_path / "run", Synthesis)) == 1


def test_without_a_file_the_three_short_texts_are_swept(tmp_path):
    main(["--root", str(tmp_path)])

    read = [request.source for request in recorded(tmp_path, ReadRequest)]
    assert read == [document.source for document in DOCUMENTS]
