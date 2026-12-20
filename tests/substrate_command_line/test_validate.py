# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what `substrate validate` counts in a topology that can run, and why it refuses one."""

from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from msgspec import Struct

from substrate.producer.producer import Producer
from substrate.termination.policy import quiescence
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Once, Trigger
from substrate_command_line import main
from substrate_command_line.utils import EXIT_CONFIG, EXIT_OK


class Note(Struct, frozen=True):
    text: str


class Letter(Struct, frozen=True):
    text: str


async def write(topic):
    yield Note(text=topic)


_WRITER = Producer(write, (Note,))


def _rewriting_on(event_type: type[Struct], external: tuple[type[Struct], ...] = ()) -> Topology:
    rewrite = Trigger(
        on=event_type, start=_WRITER, input=lambda context: context.event.text, policy=Once()
    )
    return Topology(
        producers=(_WRITER,),
        initial=(Initial(_WRITER, "tides"),),
        triggers=(rewrite,),
        termination=quiescence(),
        external=external,
    )


complete = _rewriting_on(Note)
with_an_external_event = _rewriting_on(Letter, external=(Letter,))
without_policy = Topology(producers=(_WRITER,), initial=(Initial(_WRITER, "tides"),))
without_initial = Topology()
no_topology = 3

_UNDECLARED_EVENT = """
from msgspec import Struct
from substrate import Initial, Producer, Topology, Trigger


class Note(Struct, frozen=True):
    text: str


class Letter(Struct, frozen=True):
    text: str


async def write(topic):
    yield Note(text=topic)


writer = Producer(write, (Note,))
topology = Topology(
    producers=(writer,),
    initial=(Initial(writer, "tides"),),
    triggers=(Trigger(on=Letter, start=writer, input=lambda context: "rivers"),),
)
"""


def _validate(reference: str) -> Result:
    return CliRunner().invoke(main, ["validate", "--topology-module", reference])


@pytest.mark.parametrize("attribute", ["complete", "with_an_external_event"])
def test_the_parts_of_a_topology_that_can_run_are_counted(attribute: str) -> None:
    result = _validate(f"{__file__}:{attribute}")

    assert result.exit_code == EXIT_OK, result.output
    assert result.stdout.splitlines() == [
        "1 Producer kinds, 1 Triggers, 0 Routes, 0 Views, 1 TerminationPolicy.",
        "[OK] Topology validates.",
    ]


def test_a_missing_termination_policy_is_noted() -> None:
    result = _validate(f"{__file__}:without_policy")

    assert result.exit_code == EXIT_OK, result.output
    assert "0 TerminationPolicy." in result.stdout
    assert "the run defaults to quiescence" in result.stdout


@pytest.mark.parametrize(
    ("attribute", "reason"),
    [
        ("without_initial", "RegistrationError: topology has no initial producer"),
        ("no_topology", "is of type int, not a Topology"),
    ],
)
def test_what_no_run_can_drive_is_refused(attribute: str, reason: str) -> None:
    result = _validate(f"{__file__}:{attribute}")

    assert result.exit_code == EXIT_CONFIG
    assert result.stderr.startswith("[FAIL] ")
    assert reason in result.stderr


def test_a_trigger_on_an_event_nothing_emits_is_refused(tmp_path: Path) -> None:
    module = tmp_path / "undeclared.py"
    module.write_text(_UNDECLARED_EVENT)

    result = _validate(f"{module}:topology")

    assert result.exit_code == EXIT_CONFIG
    assert result.stderr.startswith("[FAIL] ")
    assert "no producer emits Letter" in result.stderr
