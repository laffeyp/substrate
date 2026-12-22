---
id: 135
status: pending
phase: 6
pass_kind: docs
---

# Sprint 135 — draft6 §20 names topology_producer

## scope

`docs/specs/technical_spec/draft6.md` §20 describes fractal composition through `topology_producer` and `Export`, matching `producer/topology_producer.py`, not an inner `Runtime` factory narrative.

## prerequisites

- 132 (§16 rewrite moves §20; identify the section by the heading `## 20. Composition internals`, not by inventory line numbers)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/producer/topology_producer.py`
- `docs/api.md`, composition section if present
- `docs/specs/technical_spec/draft6.md`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- files under `context_files`

### Invariants

- Only `docs/specs/technical_spec/draft6.md` changes.

## artifact contract

### Files created

- none

### Files modified

- `docs/specs/technical_spec/draft6.md`

### Edits

Replace the body under the heading **## 20. Composition internals** (today lines 1033–1048; after card 132 the line numbers move) with:

```markdown
## 20. Composition internals *(normative)*

A nested topology is a `topology_producer`: it takes typed input, runs
`await topology.run(record_root(input), …)` at an inner record root,
tails the inner live record, and yields only kinds listed in its
`exports: tuple[Export[Inner, Out], …]`. Each `Export` pairs an inner
event Struct, an outer Struct, and `translate: Callable[[Inner], Out]`.
The Producer's `export_map` property is `{recorded_kind(inner): outer.__name__}`
for manifest projection. Unmapped kinds — including every inner
`substrate.*` lifecycle event — stay on the inner record only.

The outer body polls the inner run with `asyncio.create_task` and
`asyncio.wait` (not `TaskGroup`): an inner `topology.run` task runs
while the body reads new frames from `LiveRecord.read_new`, translates
mapped kinds, and yields outward.
Backpressure is unchanged: outer admission blocks the body's yields,
which stalls reading the inner tail; the inner run is not mutated,
only throttled at the export edge. Inner failure becomes
`EmbeddedRunFailedError` (raised from the body) with the inner `run_id`
and root.

Composition of topologies in one declaration uses `Topology.includes`
(§16), not a separate fragment type.
```

### Content assertions

- `git grep -n 'topology_producer' docs/specs/technical_spec/draft6.md` exits 0
- `git grep -n 'An embedded substrate is a Producer whose factory' docs/specs/technical_spec/draft6.md` exits 1
- `git grep -n 'Topology.includes' docs/specs/technical_spec/draft6.md` exits 0

### Command exit codes

- none (Markdown only)

## observation contract

- omitted

## done criteria

§20 matches `topology_producer` and drops embedded-factory wording.

## notes

Uses `producer.topology_producer.topology_producer`, `Export`, `TopologyProducer`, `LiveRecord`, `producer.exceptions.EmbeddedRunFailedError` (rule 12).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Context includes `topology_producer.py`.
- [x] Signal contract: none — behavior-preserving.
- [x] Gradable assertions.
- [x] One file, one concept.