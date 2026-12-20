---
id: 318
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 318 — an embedded run is tested on its two records

## scope

`tests/producer/test_composition.py` tests the deprecated `Embedded` through what the outer and the inner run record and through the public declaration. It reaches no private name, imports at its top, and makes each embedding in one place.

## prerequisites

- 112 (changes the import of the conformance suite in this file)
- 115 (rewrites the module it imports `BASIC` and `CountReached` from)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/producer/test_composition.py`, as card 112 leaves it
- `src/substrate/producer/embedded.py`
- `src/substrate/producer/exceptions.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- No assertion goes. Where one moved is in the notes.

## artifact contract

### Files created

- none

### Files modified

- `tests/producer/test_composition.py`

### Edits

The whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests a Topology embedded as a Producer: exported kinds, inner records and inner failures."""

from enum import StrEnum

import pytest
from msgspec import Struct

from substrate.event.kinds import (
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    RUN_FINALISED,
    RUN_STARTED,
    TRIGGER_FIRED,
)
from substrate.producer.embedded import Embedded, EmbeddedInput, EmbeddedSubstrate
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.termination.recipes import threshold_count
from substrate.topology.topology import Initial, Topology
from substrate.view.view import View, ViewName
from substrate_testing.conformance.run_checks import BASIC, CountReached


class _Kind(StrEnum):
    EMBEDDED = "embedded"
    EMBEDDED_INNER = "embedded_inner"
    EMBEDDED_MIDDLE = "embedded_mid"


class Tick(Struct, frozen=True):
    n: int


class MiddleTick(Struct, frozen=True):
    n: int


class OuterTick(Struct, frozen=True):
    n: int


class RunDone(Struct, frozen=True):
    pass


async def ticker(_input):
    for n in range(3):
        yield Tick(n=n)


async def failing(_input):
    raise RuntimeError("inner producer boom")
    yield


def _explode(_state, _event):
    raise RuntimeError("inner view exploded")


_TICKER = Producer(ticker, (Tick,))
_FAILING = Producer(failing, (Tick,))
_CLOCK = Topology(
    producers=(_TICKER,),
    initial=(Initial(_TICKER, None),),
    termination=threshold_count(PRODUCER_COMPLETED, 1),
)
_FAILING_PRODUCER = Topology(producers=(_FAILING,), initial=(Initial(_FAILING, None),))
_FAILING_RUN = Topology(
    producers=(_TICKER,),
    views=(View(ViewName("boom"), lambda: None, lambda state: state, on=Tick, fold=_explode),),
    initial=(Initial(_TICKER, None),),
)


def _around(inner, given, *, emits=(OuterTick,), name=_Kind.EMBEDDED, **exported):
    producer = Embedded.of(inner, emits, name=name, **(exported or {"exports": {Tick: OuterTick}}))
    return Topology(producers=(producer,), initial=(Initial(producer, given),))


def _at(root):
    return {"inner_root": str(root)}


async def _outer_frames(topology, tmp_path, **options):
    result = await topology.run(tmp_path / "outer", **options)
    assert result.status == "finalised"
    return list(read_record(tmp_path / "outer"))


def _inner_frames(tmp_path):
    return list(read_record(tmp_path / "inner"))


def _payloads(frames, kind):
    return [frame["payload"] for frame in frames if frame["kind"] == kind]


def _kinds(frames):
    return [frame["kind"] for frame in frames]


async def test_only_mapped_kinds_cross_the_boundary(tmp_path):
    outer = await _outer_frames(_around(_CLOCK, _at(tmp_path / "inner")), tmp_path)

    assert _payloads(outer, "OuterTick") == [{"n": 0}, {"n": 1}, {"n": 2}]
    assert "Tick" not in _kinds(outer)


async def test_the_inner_run_has_a_whole_record_of_its_own(tmp_path):
    outer = await _outer_frames(_around(_CLOCK, _at(tmp_path / "inner")), tmp_path)

    inner = _inner_frames(tmp_path)
    assert (inner[0]["kind"], inner[-1]["kind"]) == (RUN_STARTED, RUN_FINALISED)
    assert "Tick" in _kinds(inner)
    assert [frame["seq"] for frame in inner] == list(range(len(inner)))
    assert inner[0]["payload"]["run_id"] != outer[0]["payload"]["run_id"]


async def test_a_full_outer_bus_slows_what_crosses_and_not_the_inner_run(tmp_path):
    outer = await _outer_frames(_around(_CLOCK, _at(tmp_path / "inner")), tmp_path, admission=1)

    assert _payloads(outer, "OuterTick") == [{"n": 0}, {"n": 1}, {"n": 2}]
    assert _inner_frames(tmp_path)[-1]["kind"] == RUN_FINALISED


async def test_an_inner_producer_that_fails_does_not_fail_the_outer_one(tmp_path):
    outer = await _outer_frames(_around(_FAILING_PRODUCER, _at(tmp_path / "inner")), tmp_path)

    assert PRODUCER_FAILED in _kinds(_inner_frames(tmp_path))
    assert PRODUCER_COMPLETED in _kinds(outer)


async def test_an_inner_run_that_fails_fails_the_outer_producer_and_is_named(tmp_path):
    outer = await _outer_frames(_around(_FAILING_RUN, _at(tmp_path / "inner")), tmp_path)

    (failed,) = _payloads(outer, PRODUCER_FAILED)
    assert failed["inner_run_id"] == _inner_frames(tmp_path)[0]["payload"]["run_id"]


async def test_an_embedded_topology_may_embed_another(tmp_path):
    middle = _around(
        _CLOCK,
        _at(tmp_path / "deep"),
        emits=(MiddleTick,),
        name=_Kind.EMBEDDED_INNER,
        exports={Tick: MiddleTick},
    )
    whole = _around(
        middle, _at(tmp_path / "inner"), name=_Kind.EMBEDDED_MIDDLE, exports={MiddleTick: OuterTick}
    )

    outer = await _outer_frames(whole, tmp_path)

    assert _payloads(outer, "OuterTick") == [{"n": 0}, {"n": 1}, {"n": 2}]
    for name in ("deep", "inner", "outer"):
        assert (tmp_path / name / "manifest.json").exists()


async def test_the_default_export_tells_of_the_end_of_the_inner_run(tmp_path):
    topology = _around(_CLOCK, _at(tmp_path / "inner"), emits=(RunDone,), default_export=RunDone)

    outer = await _outer_frames(topology, tmp_path)

    assert _kinds(outer).count("RunDone") == 1
    assert "Tick" not in _kinds(outer)


async def test_the_default_export_says_nothing_of_a_run_that_failed(tmp_path):
    topology = _around(
        _FAILING_RUN, _at(tmp_path / "inner"), emits=(RunDone,), default_export=RunDone
    )

    outer = await _outer_frames(topology, tmp_path)

    assert _kinds(outer).count(PRODUCER_FAILED) == 1
    assert PRODUCER_EMITTED_INVALID not in _kinds(outer)
    assert "RunDone" not in _kinds(outer)


async def test_the_record_describes_the_exports_once(tmp_path):
    outer = await _outer_frames(_around(_CLOCK, _at(tmp_path / "inner")), tmp_path)

    described = outer[0]["payload"]["topology"]
    (kind,) = described["producer_kinds"]
    assert (kind["kind"], kind["export_map"]) == ("embedded", {"Tick": "OuterTick"})
    assert described["exports"] == {"Tick": "OuterTick"}


@pytest.mark.parametrize("given", [None, {}, {"inner_root": ""}, EmbeddedInput(inner_root="")])
async def test_an_input_without_a_place_for_the_inner_record_fails_the_producer(tmp_path, given):
    outer = await _outer_frames(_around(_CLOCK, given), tmp_path)

    (failed,) = _payloads(outer, PRODUCER_FAILED)
    assert failed["error"].startswith("InnerRootRequiredError")
    assert "inner_root" in failed["error"]
    assert list(tmp_path.glob("**/inner-*")) == []


@pytest.mark.parametrize("typed", [EmbeddedInput, lambda inner_root: {"inner_root": inner_root}])
async def test_a_typed_input_and_a_dict_are_recorded_and_read_alike(tmp_path, typed):
    place = str(tmp_path / "inner")

    outer = await _outer_frames(_around(_CLOCK, typed(inner_root=place)), tmp_path)

    (fired,) = _payloads(outer, TRIGGER_FIRED)
    assert fired["resolved_input"] == {"inner_root": place}
    assert _kinds(outer).count("OuterTick") == 3
    assert _inner_frames(tmp_path)


async def test_a_topology_of_the_conformance_suite_can_be_embedded(tmp_path):
    topology = _around(BASIC, _at(tmp_path / "inner"), exports={CountReached: OuterTick})

    outer = await _outer_frames(topology, tmp_path)

    assert outer[0]["payload"]["topology"]["exports"] == {"CountReached": "OuterTick"}
    assert "OuterTick" in _kinds(outer)
    assert "CountReached" not in _kinds(outer)


async def _tick_outside(_input):
    yield OuterTick(n=0)


class _CountedStarts:
    def __init__(self):
        self.export_map = {"Tick": "OuterTick"}
        self.starts = 0

    def start(self):
        self.starts += 1
        return _tick_outside


def test_the_exports_are_read_from_the_declaration_and_the_body_is_built_once():
    inner = _CountedStarts()
    producer = Embedded(
        body=_tick_outside, emits=(OuterTick,), name=_Kind.EMBEDDED, substrate=inner
    )
    topology = Topology(producers=(producer,), initial=(Initial(producer, None),))

    exports = topology.producers[0].export_map
    starts_before_the_run = inner.starts
    manifest = topology.manifest(topology.bodies_for_run())

    assert exports == manifest.exports == {"Tick": "OuterTick"}
    assert (starts_before_the_run, inner.starts) == (0, 1)


def test_a_body_that_carries_the_old_attribute_exports_nothing():
    async def start(_input):
        yield OuterTick(n=0)

    start.__substrate_export_map__ = {"Tick": "OuterTick"}
    plain = Producer(start, (OuterTick,), name=_Kind.EMBEDDED)
    topology = Topology(producers=(plain,), initial=(Initial(plain, None),))

    (described,) = topology.manifest(topology.bodies_for_run()).producer_kinds

    assert described.export_map is None


def test_a_declaration_names_its_exports_by_kind():
    declaration = EmbeddedSubstrate(_CLOCK, exports={Tick: OuterTick})

    assert declaration.export_map == {"Tick": "OuterTick"}
    assert list(declaration.rules) == ["Tick"]


def test_an_export_may_carry_its_own_transform_beside_the_default_one():
    declaration = EmbeddedSubstrate(
        _CLOCK,
        exports={Tick: (OuterTick, lambda payload: OuterTick(n=payload["n"]))},
        default_export=RunDone,
    )

    assert declaration.export_map == {"Tick": "OuterTick", RUN_FINALISED: "RunDone"}
```

Last, the format: `uv run --locked --extra dev --python 3.12 ruff format tests/producer/test_composition.py`.

### Content assertions

- `sh -c '! grep -nE "\._[a-z]|import _|\.definition import|runtime\.execution|^ +(from|import) " tests/producer/test_composition.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/producer/test_composition.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,PT011 tests/producer/test_composition.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/producer/test_composition.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer/test_composition.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 9: the imports are at the top.
- 12: `_around` makes every embedding, where four tests wrote one out; two Topologies that stood twice stand once.
- 21: the place of the inner record is tested by what the run records. `_inner_root_from_input` was called by its private name.

## done criteria

The tests hold whatever is inside `producer/embedded.py`.

## notes

The old tests and where their assertions are:

- `test_only_mapped_kinds_cross_the_boundary` and `test_inner_record_is_complete_and_independent`: the first two.
- `test_missing_inner_root_is_recorded_not_uncitable` and the refusals of `test_inner_root_from_input_reads_the_typed_field_and_refuses_when_absent`: one test with four inputs. The refusal reaches the record as `InnerRootRequiredError` in the `error` of `ProducerFailed`.
- What that second test read from a typed input and from a dict, and `test_embedded_input_records_the_same_resolved_input_as_the_dict`: the test with two forms of the input, whose inner record is at the place both name.
- `test_inner_failure_surfaces_as_outer_producer_failed_with_run_id` asserted that the outer Producer completes; its new name says so.
- `test_the_declaration_derives_the_wire_map_from_struct_class_keys`: the last two.

`quiescence()` is the policy a Topology has when it is given none, so it is not given. `"embedded_mid"` is a kind in a record and stays.

The module under test is a deprecated form, and goes with its tests in pass 6.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
