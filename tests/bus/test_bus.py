# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that one declared Bus is opened for each run with nothing of another run in it."""

from msgspec import Struct

from substrate.bus import Bus
from substrate.bus.resolution import Emission
from substrate.event import ProducerRef
from substrate.producer.producer import Producer
from substrate.record.record_writer import RecordWriter
from substrate.trigger import Once, Trigger
from substrate.view.standard import kind_count


class Draft(Struct, frozen=True):
    words: int


async def writer(_input):
    yield Draft(words=1)


async def judge(_count):
    yield None


_WRITER = Producer(writer, (Draft,))
_JUDGE = Producer(judge, ())
_DRAFTS = kind_count(Draft)
_BUS = Bus(
    producers=(_WRITER, _JUDGE),
    views=(_DRAFTS,),
    triggers=(
        Trigger(on=Draft, start=_JUDGE, input=lambda context: context[_DRAFTS], policy=Once()),
    ),
)
_INSTANCE = ProducerRef(kind="writer", instance="01W")


def _judged_after_two_drafts(root):
    record = RecordWriter(root)
    opened = _BUS.open(record, admission=8, budget_us=10**9, hysteresis_k=3)
    for words in (1, 2):
        opened.process(Emission(_INSTANCE, Draft(words=words)))
    record.close()
    return [start.input for start in opened.take_starts()]


def test_each_run_folds_and_fires_from_the_beginning(tmp_path):
    first = _judged_after_two_drafts(tmp_path / "first")
    second = _judged_after_two_drafts(tmp_path / "second")

    assert first == second == [1]


def test_a_run_leaves_the_declared_view_as_it_was(tmp_path):
    _judged_after_two_drafts(tmp_path)

    assert _DRAFTS.value() == 0
