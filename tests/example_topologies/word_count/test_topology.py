# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the totals a word count records, how it divides the work, and what it refuses."""

import pytest

from example_topologies.word_count import Document, Mapped, Reduced, WordCount
from substrate import RunStatus
from example_topologies.recorded_events import recorded


def _totals(root):
    return {
        word: total for reduced in recorded(root, Reduced) for word, total in reduced.totals.items()
    }


async def test_a_word_is_counted_over_all_documents(tmp_path):
    documents = [Document("first", "a b a"), Document("second", "b a c")]

    result = await WordCount(documents, partitions=2).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    assert _totals(tmp_path) == {"a": 3, "b": 2, "c": 1}


async def test_case_and_punctuation_do_not_make_another_word(tmp_path):
    await WordCount([Document("dogs", "Dog, dog. DOG!")], partitions=1).run(tmp_path)

    assert _totals(tmp_path) == {"dog": 3}


async def test_each_document_is_mapped_once(tmp_path):
    documents = [Document(str(number), "word") for number in range(20)]

    await WordCount(documents, partitions=3).run(tmp_path)

    mapped = [event.document for event in recorded(tmp_path, Mapped)]
    assert sorted(mapped) == sorted(document.name for document in documents)


async def test_each_word_is_reduced_in_one_partition(tmp_path):
    documents = [Document("first", "a b c d e f"), Document("second", "f e d c b a")]

    await WordCount(documents, partitions=3).run(tmp_path)

    reduced = recorded(tmp_path, Reduced)
    assert sorted(event.partition for event in reduced) == [0, 1, 2]
    assert sorted(word for event in reduced for word in event.totals) == list("abcdef")


async def test_a_document_without_words_adds_nothing(tmp_path):
    await WordCount([Document("blank", "  \n")], partitions=2).run(tmp_path)

    assert _totals(tmp_path) == {}


def test_no_document_is_refused():
    with pytest.raises(ValueError, match="no document to count"):
        WordCount([], partitions=2)


def test_no_partition_is_refused():
    with pytest.raises(ValueError, match="at least one partition, not 0"):
        WordCount([Document("first", "a")], partitions=0)
