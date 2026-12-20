# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the typed Topology declaration: imports, mypy checks, frozen fields and Route forms."""

from __future__ import annotations

import dataclasses
import subprocess
import sys
from collections.abc import AsyncIterator, Mapping
from enum import StrEnum
from pathlib import Path

import pytest
from msgspec import Struct

from substrate.event.kinds import TRIGGER_FIRED
from substrate.exceptions import RegistrationError
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.route import Route, Slot
from substrate.termination.recipes import all_completed
from substrate.topology.topology import Fragment, Initial, Topology
from substrate.trigger import Once, Trigger
from substrate.view.standard import kind_buffer
from substrate_language_models.deterministic_responder import DeterministicResponder
from tests.support.typed_ensemble import (
    Candidate,
    Verdict,
    adjudicator,
    ensemble_declared,
    member,
)

_NEGATIVES = Path(__file__).parent / "typed_topology_negatives.py"


@pytest.mark.parametrize(
    "first_module",
    [
        "substrate.predicate.predicate",
        "substrate.trigger.context",
        "substrate.trigger.trigger",
        "substrate.trigger",
    ],
)
@pytest.mark.parametrize("package", ["whole", "isolated"])
def test_trigger_import_orders_and_exports(first_module: str, package: str) -> None:
    source = Path(__file__).resolve().parents[2] / "src"
    script = """
import importlib
import sys
import types
from pathlib import Path

source = Path(sys.argv[1])
sys.path.insert(0, str(source))
isolated = sys.argv[3] == "isolated"
if isolated:
    package = types.ModuleType("substrate")
    package.__path__ = [str(source / "substrate")]
    sys.modules["substrate"] = package

importlib.import_module(sys.argv[2])
facade = importlib.import_module("substrate.trigger")
context = importlib.import_module("substrate.trigger.context")
predicate = importlib.import_module("substrate.predicate.predicate")
trigger = importlib.import_module("substrate.trigger.trigger")
assert Path(context.__file__).resolve() == source / "substrate/trigger/context.py"
assert Path(trigger.__file__).resolve() == source / "substrate/trigger/trigger.py"
expected = {
    "Trigger", "Ctx", "Predicate", "Once", "PerEvent", "PerKey", "WhileTrue",
    "Logical", "WallClock", "Cooldown", "FiringPolicy", "TriggerId",
}
owners = {"Ctx": context, "Predicate": predicate}
assert set(facade.__all__) == expected
for name in expected:
    owner = owners.get(name, trigger)
    value = getattr(facade, name)
    assert value is getattr(owner, name)
    assert facade.__dict__[name] is value
try:
    facade.missing_export
except AttributeError:
    pass
else:
    raise AssertionError("unknown trigger attribute was accepted")
if not isolated:
    import substrate
    for name in expected.intersection(substrate.__all__):
        assert getattr(substrate, name) is getattr(facade, name)
print("staging source import-order and export identities passed")
"""
    proc = subprocess.run(
        [sys.executable, "-I", "-c", script, str(source), first_module, package],
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "staging source import-order and export identities passed" in proc.stdout


def _members() -> Mapping[str, DeterministicResponder]:
    return {
        f"m{i}": DeterministicResponder(seed=i, menu=["Paris", "Lyon", "Nice"]) for i in range(5)
    }


def _judge() -> DeterministicResponder:
    return DeterministicResponder(seed=99, menu=["m0", "m1", "m2"])


@pytest.fixture
def declared() -> Topology:
    return ensemble_declared("q", members=_members(), judge=_judge(), quorum=3)


async def test_one_declaration_runs_twice_and_judges_once_in_each_run(
    tmp_path: Path, declared: Topology
) -> None:
    for name in ("a", "b"):
        await declared.run(tmp_path / name)

        frames = list(read_record(tmp_path / name))
        started = [
            frame["payload"]["trigger_id"] for frame in frames if frame["kind"] == TRIGGER_FIRED
        ]
        assert [frame["kind"] for frame in frames].count("Verdict") == 1
        assert started.count("adjudicate-on-candidate") == 1


@pytest.fixture(scope="module")
def complaints() -> str:
    checked = subprocess.run(
        [sys.executable, "-m", "mypy", "--strict", str(_NEGATIVES)],
        capture_output=True,
        text=True,
    )
    assert checked.returncode != 0
    return checked.stdout + checked.stderr


@pytest.mark.parametrize(
    "complaint",
    [
        'incompatible type "Callable[[Ctx[Candidate]], Wrong]"',
        'has no attribute "memberr"',
        '"__add__" of "tuple"',
        'incompatible type "Callable[[Ctx[Candidate]], Adjudicate]"; '
        'expected "Callable[[Ctx[Candidate]], Wrong]"',
    ],
)
def test_mypy_rejects_a_wiring_mistake(complaints: str, complaint: str) -> None:
    assert complaint in complaints


def test_a_declared_topology_cannot_be_changed(declared: Topology) -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        declared.producers = ()


def test_a_topology_has_every_part_under_its_name(declared: Topology) -> None:
    names = {field.name for field in dataclasses.fields(declared)}

    assert names >= {
        "producers",
        "views",
        "triggers",
        "routes",
        "initial",
        "termination",
        "baseline",
        "external",
    }


def test_the_parts_of_a_declaration_have_the_names_they_derive(declared: Topology) -> None:
    answering = [f"answer-m{number}" for number in range(5)]

    assert [producer.kind for producer in declared.producers] == [*answering, "adjudicate"]
    assert [trigger.id for trigger in declared.triggers] == ["adjudicate-on-candidate"]
    assert [view.wire_name for view in declared.views] == ["kind-buffer-candidate"]


def test_a_topology_gives_its_parts_as_a_fragment(declared: Topology) -> None:
    fragment = declared.as_fragment()

    assert isinstance(fragment, Fragment)
    assert fragment.producers == declared.producers
    assert fragment.triggers == declared.triggers


def test_a_trigger_that_starts_an_undeclared_producer_is_refused(declared: Topology) -> None:
    with pytest.raises(ValueError, match="undeclared producer"):
        dataclasses.replace(declared, producers=declared.producers[:-1])


def test_two_triggers_of_one_id_are_refused(declared: Topology) -> None:
    with pytest.raises(ValueError, match="one id"):
        dataclasses.replace(declared, triggers=declared.triggers * 2)


def test_a_topology_without_an_initial_producer_is_a_part_and_cannot_run(
    declared: Topology,
) -> None:
    part = Topology(views=declared.views, triggers=declared.triggers)

    with pytest.raises(RegistrationError, match="no initial"):
        part.validate()


class Ping(Struct, frozen=True):
    n: int


class Pong(Struct, frozen=True):
    n: int


class Outside(Struct, frozen=True):
    tag: str


async def _ping(_: None, /) -> AsyncIterator[Ping]:
    yield Ping(1)


async def _pong(ping: Ping, /) -> AsyncIterator[Pong]:
    yield Pong(ping.n + 1)


async def test_a_trigger_on_two_events_reads_the_slot_a_route_fills(tmp_path: Path) -> None:
    ping = Producer(_ping, (Ping,), deterministic=True)
    pong = Producer(_pong, (Pong,), deterministic=True)
    seen = Slot(Ping)
    topology = Topology(
        producers=(ping, pong),
        routes=(Route(on=Ping, into=seen, transform=lambda event: event),),
        triggers=(
            Trigger(
                on=(Ping, Pong),
                start=pong,
                when=lambda context: context[seen] is not None and context.seq >= 0,
                input=lambda context: context[seen] or Ping(0),
                policy=Once(),
            ),
        ),
        initial=(Initial(ping, None),),
        external=(Outside,),
        termination=all_completed(),
    )

    result = await topology.run(tmp_path)

    assert result.status == "finalised"
    assert {"Ping", "Pong"} <= {frame["kind"] for frame in read_record(tmp_path)}
    assert [route.into.wire_name for route in topology.routes] == ["ping"]
    assert [trigger.id for trigger in topology.triggers] == ["pong-on-ping-pong"]


class _Side(StrEnum):
    LEFT = "left"


def test_a_namespace_stands_before_the_names_of_a_fragment() -> None:
    fragment = Fragment(producers=(Producer(_ping, (Ping,)),), views=(kind_buffer(Ping),))

    left = fragment.namespaced(_Side.LEFT)

    assert left.producers[0].kind == "left-ping"
    assert left.views[0].wire_name == "left-kind-buffer-ping"


class _Role(StrEnum):
    JUDGE = "judge"


def test_a_producer_is_named_for_its_body_and_its_key() -> None:
    assert adjudicator("q", _judge(), deterministic=True).kind == "adjudicate"
    assert member("m0", "q", _judge(), deterministic=True).kind == "answer-m0"


def test_a_name_that_is_given_takes_the_place_of_the_derived_one() -> None:
    named = dataclasses.replace(adjudicator("q", _judge(), deterministic=True), name=_Role.JUDGE)

    assert named.kind == "judge"


def test_an_event_is_named_for_its_class() -> None:
    assert (Verdict.__name__, Candidate.__name__) == ("Verdict", "Candidate")
