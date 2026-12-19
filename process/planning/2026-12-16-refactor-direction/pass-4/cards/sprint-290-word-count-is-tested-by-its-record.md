---
id: 290
status: pending
phase: 4
pass_kind: observation
---

# Sprint 290 — word count is tested by its record

## scope

`tests/examples/word_count/test_topology.py` is created. It checks the totals over several documents, what counts as a word, that each document is mapped once, that each word is in one partition, and what `WordCount` refuses.

## prerequisites

- 289 (creates `examples/word_count/topology.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/word_count/topology.py`, as card 289 creates it

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `WordCount`

### Consumes

- the files under `context_files`

### Invariants

- The test runs the real Topology and replaces nothing of the project.

## artifact contract

### Files created

- `tests/examples/word_count/test_topology.py`

### Files modified

- none

### Edits

**`tests/examples/word_count/test_topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the totals a word count records, how it divides the work, and what it refuses."""

import msgspec
import pytest

from examples.word_count import Document, Mapped, Reduced, WordCount
from substrate import RunStatus, read_record


def _recorded(root, event_type):
    return [
        msgspec.convert(frame["payload"], event_type)
        for frame in read_record(root)
        if frame["kind"] == event_type.__name__
    ]


def _totals(root):
    return {
        word: total
        for reduced in _recorded(root, Reduced)
        for word, total in reduced.totals.items()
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

    mapped = [event.document for event in _recorded(tmp_path, Mapped)]
    assert sorted(mapped) == sorted(document.name for document in documents)


async def test_each_word_is_reduced_in_one_partition(tmp_path):
    documents = [Document("first", "a b c d e f"), Document("second", "f e d c b a")]

    await WordCount(documents, partitions=3).run(tmp_path)

    reduced = _recorded(tmp_path, Reduced)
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
```

### Content assertions

- `sh -c 'test "$(grep -cE "^(async )?def test_" tests/examples/word_count/test_topology.py)" -eq 7'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/word_count/test_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/word_count/test_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/word_count/test_topology.py` returns 0

## observation contract

### Input fixtures

- Documents typed in each test, from one to twenty.

### Expected runtime signals

- One `Mapped` for each document and one `Reduced` for each partition.
- The totals the tests name.

## rules

- 10: the test is named for the module it tests.
- 21: each test runs a count as a caller would and reads its record.

## done criteria

The seven tests pass.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
