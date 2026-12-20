---
id: 289
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 289 — word count is a map, a shuffle and a reduce

## scope

The package `examples/word_count/` is created with `topology.py`, which holds `WordCount`: one Producer maps each document to the counts of its words, all at once; when every document is mapped, one shuffles the counts into partitions by word; and one reduces each partition to totals. The package's face names the class, its events and `Document`.

## prerequisites

- 006 (creates `examples/`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 4
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `process/planning/2026-12-16-refactor-direction/pass-4/CHUNKS.md`, "What holds in every group"
- `src/substrate/view/standard.py`, `kind_buffer` and `kind_count`
- `tests/topology/test_run.py`, the pattern of a named Topology

## signal contract

### Emits

- no tag of the vocabulary; the example's own events are `Mapped`, `Shuffled` and `Reduced`

### Consumes

- the files under `context_files`

### Invariants

- No partition is reduced before every document is mapped.
- A word is in one partition, the same one in every run and on every machine.
- The module reads no file; it is handed the text of each document.

## artifact contract

### Files created

- `examples/word_count/__init__.py`
- `examples/word_count/topology.py`

### Files modified

- none

### Edits

**`examples/word_count/__init__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Word count, the textbook map and reduce, as a Topology."""

from .topology import Document, Mapped, Reduced, Shuffled, WordCount

__all__ = ["Document", "Mapped", "Reduced", "Shuffled", "WordCount"]
```

**`examples/word_count/topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Counts the words of many documents at once, as a map, a shuffle and a reduce."""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from collections.abc import AsyncIterator, Sequence
from zlib import crc32

from msgspec import Struct

from substrate import (
    Ctx,
    Initial,
    Predicate,
    Producer,
    Topology,
    Trigger,
    kind_buffer,
    kind_count,
)


class Document(Struct, frozen=True):
    name: str
    text: str


class Mapped(Struct, frozen=True):
    document: str
    counts: dict[str, int]


class ShuffleInput(Struct, frozen=True):
    partitions: int
    mapped: tuple[Mapped, ...]


class Shuffled(Struct, frozen=True):
    partition: int
    counts: dict[str, list[int]]


class Reduced(Struct, frozen=True):
    partition: int
    totals: dict[str, int]


async def map_document(document: Document) -> AsyncIterator[Mapped]:
    words = re.findall(r"\w+", document.text.lower())
    yield Mapped(document=document.name, counts=Counter(words))


async def shuffle(given: ShuffleInput) -> AsyncIterator[Shuffled]:
    partitions: list[defaultdict[str, list[int]]] = [
        defaultdict(list) for _ in range(given.partitions)
    ]
    for mapped in given.mapped:
        for word, count in mapped.counts.items():
            partitions[crc32(word.encode()) % given.partitions][word].append(count)
    for number, counts in enumerate(partitions):
        yield Shuffled(partition=number, counts=counts)


async def reduce_partition(shuffled: Shuffled) -> AsyncIterator[Reduced]:
    totals = {word: sum(counts) for word, counts in shuffled.counts.items()}
    yield Reduced(partition=shuffled.partition, totals=totals)


class WordCount(Topology):
    def __init__(self, documents: Sequence[Document], partitions: int) -> None:
        if not documents:
            raise ValueError("there is no document to count")
        if partitions < 1:
            raise ValueError(f"there must be at least one partition, not {partitions}")
        mapper = Producer(map_document, (Mapped,), deterministic=True)
        shuffler = Producer(shuffle, (Shuffled,), deterministic=True)
        reducer = Producer(reduce_partition, (Reduced,), deterministic=True)
        mapped = kind_buffer(Mapped)
        mapped_count = kind_count(Mapped)
        are_all_mapped: Predicate[Ctx[Mapped]] = Predicate(
            lambda context: context[mapped_count] == len(documents)
        )
        shuffle_all = Trigger(
            on=Mapped,
            start=shuffler,
            when=are_all_mapped,
            input=lambda context: ShuffleInput(partitions=partitions, mapped=context[mapped]),
        )
        reduce_each = Trigger(on=Shuffled, start=reducer, input=lambda context: context.event)
        super().__init__(
            producers=(mapper, shuffler, reducer),
            views=(mapped, mapped_count),
            triggers=(shuffle_all, reduce_each),
            initial=tuple(Initial(mapper, document) for document in documents),
        )
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.word_count import Document, WordCount; WordCount([Document('a', 'b')], partitions=2).validate()"`
- `sh -c '! grep -nE "\bAny\b|dataclass|\bhash\(|when=lambda" examples/word_count/topology.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/word_count` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/word_count` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/word_count/topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/word_count` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 290 observes the Topology: its totals, its partitions and the documents it maps.

## rules

- 11: what a word is, is known to `map_document`; which partition a word is in, to `shuffle`.
- 12: `Counter`, `defaultdict`, `re` and `zlib.crc32` of the standard library; `Predicate`, `kind_buffer` and `kind_count` of substrate.
- 13: the known problem is MapReduce, and its three phases keep their names.
- 14: each body does one phase; the two refusals come first.
- 15: the class shows its own `__init__`, sets no attribute, and is ready to run once constructed.
- 16: every Producer's input is a frozen Struct.
- 20: the run owns the Producers; they share no state, and each hands its result on as an event.

## done criteria

`WordCount(documents, partitions=2)` is a valid Topology that starts one mapper for each document.

## notes

The algorithm is that of Dean and Ghemawat, "MapReduce: Simplified Data Processing on Large Clusters" (2004), whose first example is this one: map, partition by a hash of the key modulo the number of partitions, reduce each key's list of values to its sum. `map_document` adds up the words of its own document, which the paper calls the combiner.

`hash()` of a `str` differs in each Python process unless `PYTHONHASHSEED` is set, so the partition comes from `crc32`, which does not.

The words are found as the Python documentation does it for `collections.Counter`: `re.findall(r'\w+', text.lower())`.

The run ends when nothing is left to do, which is the Topology's default policy.

`Join` would hold the wait for the mappers as well, but it reads and groups every `Mapped` at each event, and a Predicate has 100 microseconds (`BUDGET_US`). The count of a kind costs the same however long the documents are.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in the next card.
- [x] Two files, one concept.
