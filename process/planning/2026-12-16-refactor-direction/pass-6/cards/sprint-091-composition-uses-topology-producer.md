---
id: 091
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 091 — composition uses topology_producer

## scope

The async run tests in `tests/producer/test_composition.py` embed an inner topology through `topology_producer` and `Export`, not `Embedded` or `EmbeddedSubstrate`.

## prerequisites

- Pass 6 src removes `producer/embedded.py` (deck `DECK-src.md`)
- `tests/producer/test_topology_producer.py` (pattern to follow)

## context_files

- `tests/producer/test_composition.py`
- `tests/producer/test_topology_producer.py`
- `src/substrate/producer/topology_producer.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each `async def test_*` that runs an outer topology today still passes with the same assertions on kinds and payloads (modulo export kind strings that already match `OuterTick`, `RunDone`, etc.).

## artifact contract

### Files created

- none

### Files modified

- `tests/producer/test_composition.py`

### Edits

**Imports.** Remove:

```python
from substrate.producer.embedded import Embedded, EmbeddedInput, EmbeddedSubstrate
```

Add:

```python
from pathlib import Path

from substrate.event.lifecycle import RunFinalised
from substrate.producer.topology_producer import Export, topology_producer
```

Keep existing imports of `Producer`, `Topology`, `Initial`, `read_record`, and the rest unless ruff reports them unused after the edit.

**Replace `_around`.** Old:

```python
def _around(inner, given, *, emits=(OuterTick,), name=_Kind.EMBEDDED, **exported):
    producer = Embedded.of(inner, emits, name=name, **(exported or {"exports": {Tick: OuterTick}}))
    return Topology(producers=(producer,), initial=(Initial(producer, given),))
```

New:

```python
def _around(
    inner,
    given,
    *,
    exports: tuple[Export, ...] | None = None,
    name=_Kind.EMBEDDED,
):
    rules = exports or (Export(Tick, OuterTick, lambda tick: OuterTick(n=tick.n)),)
    producer = topology_producer(
        inner,
        rules,
        record_root=lambda inp: Path(inp["inner_root"]) if isinstance(inp, dict) else Path(inp),
        name=name,
    )
    return Topology(producers=(producer,), initial=(Initial(producer, given),))
```

**Nested embed tests** (`test_an_embedded_topology_may_embed_another`, default-export tests): build `exports` tuples with `Export(Tick, MiddleTick, ...)`, `Export(MiddleTick, OuterTick, ...)`, and `Export(RunFinalised, RunDone, lambda _finalised: RunDone())` where the old code passed `default_export=RunDone` to `Embedded.of`; pass those `Export` instances in the `exports=` argument to `_around` instead of `**exported` dicts.

**Parametrized input tests** (`test_an_input_without_a_place...`, `test_a_typed_input_and_a_dict...`): keep `given` values as dicts with `inner_root` or paths; remove `EmbeddedInput` from parametrization—use only `None`, `{}`, `{"inner_root": ""}`, and dicts with a valid `inner_root` string. Drop the `EmbeddedInput` branch and the `typed` parametrization that used `EmbeddedInput`; keep one dict case that matches the old typed case.

Do not edit the synchronous tests at the bottom of the file in this card (card 092).

### Content assertions

- `sh -c '! git grep -n "from substrate.producer.embedded" -- tests/producer/test_composition.py'`
- `sh -c '! git grep -nE "\\bEmbedded\\b|\\bEmbeddedInput\\b|\\bEmbeddedSubstrate\\b" -- tests/producer/test_composition.py'`

Do not grep the substring `embedded`: the file keeps the docstring, `_Kind.EMBEDDED = "embedded"`, and `test_an_embedded_topology_may_embed_another`.
- `grep -q topology_producer tests/producer/test_composition.py`
- `grep -q async def test_only_mapped_kinds_cross_the_boundary tests/producer/test_composition.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/producer/test_composition.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/producer/test_composition.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer/test_composition.py -q -k "not test_the_exports_are_read and not test_a_declaration_names and not test_an_export_may and not test_a_body_that_carries"` returns 0

## observation contract

None.

## rules

- 12: `topology_producer` and `Export` in `producer/topology_producer.py`; same pattern as `tests/producer/test_topology_producer.py`.
- 21: async tests still run through `topology.run` and `read_record`.

## done criteria

Every async test in the file runs without importing `embedded`.

## self-review checklist

- [x] One concept; one file (sync tests deferred to 092).