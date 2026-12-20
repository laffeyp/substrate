# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what the commands share: loading a topology, showing an event and following a run."""

from pathlib import Path

import click
import pytest

from substrate.cli.utils import format_event_line, load_attribute, load_topology
from substrate.event import Event, ProducerRef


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
