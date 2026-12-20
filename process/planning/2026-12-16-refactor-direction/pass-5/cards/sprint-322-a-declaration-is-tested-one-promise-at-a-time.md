---
id: 322
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 322 — a declaration is tested one promise at a time

## scope

`tests/topology/test_typed_topology.py` checks one promise of a declared Topology in each test, gives its switch by a word and not by a truth value, and names no deprecated path but the `Fragment` it tests. The four mistakes of `typed_topology_negatives.py` have names that say what is wrong.

## prerequisites

- 014 (changes an import)
- 184 (changes two calls)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/topology/test_typed_topology.py`, as card 184 leaves it
- `tests/topology/typed_topology_negatives.py`
- `tests/support/typed_ensemble.py`, as card 184 leaves it

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- No assertion goes. Where one moved is in the notes.
- mypy is given the same four mistakes.

## artifact contract

### Files created

- none

### Files modified

- `tests/topology/test_typed_topology.py`
- `tests/topology/typed_topology_negatives.py`

### Edits

1. **`tests/topology/test_typed_topology.py`**, lines 5–50, from `from __future__` to the signature of the first test. New:

```python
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
```

2. In the script that test runs. Old:

```python
isolated = sys.argv[3] == "True"
```

New:

```python
isolated = sys.argv[3] == "isolated"
```

In its call. Old:

```python
        [sys.executable, "-I", "-c", script, str(source), first_module, str(isolated_package)],
```

New:

```python
        [sys.executable, "-I", "-c", script, str(source), first_module, package],
```

3. From `async def _run(root: Path, topology: object) -> object:` to the line before `def test_a_topology_without_an_initial_producer_is_a_part_and_cannot_run`. New:

```python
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


```

4. In `test_a_topology_without_an_initial_producer_is_a_part_and_cannot_run`. Old:

```python
def test_a_topology_without_an_initial_producer_is_a_part_and_cannot_run() -> None:
    decl = ensemble_declared("q", members=_members(), judge=_judge(), quorum=3)

    part = Topology(views=decl.views, triggers=decl.triggers)
```

New:

```python
def test_a_topology_without_an_initial_producer_is_a_part_and_cannot_run(
    declared: Topology,
) -> None:
    part = Topology(views=declared.views, triggers=declared.triggers)
```

5. From `async def test_route_slot_and_external_translate_and_run` to the end of the file. New:

```python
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
    named = dataclasses.replace(
        adjudicator("q", _judge(), deterministic=True), name=_Role.JUDGE
    )

    assert named.kind == "judge"


def test_an_event_is_named_for_its_class() -> None:
    assert (Verdict.__name__, Candidate.__name__) == ("Verdict", "Candidate")
```

6. **`tests/topology/typed_topology_negatives.py`**, from its imports to the end. New:

```python
from __future__ import annotations

from collections.abc import AsyncIterator

from msgspec import Struct

from substrate.producer.producer import Producer
from substrate.trigger import Trigger
from substrate.view.standard import kind_buffer
from tests.support.typed_ensemble import Adjudicate, Candidate, Verdict


class Wrong(Struct, frozen=True):
    x: int


async def adjudicate(given: Adjudicate, /) -> AsyncIterator[Verdict]:
    yield Verdict("a", "b")


async def take_the_wrong_input(given: Wrong, /) -> AsyncIterator[Verdict]:
    yield Verdict("a", "b")


judge = Producer(adjudicate, (Verdict,))
misled_judge = Producer(take_the_wrong_input, (Verdict,))
candidates = kind_buffer(Candidate)

input_of_another_type = Trigger(on=Candidate, start=judge, input=lambda c: Wrong(1))

misspelled_field = Trigger(
    on=Candidate,
    start=judge,
    input=lambda c: Adjudicate(c[candidates]),
    when=lambda c: c.event.memberr == "x",
)

sum_of_a_view_and_a_number = Trigger(
    on=Candidate,
    start=judge,
    input=lambda c: Adjudicate(c[candidates]),
    when=lambda c: c[candidates] + 1 > 0,
)

producer_that_takes_another_input = Trigger(
    on=Candidate, start=misled_judge, input=lambda c: Adjudicate(c[candidates])
)
```

7. The format: `uv run --locked --extra dev --python 3.12 ruff format tests/topology/test_typed_topology.py tests/topology/typed_topology_negatives.py`.

### Content assertions

- `sh -c '! grep -nE "\.definition import|runtime\.execution|type: ignore|isolated_package" tests/topology/test_typed_topology.py tests/topology/typed_topology_negatives.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/topology/test_typed_topology.py tests/topology/typed_topology_negatives.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select F401,F841,FBT001,SLF001,ANN401,PT011,PLC0415,E402,N801,N802,N806 tests/topology/test_typed_topology.py tests/topology/typed_topology_negatives.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/topology/test_typed_topology.py tests/topology/typed_topology_negatives.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology/test_typed_topology.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 12: one fixture makes the declaration, where five tests made it; the Topology runs itself.
- 14: the switch of the import test is the word `whole` or `isolated`.
- 17: `n1`, `n2`, `n3` and `n5` say what is wrong.
- 21: what one test named "frozen and carries builder fields" held is in four.

## done criteria

Neither file gives `FBT001` a finding, and each test has one promise for its name.

## notes

Where the old assertions are. `test_topology_is_frozen_and_carries_builder_fields`: the four tests from `test_a_declared_topology_cannot_be_changed`. `test_constructor_refuses_malformed_declarations`: the next two, which take the declaration with one part changed, where the old test wrote its five parts out. `test_four_wiring_mistakes_rejected_by_mypy`: one test with four cases, on one run of mypy. `test_pinned_name_has_no_author_string_at_the_site`: the last three; it gave the judge the name it already had, `adjudicate`, and the new test gives another, so that it can fail.

`dataclasses.fields`, `dataclasses.replace` and `FrozenInstanceError` hold as long as the Topology carries its annotation. It goes after pass 6, and the card that takes it out writes these four tests again.

The names of the bodies in the two-event test, `_ping` and `_pong`, give the kinds `ping` and `pong`, so the Trigger's id is `pong-on-ping-pong`, where it was `ponger-on-ping-pong`.

The import test stays one test for each order, because each needs a process of its own.

`Fragment`, `as_fragment` and `external` are old forms, and go with their tests in pass 6.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
