---
id: 163
status: pending
phase: 6
pass_kind: docs
---

# Sprint 163 — product F-COMP-1..3 match topology_producer

## scope

In `docs/specs/product_spec/draft8.md`, replace **F-COMP-1**, **F-COMP-2**, and **F-COMP-3** (lines 570–582) so composition is a nested Topology via `topology_producer` and `Export`, not an anonymous embedded substrate instance, matching `src/substrate/producer/topology_producer.py`.

## prerequisites

- 162 (same file; find F-COMP-1 by the requirement id, not by inventory line numbers)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/api.md` (composition surfaces in `topology_producer` / `Export` if named; else `src` paths below)
- `src/substrate/producer/topology_producer.py`
- `src/substrate/producer/producer.py`, `export_map`
- `docs/specs/product_spec/draft8.md`

## signal contract

### Emits

None — documentation. Signal contract: none — behavior-preserving.

### Consumes

- the files under `context_files`

### Invariants

- F-COMP-2 semantics (outer admission blocks exports, inner run not throttled) stay; wording follows the new form.

## artifact contract

### Files created

- none

### Files modified

- `docs/specs/product_spec/draft8.md`

### Steps

Replace lines 570–582 (the three bullets **F-COMP-1** through **F-COMP-3**) with:

```markdown
- **F-COMP-1** A nested Topology runs as a Producer declared with
  `topology_producer`: the inner Topology runs into its own record,
  and each `Export` maps an inner event kind to an outer Struct,
  translated at the boundary. Only exported kinds cross; the inner
  record holds the rest. The Producer's `export_map` records the
  mapping for the run manifest.
- **F-COMP-2** Outer-bus congestion blocks the nested Producer's
  yields at the outer boundary; the inner `Topology.run` is not
  throttled internally.
- **F-COMP-3** Nesting depth is unbounded; each inner run has its own
  writer, admission queue, and record — which is a real per-level RAM
  and task cost. Unbounded depth is a semantic guarantee, not a claim
  that depth is free.
```

### Content assertions

- `sh -c "grep -A3 'F-COMP-1' docs/specs/product_spec/draft8.md | grep -q topology_producer"` returns 0.
- `sh -c "! grep -n 'embedded substrate instance' docs/specs/product_spec/draft8.md"` returns 0 (C11a: must fail on `28293b02` while line 570 still holds the old phrase).

### Command exit codes

No Python files change: no ruff or pytest.

## observation contract

None — documentation only.

## done criteria

F-COMP-1..3 describe `topology_producer` / `Export`; "embedded substrate instance" is gone from those bullets.

## notes

- Conformance check 7 prose at line 713 still says "embedded substrate" until a separate amend; out of this group's scope.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract: none — behavior-preserving.
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; observation contract stated none.
- [x] Sprint sweet spot: one file, one concept (composition requirements).