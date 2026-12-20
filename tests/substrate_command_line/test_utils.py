# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what the commands share: loading a topology, showing an event and following a run."""

import asyncio
from pathlib import Path

import click
import pytest
from msgspec import Struct

from substrate.bus.phase import RunStatus
from substrate_command_line.utils import (
    EXIT_CONFIG,
    EXIT_LOCKED,
    EXIT_SIGINT,
    exit_on_failure,
    follow_run,
    format_event_line,
    load_attribute,
    load_topology,
)
from substrate.event import Event, ProducerRef
from substrate.exceptions import BusLockedError, RegistrationError
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.topology.topology import Initial, Topology


class Note(Struct, frozen=True):
    text: str


async def write(topic):
    yield Note(text=topic)


_WRITER = Producer(write, (Note,))
_ESSAY = Topology(producers=(_WRITER,), initial=(Initial(_WRITER, "tides"),))


def test_a_module_named_twice_is_loaded_once(tmp_path: Path) -> None:
    module = tmp_path / "module.py"
    module.write_text("class Approved:\n    pass\n")

    first = load_attribute(f"{module}:Approved")
    second = load_attribute(f"{module}:Approved")

    assert first is second


def test_an_attribute_that_is_no_topology_is_refused(tmp_path: Path) -> None:
    module = tmp_path / "module.py"
    module.write_text("topology = 3\n")

    with pytest.raises(click.ClickException, match="is of type int, not a Topology"):
        load_topology(f"{module}:topology")


def test_a_topology_that_is_not_named_is_refused() -> None:
    with pytest.raises(click.ClickException, match="--topology-module is required"):
        load_topology(None)


def test_a_reference_without_an_attribute_is_refused() -> None:
    with pytest.raises(click.ClickException, match="expected path/to/module.py:attribute"):
        load_topology("debate")


def test_an_event_line_gives_its_seq_its_kind_its_producer_and_its_fields() -> None:
    event = Event(
        seq=4,
        kind="Note",
        schema="Note@1",
        producer=ProducerRef(kind="write", instance="01J"),
        t=0.5,
        payload={"text": "tides", "schemas": {"Note": {}}},
    )

    line = format_event_line(event)

    assert line.split() == ["seq=4", "Note", "producer=write[01J]", "text=tides"]


async def test_a_followed_run_prints_the_events_of_the_application(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    result = await follow_run(_ESSAY.run(tmp_path), tmp_path, lifecycle=False)

    (printed,) = capsys.readouterr().err.splitlines()
    assert result.status is RunStatus.FINALISED
    assert printed.split()[1] == "Note"
    assert "text=tides" in printed
    assert "substrate.RunFinalised" not in printed


async def test_a_followed_run_prints_its_lifecycle_when_it_is_asked_to(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    result = await follow_run(_ESSAY.run(tmp_path), tmp_path, lifecycle=True)

    printed = capsys.readouterr().err
    kinds = [line.split()[1] for line in printed.splitlines()]
    assert result.status is RunStatus.FINALISED
    assert "text=tides" in printed
    assert "substrate.RunFinalised" in printed
    assert kinds == [frame["kind"] for frame in read_record(tmp_path)]


async def test_a_followed_run_passes_on_its_error(tmp_path: Path) -> None:
    with pytest.raises(RegistrationError, match="no initial producer"):
        await follow_run(Topology().run(tmp_path), tmp_path, lifecycle=False)


async def test_an_interrupted_run_prints_every_event_it_recorded(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    written = asyncio.Event()

    async def write_and_wait(topic):
        yield Note(text=topic)
        yield Note(text=f"more on {topic}")
        written.set()
        await asyncio.Event().wait()

    writer = Producer(write_and_wait, (Note,))
    essay = Topology(producers=(writer,), initial=(Initial(writer, "tides"),))
    following = asyncio.create_task(follow_run(essay.run(tmp_path), tmp_path, lifecycle=True))
    await written.wait()

    following.cancel()
    with pytest.raises(asyncio.CancelledError):
        await following

    printed = [line.split()[0] for line in capsys.readouterr().err.splitlines()]
    recorded = [f"seq={frame['seq']}" for frame in read_record(tmp_path)]
    assert len(recorded) > 1
    assert printed == recorded


@pytest.mark.parametrize(
    ("failure", "code", "line"),
    [
        (KeyboardInterrupt(), EXIT_SIGINT, ""),
        (click.ClickException("no module"), EXIT_CONFIG, "[config] no module\n"),
        (BusLockedError("held"), EXIT_LOCKED, "[lock] held\n"),
        (RegistrationError("no part"), EXIT_CONFIG, "[config] RegistrationError: no part\n"),
    ],
)
def test_a_failure_leaves_with_its_exit_code_and_the_record_root(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    failure: BaseException,
    code: int,
    line: str,
) -> None:
    with pytest.raises(SystemExit) as leaving, exit_on_failure(tmp_path):
        raise failure

    printed = capsys.readouterr()
    assert leaving.value.code == code
    assert (printed.out, printed.err) == (f"{tmp_path}\n", line)


def test_a_module_in_a_package_may_import_its_own_package(tmp_path):
    package = tmp_path / "garden"
    package.mkdir()
    (package / "__init__.py").write_text("")
    (package / "seeds.py").write_text("COUNT = 3\n")
    module = package / "beds.py"
    module.write_text("from garden.seeds import COUNT\n")

    assert load_attribute(f"{module}:COUNT") == 3
