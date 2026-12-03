# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 464 — `Topology.to_registration()` builds the same `Registration` that
`topology(b); b.build()` builds, for every bundled topology.

The Runtime now drives from `to_registration()`. Byte-identical records need the two structures
to agree field for field. Closures (lowered predicates, factories) cannot be `==`, so they are
compared by identity (`__qualname__`, `__name__`) and by the objects their cells capture, which
is what decides their behaviour.
"""

from __future__ import annotations

import dataclasses
from typing import Any

import msgspec
import pytest

from substrate import api
from substrate.declaration import Embedded, Initial, Producer, Topology
from substrate.kernel.topology import Registration, as_registrable
from substrate.topologies import bundled


class Ping(msgspec.Struct, frozen=True):
    n: int


def _same(a: Any, b: Any, path: str) -> None:
    """Assert `a` and `b` are the same structure; name `path` on a difference."""
    if callable(a) and not isinstance(a, type) and hasattr(a, "__qualname__"):
        assert callable(b), path
        assert a.__qualname__ == b.__qualname__, f"{path}: qualname"
        assert a.__name__ == b.__name__, f"{path}: name"
        ca = [c.cell_contents for c in (getattr(a, "__closure__", None) or ())]
        cb = [c.cell_contents for c in (getattr(b, "__closure__", None) or ())]
        assert len(ca) == len(cb), f"{path}: closure width"
        for i, (x, y) in enumerate(zip(ca, cb, strict=True)):
            _same(x, y, f"{path}.cell{i}")
        da = getattr(a, "__defaults__", None) or ()
        db = getattr(b, "__defaults__", None) or ()
        assert len(da) == len(db), f"{path}: defaults"
        for i, (x, y) in enumerate(zip(da, db, strict=True)):
            _same(x, y, f"{path}.default{i}")
        return
    if isinstance(a, dict):
        assert isinstance(b, dict) and list(a) == list(b), f"{path}: keys {list(a)} vs {list(b)}"
        for k in a:
            _same(a[k], b[k], f"{path}[{k!r}]")
        return
    if isinstance(a, list | tuple):
        assert type(a) is type(b) and len(a) == len(b), f"{path}: length"
        for i, (x, y) in enumerate(zip(a, b, strict=True)):
            _same(x, y, f"{path}[{i}]")
        return
    if dataclasses.is_dataclass(a) and not isinstance(a, type):
        assert type(a) is type(b), f"{path}: type"
        for f in dataclasses.fields(a):
            _same(getattr(a, f.name), getattr(b, f.name), f"{path}.{f.name}")
        return
    if isinstance(a, msgspec.Struct):
        assert type(a) is type(b), f"{path}: type"
        for name in a.__struct_fields__:
            _same(getattr(a, name), getattr(b, name), f"{path}.{name}")
        return
    if hasattr(a, "__dict__") and not isinstance(a, type) and not isinstance(a, int | str):
        assert type(a) is type(b), f"{path}: type"
        # a View / policy instance minted fresh per registration: same class, same fields
        assert vars(a).keys() == vars(b).keys(), f"{path}: attrs"
        for k in vars(a):
            _same(vars(a)[k], vars(b)[k], f"{path}.{k}")
        return
    assert a == b, f"{path}: {a!r} != {b!r}"


def _via_builder(topo: Topology) -> Registration:
    b = api.TopologyBuilder()
    topo(b)
    return b.build()


_BUILDER_FUNCTION_TOPOLOGIES = frozenset({"session", "daily"})


def _via_builder_fn(fn: Any) -> Registration:
    b = api.TopologyBuilder()
    fn(b)
    return b.build()


def _assert_equal(topo: Topology) -> tuple[Registration, Registration]:
    direct = topo.to_registration()
    built = _via_builder(topo)
    _same(direct, built, "reg")
    assert direct.has_wall_clock_cooldown == built.has_wall_clock_cooldown
    return direct, built


@pytest.mark.parametrize("key", bundled.names())
def test_bundled_topology_registration_equal(key: str) -> None:
    topo = bundled.BUNDLED[key]()
    if not isinstance(topo, Topology):
        # `session` and `daily` are builder functions (`ci_session_topology` wraps the session
        # topology with builder calls), not declarations: the Runtime reads them through the
        # builder-function adapter, which runs the very builder path compared against here.
        assert key in _BUILDER_FUNCTION_TOPOLOGIES, f"{key}: unexpected {type(topo)}"
        assert callable(topo)
        assert not hasattr(topo, "to_registration")
        reg = as_registrable(topo).to_registration()
        assert list(reg.producer_kinds) == list(_via_builder_fn(topo).producer_kinds)
        return
    direct, built = _assert_equal(topo)
    assert list(direct.producer_kinds) == list(built.producer_kinds)
    assert [t.id for t in direct.triggers] == [t.id for t in built.triggers]
    assert [r.id for r in direct.routes] == [r.id for r in built.routes]
    assert direct.initials == built.initials
    assert direct.baseline == built.baseline


def test_bundled_set_is_the_eighteen() -> None:
    assert len(bundled.names()) == 18


async def _body(_i: Ping) -> Any:  # pragma: no cover - never run
    yield Ping(0)


def _stateful() -> Topology:
    def make() -> Any:
        async def tool(_i: Ping) -> Any:  # pragma: no cover - never run
            yield Ping(1)

        return tool

    p = Producer(_body, (Ping,), name=None, state=make)
    return Topology(producers=(p,), initial=(Initial(p, Ping(0)),))


def test_stateful_factory_hands_back_one_body_per_run() -> None:
    topo = _stateful()
    direct = topo.to_registration()
    (kind,) = direct.producer_kinds
    factory = direct.producer_kinds[kind].factory
    assert factory() is factory()
    # a second run mints its own body
    again = topo.to_registration().producer_kinds[kind].factory
    assert again() is not factory()
    _assert_equal(topo)


def test_embedded_registration_equal_with_export_map() -> None:
    inner = _stateful()
    emb: Embedded[Any, Any] = Embedded.of(inner, (Ping,), exports={Ping: Ping})
    topo = Topology(producers=(emb,), initial=(Initial(emb, Ping(0)),))
    direct, built = _assert_equal(topo)
    assert direct.producer_kinds[emb.kind].export_map == {"Ping": "Ping"}
    assert built.producer_kinds[emb.kind].export_map == {"Ping": "Ping"}
