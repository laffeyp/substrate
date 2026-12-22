---
id: 131
status: pending
phase: 6
pass_kind: docs
---

# Sprint 131 — draft6 run entry is Topology.run

## scope

`docs/specs/technical_spec/draft6.md` names `Topology.run` as the way to start a run from a declaration, and names `Runtime.run` only as the method on a held `Runtime`; every remaining `Runtime.run(topology)` / `TopologyBuilder` sentence in the DRAFT 6 changelog, §2, and document history matches that split.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-6/T0.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, pass 6 specs list
- `docs/api.md`, "## The run" and `Topology`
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

1. **"Changes from DRAFT 5"** (lines 17–33). Replace the sentence that begins `a topology is a frozen` through `not a factory function executed against a TopologyBuilder (§2, §16)` with:

```markdown
**Changes from DRAFT 5** (design-amendment pass, boundary refactor
sequence stage 2, 2026-11-24): a topology is a frozen, validated
`Topology` declaration run by `await topology.run(record_root, …)`,
not a factory function executed against a `TopologyBuilder` (§2, §16); a Producer is declared from a
typed `Body[In, Out]` with a typed input, not `start(input: Any)`
(§16); a Trigger is a frozen typed `Trigger[E, In]` referencing its
Producer by object, not the tuple with a `producer_factory` (§16); a
View names what it listens to with `on`, not a separate `Subscription`
value (§16); the typed `Record` read surface returns and the
inspection queries become methods on it, not free `load_record` /
`RunRecord` functions (§14, §16); the import contract lets the CLI
import the named public modules, not only `substrate.api` (§16, §22.5),
because `api.py` retires. The append cycle, record format, replay
levels, constants, and conformance mapping are unchanged.
```

2. **§2 System overview** (line 188). Old:

```markdown
A run begins when `Runtime.run(topology)` takes a frozen, validated
```

New:

```markdown
A run begins when `await topology.run(record_root, …)` takes a frozen, validated
```

3. **Document history, DRAFT 6 bullet** (lines 1199–1202). Old:

```markdown
  validated `Topology` declaration run by `Runtime.run(topology:
  Topology)`, not a factory against a `TopologyBuilder`; a Producer is
```

New:

```markdown
  validated `Topology` declaration run by `topology.run`, not a factory against a `TopologyBuilder`; a Producer is
```

Add as the next line after that bullet (before "Companion to product"):

```markdown
- **Pass 6 alignment (2026-12-21).** §2 and §16: `Topology.run` is the way to run a topology; `Runtime.run` on a constructed `Runtime` starts a run the caller already holds (Parallel Change: callers that need a live first run keep the method until they migrate). `TopologyBuilder`, `Fragment`, `Subscription`, and `ContextBody` drop from the normative API text.
```

### Content assertions

- `git grep -n 'Runtime\.run(topology)' docs/specs/technical_spec/draft6.md` exits 1
- `git grep -n 'A run begins when .await topology.run' docs/specs/technical_spec/draft6.md` exits 0
- `git grep -n 'Topology.run is the way to run a topology' docs/specs/technical_spec/draft6.md` exits 0

### Command exit codes

- none (Markdown only)

## observation contract

- omitted (`pass_kind: docs`)

## done criteria

The technical spec's run entry prose matches `docs/api.md` and `T0.md` for `Topology.run` versus held `Runtime.run`.

## notes

The §16 API block is card 132.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers the spec and `docs/api.md`.
- [x] Signal contract: none — behavior-preserving.
- [x] Artifact contract is gradable.
- [x] Observation contract omitted for docs.
- [x] One file, one concept.