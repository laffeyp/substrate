---
id: 093
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 093 — typed topology drops Fragment

## scope

`tests/topology/test_typed_topology.py` removes `Fragment`, `as_fragment`, and assertions on `baseline` and `external` fields that pass 6 deletes from `Topology`.

## prerequisites

- Pass 6 src removes `Fragment`, `Topology.baseline`, and `Topology.external` (deck `DECK-src.md`)

## context_files

- `tests/topology/test_typed_topology.py`
- `tests/topology/test_composition.py` (includes pattern)

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Mypy-negative subprocess tests and `test_one_declaration_runs_twice_and_judges_once_in_each_run` stay.

## artifact contract

### Files created

- none

### Files modified

- `tests/topology/test_typed_topology.py`

### Edits

**Import line 23.** Remove `Fragment` from:

```python
from substrate.topology.topology import Fragment, Initial, Topology
```

so it reads:

```python
from substrate.topology.topology import Initial, Topology
```

**Remove** entirely:

- `test_a_topology_gives_its_parts_as_a_fragment`
- `test_a_namespace_stands_before_the_names_of_a_fragment`

**`test_a_topology_has_every_part_under_its_name`:** delete `"baseline"` and `"external"` from the expected `names` set; keep the other field names the topology still has after src pass 6.

**`test_a_trigger_on_two_events_reads_the_slot_a_route_fills`:** remove `external=(Outside,)`, from the `Topology(...)` call; if the trigger still needs an outside event type, add an `input_producer(Outside)` to `producers` and supply it through a route or initial as the plan’s input-producer pattern requires—or drop `Outside` from the test if it was only listed on `external=` and the run still finalises without it (the assertion is on Ping/Pong kinds).

### Content assertions

- `sh -c '! git grep -n Fragment tests/topology/test_typed_topology.py'`
- `sh -c '! git grep -n as_fragment tests/topology/test_typed_topology.py'`
- `sh -c '! git grep -n external= tests/topology/test_typed_topology.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/topology/test_typed_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/topology/test_typed_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology/test_typed_topology.py -q` returns 0

## observation contract

None.

## self-review checklist

- [x] One file; fragment and deprecated fields.