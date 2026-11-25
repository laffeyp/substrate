# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 365 — the typed declaration pieces beside today's builder.

Proves the card's dual + observation contract:
- the R-1 ensemble, written as a frozen ``Topology`` declaration, runs on the real ``Runtime``
  and produces events equal to the shipped ensemble under card 359's ``all_divergences`` with
  the derived-name map (zero differences);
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

from substrate.api import Once, Runtime, all_completed, all_divergences, read_record
from substrate.declaration import (
    Fragment,
    Initial,
    Producer,
    Route,
    Slot,
    Topology,
    Trigger,
    kind_buffer,
)
from substrate.kernel.topology import TopologyBuilder
from substrate.reference._models import DeterministicResponder

# the pre-conversion R-1 builder (frozen snapshot). At stage 5 (card 373) the shipped
# ``r1_ensemble`` became the declaration, so the builder-function form card 365 compares against
# lives in the frozen snapshot; ``r1_ensemble_declared`` (the declared side) is untouched.
from tests.support.pre373_r1_ensemble import ensemble_topology
from substrate.reference.r1_ensemble_declared import (
    Candidate,
    Verdict,
    adjudicator,
    ensemble_declared,
    member,
)

# The derived-name map: every name that changed because the topology was rewritten onto the
# typed pieces. Producer kinds (members and the adjudicator), the Trigger id, the View name, and
# the two factory qualnames in the RunStarted fingerprint. Each is a genuine old->new rename, so
# after mapping record A's names the two records are identical.
NAME_MAP = {
    "adjudicator": "adjudicate",
    "adjudicate": "adjudicate-on-candidate",
    "candidates": "kind-buffer-candidate",
    "_candidate_factory.<locals>.<lambda>": "member.<locals>.answer",
    "_adjudicator_factory.<locals>.<lambda>": "adjudicator.<locals>.adjudicate",
    **{f"member-m{i}": f"answer-m{i}" for i in range(5)},
}

_NEGATIVES = Path(__file__).with_name("_typed_topology_negatives_365.py")


def _members() -> Mapping[str, DeterministicResponder]:
    return {
        f"m{i}": DeterministicResponder(seed=i, menu=["Paris", "Lyon", "Nice"]) for i in range(5)
    }


def _judge() -> DeterministicResponder:
    return DeterministicResponder(seed=99, menu=["m0", "m1", "m2"])


async def _run(root: Path, topology: object) -> object:
    return await Runtime(root).run(topology)  # type: ignore[arg-type]


async def test_declared_ensemble_equals_shipped_ensemble(tmp_path: Path) -> None:
    """The declaration runs on the real Runtime and its events equal the shipped ensemble's
    under the Golden Master comparator with the derived-name map — zero differences."""
    old_root, new_root = tmp_path / "old", tmp_path / "new"
    r_old = await _run(
        old_root,
        ensemble_topology(
            "Capital of France?",
            members=_members(),
            adjudicator=_judge(),
            quorum=3,
            deterministic=True,
        ),
    )
    r_new = await _run(
        new_root,
        ensemble_declared("Capital of France?", members=_members(), judge=_judge(), quorum=3),
    )
    assert r_old.status == "finalised"  # type: ignore[attr-defined]
    assert r_new.status == "finalised"  # type: ignore[attr-defined]
    assert len(list(read_record(str(old_root)))) == len(list(read_record(str(new_root)))) == 27
    diffs = all_divergences(str(old_root), str(new_root), NAME_MAP)
    assert diffs == [], f"expected zero divergences, got {diffs}"


async def test_declaration_runs_twice(tmp_path: Path) -> None:
    """One declaration runs twice and fires the Once judge both times. The prototype could not:
    it held the live Once, whose _fired leaked. The declaration mints a fresh policy per run."""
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
    """Each of the four wiring mistakes in the negatives module is a mypy --strict error."""
    proc = subprocess.run(
        [sys.executable, "-m", "mypy", "--strict", str(_NEGATIVES)],
        capture_output=True,
        text=True,
    )
    out = proc.stdout + proc.stderr
    assert proc.returncode != 0, f"mypy accepted the negatives:\n{out}"
    # N1: the input mapping returns Wrong, but the started Producer accepts Adjudicate.
    assert 'incompatible type "Callable[[Ctx[Candidate]], Wrong]"' in out, out
    # N2: the predicate reads a misspelled event field.
    assert 'has no attribute "memberr"' in out, out
    # N3: a View value (a tuple) used with +1.
    assert '"__add__" of "tuple"' in out, out
    # N5: the Trigger starts a Producer whose input type differs from the mapping's.
    assert (
        'incompatible type "Callable[[Ctx[Candidate]], Adjudicate]"; '
        'expected "Callable[[Ctx[Candidate]], Wrong]"' in out
    ), out


def test_topology_is_frozen_and_carries_builder_fields() -> None:
    """Topology and Fragment are frozen and carry the declaration fields; names are derived."""
    decl = ensemble_declared("q", members=_members(), judge=_judge(), quorum=3)
    with pytest.raises(dataclasses.FrozenInstanceError):
        decl.producers = ()  # type: ignore[misc]
    frag = decl.as_fragment()
    assert isinstance(frag, Fragment)
    assert frag.producers == decl.producers and frag.triggers == decl.triggers
    # every field of the builder is reachable on the declaration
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
    # names are derived, not typed by the author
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
    """The constructor refuses an undeclared started Producer, a duplicate derived id, and a
    Trigger on a kind nobody emits (unless declared external)."""
    decl = ensemble_declared("q", members=_members(), judge=_judge(), quorum=3)
    # a Trigger that starts a Producer not in the topology
    with pytest.raises(ValueError, match="undeclared producer"):
        Topology(
            producers=decl.producers[:-1],
            views=decl.views,
            triggers=decl.triggers,
            initial=decl.initial,
            termination=decl.termination,
        )
    # two Triggers deriving one id
    t = decl.triggers[0]
    with pytest.raises(ValueError, match="one id"):
        Topology(
            producers=decl.producers,
            views=decl.views,
            triggers=(t, t),
            initial=decl.initial,
            termination=decl.termination,
        )
    # no initial producer
    with pytest.raises(ValueError, match="no initial"):
        Topology(producers=decl.producers, views=decl.views, triggers=decl.triggers)


class Ping(Struct, frozen=True):
    n: int


class Pong(Struct, frozen=True):
    n: int


class Outside(Struct, frozen=True):
    tag: str


async def test_route_slot_and_external_translate_and_run(tmp_path: Path) -> None:
    """The Route, Slot, external-kind and multi-kind forms the ensemble does not exercise
    translate onto the builder and run: a Route stages a typed Ping into a Slot, a Trigger reads
    the slot to start a second Producer, and an external kind is accepted without a Producer."""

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
                on=(Ping, Pong),  # multi-kind subscription
                start=pong,
                when=lambda c: c[seen] is not None and c.seq >= 0,
                input=lambda c: c[seen] or Ping(0),
                policy=Once(),  # fire once; Pong is in the subscription only to exercise multi-kind
            ),
        ),
        initial=(Initial(ping, None),),
        external=(Outside,),  # a kind that would arrive from outside the run
        termination=all_completed(),
    )
    # it translates onto today's builder without error, and the Route/Trigger register
    b = TopologyBuilder()
    topo(b)
    reg = b.build()
    assert [r.slot for r in reg.routes] == ["ping"]
    assert {t.id for t in reg.triggers} == {"ponger-on-ping-pong"}
    # and it runs on the real Runtime
    r = await _run(tmp_path / "rt", topo)
    kinds = [e["kind"] for e in read_record(str(tmp_path / "rt"))]
    assert r.status == "finalised"  # type: ignore[attr-defined]
    assert "Ping" in kinds and "Pong" in kinds


def test_fragment_namespaced_prefixes_derived_names() -> None:
    """namespaced(member) prefixes every piece's derived name by a closed-enum value, so two
    copies of one Fragment compose without colliding."""

    class Part(StrEnum):
        LEFT = "left"

    async def body(_: None, /) -> AsyncIterator[Ping]:
        yield Ping(1)

    frag = Fragment(producers=(Producer(body, (Ping,)),), views=(kind_buffer(Ping),))
    ns = frag.namespaced(Part.LEFT)
    assert ns.producers[0].kind == "left-body"
    assert ns.views[0].wire_name == "left-kind-buffer-ping"


def test_pinned_name_has_no_author_string_at_the_site() -> None:
    """A name that is a contract pins to a closed StrEnum — a typed reference, no string literal
    at the declaration (design review r3, "Names on the record")."""

    class Role(StrEnum):
        ADJUDICATE = "adjudicate"

    pinned = adjudicator("q", _judge(), True)
    assert pinned.kind == "adjudicate"  # derived from the body function `adjudicate`
    repinned = dataclasses.replace(pinned, name=Role.ADJUDICATE)
    assert repinned.kind == "adjudicate"  # and the same when pinned by the enum
    # a derived member kind reflects the body `answer` plus its key
    assert member("m0", "q", _judge(), True).kind == "answer-m0"
    assert Verdict.__name__ == "Verdict" and Candidate.__name__ == "Candidate"
