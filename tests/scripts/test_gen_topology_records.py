# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the record script finds each CI configuration and writes the records of its runs."""

import pytest
from msgspec import Struct

from scripts.gen_topology_records import RecordSource, chosen_sources, example_sources
from substrate.event.kinds import RUN_FINALISED
from substrate.producer.input_producer import input_producer
from substrate.producer.producer import Producer
from substrate.producer.topology_producer import Export, topology_producer
from substrate.record.record_reader import read_last_envelope
from substrate.termination.policy import quiescence
from substrate.termination.recipes import any_of, pause_await_input
from substrate.topology.topology import Initial, Topology


class Line(Struct, frozen=True):
    text: str


class Approved(Struct, frozen=True):
    by: str


async def write(topic):
    yield Line(text=topic)


_WRITER = Producer(write, (Line,))
_APPROVAL = input_producer(Approved)


def _waits(context):
    return context.counts("Line") == 1 and context.counts("Approved") == 0


async def ordinary(record_root):
    essay = Topology(producers=(_WRITER,), initial=(Initial(_WRITER, "tides"),))
    return await essay.run(record_root)


async def paused_and_resumed(record_root):
    essay = Topology(
        producers=(_WRITER, _APPROVAL),
        initial=(Initial(_WRITER, "tides"),),
        termination=any_of(pause_await_input(_waits, "Approved"), quiescence()),
    )
    await essay.run(record_root, persistent=True)
    return await essay.resume(record_root, Initial(_APPROVAL, Approved(by="ada")))


async def holding_another(record_root):
    inner = Topology(producers=(_WRITER,), initial=(Initial(_WRITER, "tides"),))
    essay = topology_producer(
        inner, (Export(Line, Line, lambda line: line),), record_root=record_root.with_name
    )
    outer = Topology(producers=(essay,), initial=(Initial(essay, "ci_mode_inner.record"),))
    return await outer.run(record_root)


def _records(folder):
    return sorted(path.name for path in folder.glob("*.record"))


def test_each_folder_with_a_ci_configuration_is_a_source(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(tmp_path)
    for name in ("tides", "engine"):
        (tmp_path / "essays" / name).mkdir(parents=True)
    configuration = tmp_path / "essays" / "tides" / "ci_configuration.py"
    configuration.write_text(
        "from pathlib import Path\n\nRECORDS = Path(__file__).parent / 'records'\nRUNS = {}\n"
    )

    sources = example_sources(tmp_path / "essays")

    assert list(sources) == ["essays.tides"]
    assert sources["essays.tides"].folder == tmp_path / "essays" / "tides" / "records"


async def test_a_source_writes_a_finalised_record_for_each_run(tmp_path):
    source = RecordSource(tmp_path, {"ci_mode": ordinary, "approved": paused_and_resumed})

    await source.write(tmp_path)

    assert _records(tmp_path) == ["approved.record", "ci_mode.record"]
    last = [read_last_envelope(tmp_path / name)["kind"] for name in _records(tmp_path)]
    assert last == [RUN_FINALISED, RUN_FINALISED]


async def test_the_lock_of_a_persistent_run_is_not_kept(tmp_path):
    await RecordSource(tmp_path, {"ci_mode": paused_and_resumed}).write(tmp_path)

    assert list(tmp_path.rglob(".lock")) == []


async def test_a_run_that_holds_another_writes_both_records(tmp_path):
    await RecordSource(tmp_path, {"ci_mode": holding_another}).write(tmp_path)

    assert _records(tmp_path) == ["ci_mode.record", "ci_mode_inner.record"]


async def test_rewriting_removes_a_record_that_no_run_writes(tmp_path):
    (tmp_path / "old.record").mkdir()
    (tmp_path / "README.md").write_text("The records of the essay.\n")

    await RecordSource(tmp_path, {"ci_mode": ordinary}).rewrite()

    assert sorted(path.name for path in tmp_path.iterdir()) == ["README.md", "ci_mode.record"]


def test_a_name_without_a_ci_configuration_is_refused():
    with pytest.raises(SystemExit, match="no CI configuration is named nonesuch"):
        chosen_sources(["nonesuch"])
