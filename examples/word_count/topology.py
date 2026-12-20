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
