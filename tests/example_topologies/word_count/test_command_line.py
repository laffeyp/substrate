# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of the word count counts the files it is given."""

import pytest

from example_topologies.word_count import Mapped, Reduced
from example_topologies.word_count.ci_configuration import DOCUMENTS
from example_topologies.word_count.command_line import main
from example_topologies.recorded_events import recorded


def test_the_files_are_counted_in_the_partitions_named(tmp_path):
    first, second = tmp_path / "first.txt", tmp_path / "second.txt"
    first.write_text("to be or not")
    second.write_text("to be")

    exit_code = main(
        [str(first), str(second), "--partitions", "1", "--root", str(tmp_path / "record")]
    )

    assert exit_code == 0
    assert recorded(tmp_path / "record", Reduced) == [
        Reduced(partition=0, totals={"be": 2, "not": 1, "or": 1, "to": 2})
    ]


def test_without_a_file_the_examples_own_documents_are_counted(tmp_path):
    main(["--root", str(tmp_path)])

    mapped = {event.document for event in recorded(tmp_path, Mapped)}
    assert mapped == {document.name for document in DOCUMENTS}


def test_a_file_that_is_not_there_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit):
        main([str(tmp_path / "missing.txt"), "--root", str(tmp_path / "record")])

    assert "missing.txt" in capsys.readouterr().err


def test_a_file_that_is_not_text_is_a_usage_error(tmp_path, capsys):
    (tmp_path / "image.png").write_bytes(b"\x89PNG")

    with pytest.raises(SystemExit):
        main([str(tmp_path / "image.png"), "--root", str(tmp_path / "record")])

    assert "can't decode byte 0x89" in capsys.readouterr().err
