---
id: 261
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 261 — describe uses topology_producer

## scope

`tests/topology/test_describe.py` describes a nested topology through `topology_producer` and `Export`, not `Embedded.of`. The export-map assertions stay.

## prerequisites

- Pass 6 src card 020 deletes `src/substrate/producer/embedded.py` (`DECK-src.md`).
- Card 091 shows the `Export` / `topology_producer` pattern (`tests/producer/test_composition.py`).

## context_files

- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/standards/python-form.md`
- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/sdd-kit-3/AGENTS.md`
- `src/substrate/producer/topology_producer.py`
- `tests/producer/test_topology_producer.py` (`test_the_exports_are_described_by_kind`)
- `tests/topology/test_describe.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `test_a_description_names_every_part_of_the_topology`, `test_a_described_schema_leaves_out_descriptions`, and `test_a_producer_with_state_is_described_by_the_body_built_for_the_run` are unchanged.
- `test_an_embedded_topology_is_described_with_its_exports` still asserts `export_map == {"Ping": "Pong"}` and `manifest.exports == {"Ping": "Pong"}`.

## artifact contract

### Files created

- none

### Files modified

- `tests/topology/test_describe.py`

### Edits

**Imports.** Remove:

```python
from typing import Annotated, Any
```

and:

```python
from substrate.producer.embedded import Embedded
```

Add `Annotated` only:

```python
from typing import Annotated
```

Add:

```python
from substrate.producer.topology_producer import Export, topology_producer
```

**`test_an_embedded_topology_is_described_with_its_exports`.** Replace:

```python
    embedded: Embedded[Any, Any] = Embedded.of(inner, (Pong,), exports={Ping: Pong})
    topology = Topology(producers=(embedded,), initial=(Initial(embedded, {}),))
```

with:

```python
    composed = topology_producer(
        inner,
        (Export(Ping, Pong, lambda ping: Pong(n=ping.n)),),
        record_root=lambda _: ".",
    )
    topology = Topology(producers=(composed,), initial=(Initial(composed, {})))
```

The test never runs the inner topology; `record_root` is unused.

### Content assertions

- `sh -c '! git grep -n Embedded -- tests/topology/test_describe.py'`
- `grep -q topology_producer tests/topology/test_describe.py`
- `grep -q 'Export(Ping, Pong' tests/topology/test_describe.py`

C11a on today's tree (commit `43060ff2`): `git grep -n 'from substrate.producer.embedded import Embedded' -- tests/topology/test_describe.py` exits 0 (line 18). The first assertion therefore fails today and passes after the edit.

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/topology/test_describe.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/topology/test_describe.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology/test_describe.py -q` returns 0

Do not run `lint-imports` (no contract change).

## observation contract

None.

## rules

- 12: `topology_producer` and `Export` in `producer/topology_producer.py`; same describe check as `tests/producer/test_topology_producer.py`.
- 21: the test still reads `topology.manifest(topology.bodies_for_run())`.

## done criteria

The file names no `Embedded` and the four describe tests pass.

## notes

S4 overflow. The file is not on `CHUNKS.md`. Coverage R2: after card 020 the import cannot resolve.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Signal contract: none — behavior-preserving.
- [x] Artifact contract is gradable.
- [x] One file, one concept.
