# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 365 — the typed declaration pieces beside today's builder.

Proves the card's dual + observation contract:
- the four wiring mistakes are each rejected by ``mypy --strict`` (subprocess over the
  non-collected negatives module);
- one declaration runs twice and fires the judge both times (the declaration holds no run
  state: a fresh firing policy is minted per run);
- ``Topology`` / ``Fragment`` are frozen, carry the builder-form fields, derive every name, and
  the constructor refuses malformed declarations;
- the Route, Slot, external-kind, multi-kind and composition forms translate onto the builder.
"""

from __future__ import annotations

import dataclasses
import subprocess
import sys
from collections.abc import AsyncIterator, Mapping
from enum import StrEnum
from pathlib import Path

import pytest
from msgspec import Struct

from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.trigger import Once
from substrate.termination.recipes import all_completed
from substrate.topology.definition import Fragment, Initial, Topology
from substrate.producer.definition import Producer
from substrate.route import Route, Slot
from substrate.trigger import Trigger
from substrate.view.standard import kind_buffer
from substrate.models.deterministic_responder import DeterministicResponder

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
        "substrate.predicate.definition",
        "substrate.trigger.context",
        "substrate.trigger.definition",
        "substrate.trigger",
    ],
)
@pytest.mark.parametrize("isolated_package", [False, True])
def test_trigger_import_orders_and_exports(first_module: str, isolated_package: bool) -> None:
    source = Path(__file__).resolve().parents[2] / "src"
    script = """
import importlib
import sys
import types
from pathlib import Path
from typing import get_args, get_origin

source = Path(sys.argv[1])
sys.path.insert(0, str(source))
isolated = sys.argv[3] == "True"
if isolated:
    package = types.ModuleType("substrate")
    package.__path__ = [str(source / "substrate")]
    sys.modules["substrate"] = package

importlib.import_module(sys.argv[2])
facade = importlib.import_module("substrate.trigger")
context = importlib.import_module("substrate.trigger.context")
predicate = importlib.import_module("substrate.predicate.definition")
definition = importlib.import_module("substrate.trigger.definition")
assert Path(context.__file__).resolve() == source / "substrate/trigger/context.py"
assert Path(definition.__file__).resolve() == source / "substrate/trigger/definition.py"
expected = {
    "Trigger", "Ctx", "Predicate", "Once", "PerEvent", "PerKey", "WhileTrue",
    "Logical", "WallClock", "Cooldown", "FiringPolicy",
}
assert set(facade.__all__) == expected
for name in expected:
    owner = context if name == "Ctx" else predicate if name == "Predicate" else definition
    value = getattr(facade, name)
    assert value is getattr(owner, name)
    assert facade.__dict__[name] is value
arguments, result = get_args(predicate.Predicate.__value__)
assert get_origin(arguments[0]) is context.Ctx
assert result is bool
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
        [sys.executable, "-I", "-c", script, str(source), first_module, str(isolated_package)],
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


async def _run(root: Path, topology: object) -> object:
    return await Runtime(root).run(topology)  # type: ignore[arg-type]


async def test_declaration_runs_twice(tmp_path: Path) -> None:
    decl = ensemble_declared("q", members=_members(), judge=_judge(), quorum=3)
    for name in ("a", "b"):
        root = tmp_path / name
        await _run(root, decl)
        events = list(read_record(str(root)))
        verdicts = sum(1 for e in events if e["kind"] == "Verdict")
        fired = sum(
            1
            for e in events
            if e["kind"] == "substrate.TriggerFired"
            and e["payload"]["trigger_id"] == "adjudicate-on-candidate"
        )
        assert verdicts == 1, f"run {name}: expected one Verdict, got {verdicts}"
        assert fired == 1, f"run {name}: expected the judge to fire once, got {fired}"


def test_four_wiring_mistakes_rejected_by_mypy() -> None:
    proc = subprocess.run(
        [sys.executable, "-m", "mypy", "--strict", str(_NEGATIVES)],
        capture_output=True,
        text=True,
    )
    out = proc.stdout + proc.stderr
    assert proc.returncode != 0, f"mypy accepted the negatives:\n{out}"
    assert 'incompatible type "Callable[[Ctx[Candidate]], Wrong]"' in out, out
    assert 'has no attribute "memberr"' in out, out
    assert '"__add__" of "tuple"' in out, out
    assert (
        'incompatible type "Callable[[Ctx[Candidate]], Adjudicate]"; '
        'expected "Callable[[Ctx[Candidate]], Wrong]"' in out
    ), out


def test_topology_is_frozen_and_carries_builder_fields() -> None:
    decl = ensemble_declared("q", members=_members(), judge=_judge(), quorum=3)
    with pytest.raises(dataclasses.FrozenInstanceError):
        decl.producers = ()  # type: ignore[misc]
    frag = decl.as_fragment()
    assert isinstance(frag, Fragment)
    assert frag.producers == decl.producers and frag.triggers == decl.triggers
    for f in (
        "producers",
        "views",
        "triggers",
        "routes",
        "initial",
        "termination",
        "baseline",
        "external",
    ):
        assert hasattr(decl, f)
    assert [p.kind for p in decl.producers] == [
        "answer-m0",
        "answer-m1",
        "answer-m2",
        "answer-m3",
        "answer-m4",
        "adjudicate",
    ]
    assert [t.id for t in decl.triggers] == ["adjudicate-on-candidate"]
    assert [v.wire_name for v in decl.views] == ["kind-buffer-candidate"]


def test_constructor_refuses_malformed_declarations() -> None:
    decl = ensemble_declared("q", members=_members(), judge=_judge(), quorum=3)
    with pytest.raises(ValueError, match="undeclared producer"):
        Topology(
            producers=decl.producers[:-1],
            views=decl.views,
            triggers=decl.triggers,
            initial=decl.initial,
            termination=decl.termination,
        )
    t = decl.triggers[0]
    with pytest.raises(ValueError, match="one id"):
        Topology(
            producers=decl.producers,
            views=decl.views,
            triggers=(t, t),
            initial=decl.initial,
            termination=decl.termination,
        )
    with pytest.raises(ValueError, match="no initial"):
        Topology(producers=decl.producers, views=decl.views, triggers=decl.triggers)


class Ping(Struct, frozen=True):
    n: int


class Pong(Struct, frozen=True):
    n: int


class Outside(Struct, frozen=True):
    tag: str


async def test_route_slot_and_external_translate_and_run(tmp_path: Path) -> None:

    async def pinger(_: None, /) -> AsyncIterator[Ping]:
        yield Ping(1)

    async def ponger(inp: Ping, /) -> AsyncIterator[Pong]:
        yield Pong(inp.n + 1)

    ping = Producer(pinger, (Ping,), deterministic=True)
    pong = Producer(ponger, (Pong,), deterministic=True)
    seen = Slot(Ping)
    topo = Topology(
        producers=(ping, pong),
        routes=(Route(on=Ping, into=seen, transform=lambda e: e),),
        triggers=(
            Trigger(
                on=(Ping, Pong),
                start=pong,
                when=lambda c: c[seen] is not None and c.seq >= 0,
                input=lambda c: c[seen] or Ping(0),
                policy=Once(),
            ),
        ),
        initial=(Initial(ping, None),),
        external=(Outside,),
        termination=all_completed(),
    )
    reg = topo.to_registration()
    assert [r.slot for r in reg.routes] == ["ping"]
    assert {t.id for t in reg.triggers} == {"ponger-on-ping-pong"}
    r = await _run(tmp_path / "rt", topo)
    kinds = [e["kind"] for e in read_record(str(tmp_path / "rt"))]
    assert r.status == "finalised"  # type: ignore[attr-defined]
    assert "Ping" in kinds and "Pong" in kinds


def test_fragment_namespaced_prefixes_derived_names() -> None:

    class Part(StrEnum):
        LEFT = "left"

    async def body(_: None, /) -> AsyncIterator[Ping]:
        yield Ping(1)

    frag = Fragment(producers=(Producer(body, (Ping,)),), views=(kind_buffer(Ping),))
    ns = frag.namespaced(Part.LEFT)
    assert ns.producers[0].kind == "left-body"
    assert ns.views[0].wire_name == "left-kind-buffer-ping"


def test_pinned_name_has_no_author_string_at_the_site() -> None:

    class Role(StrEnum):
        ADJUDICATE = "adjudicate"

    pinned = adjudicator("q", _judge(), True)
    assert pinned.kind == "adjudicate"
    repinned = dataclasses.replace(pinned, name=Role.ADJUDICATE)
    assert repinned.kind == "adjudicate"
    assert member("m0", "q", _judge(), True).kind == "answer-m0"
    assert Verdict.__name__ == "Verdict" and Candidate.__name__ == "Candidate"
