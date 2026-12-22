---
id: 092
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 092 — composition topology producer rest

## scope

The remaining synchronous tests in `tests/producer/test_composition.py` no longer mention `Embedded` or `EmbeddedSubstrate`; export-map behavior is asserted on `topology_producer` producers and plain `Producer` declarations.

## prerequisites

- 091

## context_files

- `tests/producer/test_composition.py` as card 091 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `test_a_body_that_carries_the_old_attribute_exports_nothing` still passes on a plain `Producer`.

## artifact contract

### Files created

- none

### Files modified

- `tests/producer/test_composition.py`

### Edits

**Remove** these test functions entirely (they name only the deleted embedding API):

- `test_the_exports_are_read_from_the_declaration_and_the_body_is_built_once`
- `test_a_declaration_names_its_exports_by_kind`
- `test_an_export_may_carry_its_own_transform_beside_the_default_one`

**`test_a_body_that_carries_the_old_attribute_exports_nothing`:** keep unchanged except ensure it uses `Producer` and `topology.manifest` as today.

**Add** one test replacing export-map coverage on the declaration object:

```python
def test_topology_producer_carries_export_map_from_its_exports():
    inner = _CLOCK
    rules = (Export(Tick, OuterTick, lambda tick: OuterTick(n=tick.n)),)
    producer = topology_producer(
        inner,
        rules,
        record_root=lambda inp: Path(inp["inner_root"]),
        name=_Kind.EMBEDDED,
    )
    topology = Topology(producers=(producer,), initial=(Initial(producer, {"inner_root": "/tmp/x"}),))
    manifest = topology.manifest(topology.bodies_for_run())
    assert producer.export_map == manifest.exports == {"Tick": "OuterTick"}
```

(Adjust path to a `tmp_path` fixture only if needed; a string root is fine for manifest-only assertion.)

### Content assertions

- `sh -c '! git grep -nE "Embedded|EmbeddedSubstrate|EmbeddedInput" tests/producer/test_composition.py'`
- `grep -q test_topology_producer_carries_export_map tests/producer/test_composition.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/producer/test_composition.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/producer/test_composition.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer/test_composition.py -q` returns 0

## observation contract

None.

## rules

- C12: removed tests named only `EmbeddedSubstrate` / `Embedded` declaration helpers.

## done criteria

The file is free of embedded imports and names.

## self-review checklist

- [x] Prerequisites quote 091.