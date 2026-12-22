---
id: 094
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 094 — typed topology includes not external

## scope

Card 093 may leave `test_a_trigger_on_two_events_reads_the_slot_a_route_fills` needing a follow-up once `external=` is gone; this card finishes that test so it still finalises and names routes and triggers, using only declared producers and routes.

## prerequisites

- 093

## context_files

- `tests/topology/test_typed_topology.py` as card 093 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `test_a_trigger_on_two_events_reads_the_slot_a_route_fills` still asserts `result.status == "finalised"` and both Ping and Pong kinds appear.

## artifact contract

### Files created

- none

### Files modified

- `tests/topology/test_typed_topology.py`

### Edits

If card 093 already makes `test_a_trigger_on_two_events_reads_the_slot_a_route_fills` pass without `external=`, make no code change and state that in the commit message body as "no edit; 093 sufficed".

Otherwise, edit only that test’s `Topology(...)` construction so it has no `external=` argument and still runs: the trigger listens to `Ping` and `Pong` produced on the bus by the declared producers and route; remove unused `Outside` if nothing references it.

### Content assertions

- `sh -c '! git grep -n external= tests/topology/test_typed_topology.py'`
- `grep -q test_a_trigger_on_two_events_reads_the_slot_a_route_fills tests/topology/test_typed_topology.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/topology/test_typed_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/topology/test_typed_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology/test_typed_topology.py::test_a_trigger_on_two_events_reads_the_slot_a_route_fills -q` returns 0

## observation contract

None.

## self-review checklist

- [x] Chain card; may be a no-op edit.