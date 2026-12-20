---
id: 321
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 321 — the builder is tested behavior by behavior

## scope

`tests/topology/test_builder_equivalence.py` holds one test for each thing `TopologyBuilder` promises, where three tests held them all.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/topology/test_builder_equivalence.py`
- `src/substrate/topology/builder.py`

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

- `tests/topology/test_builder_equivalence.py`

### Edits

The four events at the top stay. From `_TUPLE_FIELDS = ` to the end of the file. New:

```python
_PARTS = ("producers", "views", "triggers", "routes", "initial", "external")


@pytest.fixture
def direct() -> Topology:
    async def source(value: int, /) -> AsyncIterator[Number]:
        yield Number(value)

    async def echo(value: int, /) -> AsyncIterator[Doubled]:
        yield Doubled(value)

    producer = Producer(source, (Number,), deterministic=True)
    consumer = Producer(echo, (Doubled,), deterministic=True)
    numbers = kind_buffer(Number)
    doubled = Slot(int, name="doubled")
    return Topology(
        producers=(producer, consumer),
        views=(numbers,),
        triggers=(
            Trigger(
                on=Number,
                start=consumer,
                when=lambda context: context[numbers] == (context.event,),
                input=lambda context: context[doubled] or 0,
                policy=Once(),
            ),
        ),
        routes=(Route(on=Number, into=doubled, transform=lambda event: event.value * 2),),
        initial=(Initial(producer, 3),),
        external=(Outside,),
        termination=all_completed(),
        baseline={"seed": 3},
    )


def _add_parts(builder: TopologyBuilder, topology: Topology) -> list[tuple[object, object]]:
    adders = (
        builder.add_producer,
        builder.add_view,
        builder.add_trigger,
        builder.add_route,
        builder.add_initial,
        builder.add_external,
    )
    return [
        (part, add(part))
        for add, parts in zip(adders, _PARTS, strict=True)
        for part in getattr(topology, parts)
    ]


@pytest.fixture
def builder(direct: Topology) -> TopologyBuilder:
    builder = TopologyBuilder()
    _add_parts(builder, direct)
    builder.set_termination(direct.termination)
    builder.set_baseline(direct.baseline)
    return builder


def test_the_package_offers_the_builder() -> None:
    assert TopologyBuilder is PackageTopologyBuilder


def test_the_builder_neither_runs_nor_validates(builder: TopologyBuilder) -> None:
    assert not hasattr(builder, "run")
    assert not hasattr(builder, "validate")


def test_adding_a_part_gives_the_part_back(direct: Topology) -> None:
    given_and_returned = _add_parts(TopologyBuilder(), direct)

    assert len(given_and_returned) == 7
    assert all(given is returned for given, returned in given_and_returned)


def test_setting_the_policy_or_the_baseline_gives_the_builder_back(
    builder: TopologyBuilder,
) -> None:
    assert builder.set_termination(quiescence()) is builder
    assert builder.set_baseline({"seed": 3}) is builder


def test_a_built_topology_is_the_declaration_made_of_the_same_parts(
    builder: TopologyBuilder, direct: Topology
) -> None:
    built = builder.build()

    assert type(built) is Topology
    assert built == direct
    assert built.termination is direct.termination
    for name in _PARTS:
        parts = getattr(built, name)
        assert isinstance(parts, tuple)
        assert [id(part) for part in parts] == [id(part) for part in getattr(direct, name)]


def test_two_builds_share_neither_their_tuples_nor_their_baseline(
    builder: TopologyBuilder, direct: Topology,
) -> None:
    first, second = builder.build(), builder.build()

    assert type(first) is Topology
    assert first is not second
    assert first == second == direct
    assert first.termination is second.termination is direct.termination
    assert first.baseline is not second.baseline
    for name in _PARTS:
        expected = getattr(direct, name)
        left, right = getattr(first, name), getattr(second, name)
        assert isinstance(left, tuple) and isinstance(right, tuple)
        assert left is not right
        assert all(
            original is one is two
            for original, one, two in zip(expected, left, right, strict=True)
        )
    first.baseline["seed"] = 7
    assert second.baseline == builder.build().baseline == {"seed": 3}


def test_a_baseline_is_copied_when_it_is_set(builder: TopologyBuilder) -> None:
    baseline = {"seed": 3}
    assert builder.set_baseline(MappingProxyType(baseline)) is builder

    baseline["seed"] = 99

    assert builder.build().baseline == {"seed": 3}


def test_the_last_policy_and_baseline_set_are_built(builder: TopologyBuilder) -> None:
    policy = quiescence()
    builder.set_termination(policy)
    builder.set_baseline({"replacement": 11})

    built = builder.build()

    assert built.termination is policy
    assert built.baseline == {"replacement": 11}


def test_what_is_added_after_a_build_comes_last_in_the_next_and_leaves_it_alone(
    builder: TopologyBuilder, direct: Topology
) -> None:
    earlier, repeated = builder.build(), builder.build()
    earlier.baseline["seed"] = 7
    producer = builder.add_producer(replace(direct.producers[0], key="later"))
    later = {
        "producers": producer,
        "views": builder.add_view(kind_buffer(Doubled)),
        "triggers": builder.add_trigger(replace(direct.triggers[0], namespace="later")),
        "routes": builder.add_route(replace(direct.routes[0], name="later")),
        "initial": builder.add_initial(Initial(producer, 5)),
        "external": builder.add_external(OutsideLater),
    }
    policy = quiescence()
    assert builder.set_termination(policy) is builder
    assert builder.set_baseline({"replacement": 11}) is builder

    expanded = builder.build()

    assert repeated == direct
    assert earlier.termination is repeated.termination is direct.termination
    assert expanded.termination is policy
    assert expanded.baseline == {"replacement": 11}
    assert earlier.baseline == {"seed": 7}
    assert repeated.baseline == direct.baseline == {"seed": 3}
    for name, added in later.items():
        assert getattr(earlier, name) == getattr(repeated, name) == getattr(direct, name)
        assert getattr(expanded, name) == (*getattr(direct, name), added)
        assert getattr(expanded, name)[-1] is added


def test_a_builder_refuses_what_the_topology_refuses(direct: Topology) -> None:
    source, _ = direct.producers
    builder = TopologyBuilder()
    builder.add_producer(source)
    builder.add_trigger(direct.triggers[0])
    builder.add_initial(direct.initial[0])

    with pytest.raises(ValueError, match="starts undeclared producer echo") as refused_directly:
        Topology(producers=(source,), triggers=direct.triggers, initial=direct.initial)
    with pytest.raises(ValueError, match="starts undeclared producer echo") as refused:
        builder.build()

    assert refused.type is refused_directly.type
    assert refused.value.args == refused_directly.value.args


def test_a_builder_that_refused_builds_once_the_missing_part_is_added(direct: Topology) -> None:
    source, echo = direct.producers
    builder = TopologyBuilder()
    builder.add_producer(source)
    builder.add_trigger(direct.triggers[0])
    builder.add_initial(direct.initial[0])
    with pytest.raises(ValueError, match="starts undeclared producer echo"):
        builder.build()

    builder.add_producer(echo)

    assert builder.build().producers == (source, echo)


async def _frames_of(topology: Topology, record_root: Path) -> list[dict[str, object]]:
    result = await topology.run(record_root, budget_us=10_000)
    assert result.status == "finalised"
    return list(read_record(record_root))


async def test_a_built_topology_runs_as_it_was_declared(
    tmp_path: Path, builder: TopologyBuilder
) -> None:
    frames = await _frames_of(builder.build(), tmp_path)

    assert (frames[0]["kind"], frames[-1]["kind"]) == (RUN_STARTED, RUN_FINALISED)
    number, fired, doubled = [
        frame
        for frame in frames
        if frame["kind"] in {"Number", "Doubled"}
        or (frame["kind"] == TRIGGER_FIRED and frame["payload"]["trigger_id"] != "__initial__")
    ]
    assert (number["kind"], number["payload"]) == ("Number", {"value": 3})
    assert number["producer"]["kind"] == "source"
    assert fired["payload"]["trigger_id"] == "echo-on-number"
    assert fired["payload"]["factory"] == "echo"
    assert fired["payload"]["resolved_input"] == 6
    assert (doubled["kind"], doubled["payload"]) == ("Doubled", {"value": 6})
    assert doubled["producer"]["kind"] == "echo"
    assert doubled["producer"]["instance"] == fired["payload"]["instance"]
    assert doubled["producer"]["parent"] == number["producer"]["instance"]


async def test_the_records_of_the_declared_and_the_built_topologies_agree(
    tmp_path: Path, direct: Topology, builder: TopologyBuilder
) -> None:
    declared = await _frames_of(direct, tmp_path / "declared")

    for name in ("built", "built-again"):
        built = await _frames_of(builder.build(), tmp_path / name)
        assert all_divergences(declared, built, {}) == []
        assert [(frame["seq"], frame["schema"]) for frame in built] == [
            (frame["seq"], frame["schema"]) for frame in declared
        ]
```

In the imports from `substrate`, the line `    Runtime,` goes. Last, the format: `uv run --locked --extra dev --python 3.12 ruff format tests/topology/test_builder_equivalence.py`.

### Content assertions

- `sh -c 'test "$(grep -cE "^(async )?def test_" tests/topology/test_builder_equivalence.py)" -eq 13'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/topology/test_builder_equivalence.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select F401,F841,FBT001,SLF001,ANN401,PT011,PLC0415,E402 tests/topology/test_builder_equivalence.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/topology/test_builder_equivalence.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology/test_builder_equivalence.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 21: thirteen tests, each named for one promise. The first of the old ones held nine.
- The code `PT011` finds nothing: each `ValueError` is matched by its text.

## done criteria

A builder that breaks one promise fails one test.

## notes

E5 correction, 2026-12-20: retain both earlier builds' tuple types, distinct tuple identities and original part identities. The expansion case mutates the first build's baseline before changing the builder and adding parts, then checks that both earlier baselines, policies and tuple contents survived, together with the expanded policy and baseline. The mapping-proxy setter still returns the builder. The test count remains thirteen.

Where the old assertions are. Of `test_repeated_builds_snapshot_pieces_and_baseline`: the package's name, `run` and `validate` in the first two tests; what each call gives back in the next two; the equal declaration and the same parts in the fifth; the separate tuples and baselines in the sixth; the copy of the baseline in the seventh; the replaced policy and baseline in the eighth; the parts added later in the ninth. `test_build_uses_topology_validation` is the tenth and the eleventh, and the records are the last two.

The order of the three events is asserted by the order they are read in, because a record is read in the order of `seq`.

`TopologyBuilder`, `Topology.baseline` and `Topology.external` are old forms, and go with these tests in pass 6.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
