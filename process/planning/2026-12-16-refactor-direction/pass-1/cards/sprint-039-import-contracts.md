# Sprint 039 — the import contracts name the new shared modules and errors modules

---
id: 039
status: pending
phase: 1
pass_kind: architecture
---

## scope

`pyproject.toml`'s `layers` contract gains a bottom layer, `substrate.exceptions : substrate.encoding : substrate.utils`, and names `substrate.producer.exceptions` and `substrate.record.exceptions` in the layer above. The three `forbidden` contracts that name `substrate._support` as a source name the three shared modules beside it, and the first of them, "core implementations remain closed to helpers and higher layers", also names the two errors modules. The checkable property: `lint-imports` keeps all eight contracts with the new modules under them.

## prerequisites

- 005, 010, 031, 036, 038

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Layers"
- `pyproject.toml`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no contract is loosened: no name leaves a contract and `ignore_imports` stays empty
- `substrate._support` stays in the contracts until the closing cards remove the package

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`

### Edits

Line 197, old:

```toml
  "substrate._support : substrate.bus : substrate.trigger.context : substrate.event : substrate.predicate.definition : substrate.producer.definition : substrate.record.blobstore : substrate.record.framing : substrate.record.inputs : substrate.record.live : substrate.record.locking : substrate.record.read_model : substrate.record.record_reader : substrate.record.record_writer : substrate.record.sidecar : substrate.route : substrate.runtime : substrate.termination.policy : substrate.topology.builder : substrate.topology.definition : substrate.topology.registration : substrate.trigger.definition : substrate.view.definition",
```

New:

```toml
  "substrate._support : substrate.bus : substrate.event : substrate.route : substrate.trigger.context : substrate.trigger.definition : substrate.predicate.definition : substrate.producer.definition : substrate.producer.exceptions : substrate.view.definition : substrate.termination.policy : substrate.topology.builder : substrate.topology.definition : substrate.topology.registration : substrate.record.exceptions : substrate.record.blobstore : substrate.record.framing : substrate.record.inputs : substrate.record.live : substrate.record.locking : substrate.record.read_model : substrate.record.record_reader : substrate.record.record_writer : substrate.record.sidecar : substrate.runtime",
  "substrate.exceptions : substrate.encoding : substrate.utils",
```

Lines 204–206 of the file before this card, old:

```toml
source_modules = [
  "substrate._support",
  "substrate.bus",
```

New:

```toml
source_modules = [
  "substrate._support",
  "substrate.exceptions",
  "substrate.encoding",
  "substrate.utils",
  "substrate.producer.exceptions",
  "substrate.record.exceptions",
  "substrate.bus",
```

Line 253 of the file before this card, old:

```toml
source_modules = ["substrate.producer", "substrate.event", "substrate.bus", "substrate.view", "substrate.predicate", "substrate.trigger.definition", "substrate.route", "substrate.trigger.context", "substrate.topology", "substrate.termination", "substrate.runtime", "substrate.record", "substrate._support", "substrate.producer.embedded", "substrate.topology.join", "substrate.view.standard", "substrate.producer.failure", "substrate.record.replay", "substrate.installation.home", "substrate.evaluation.assay_format", "substrate.conformance"]
```

New:

```toml
source_modules = ["substrate.producer", "substrate.event", "substrate.bus", "substrate.view", "substrate.predicate", "substrate.trigger.definition", "substrate.route", "substrate.trigger.context", "substrate.topology", "substrate.termination", "substrate.runtime", "substrate.record", "substrate._support", "substrate.exceptions", "substrate.encoding", "substrate.utils", "substrate.producer.embedded", "substrate.topology.join", "substrate.view.standard", "substrate.producer.failure", "substrate.record.replay", "substrate.installation.home", "substrate.evaluation.assay_format", "substrate.conformance"]
```

Line 260 of the file before this card, old:

```toml
source_modules = ["substrate.producer", "substrate.event", "substrate.bus", "substrate.view", "substrate.predicate", "substrate.trigger.definition", "substrate.route", "substrate.trigger.context", "substrate.topology", "substrate.termination", "substrate.runtime", "substrate.record", "substrate._support", "substrate.producer.embedded", "substrate.topology.join", "substrate.view.standard", "substrate.producer.failure", "substrate.record.replay", "substrate.installation.home", "substrate.evaluation.assay_format", "substrate.conformance", "substrate.models", "substrate.tools", "substrate.topologies", "substrate.cli"]
```

New:

```toml
source_modules = ["substrate.producer", "substrate.event", "substrate.bus", "substrate.view", "substrate.predicate", "substrate.trigger.definition", "substrate.route", "substrate.trigger.context", "substrate.topology", "substrate.termination", "substrate.runtime", "substrate.record", "substrate._support", "substrate.exceptions", "substrate.encoding", "substrate.utils", "substrate.producer.embedded", "substrate.topology.join", "substrate.view.standard", "substrate.producer.failure", "substrate.record.replay", "substrate.installation.home", "substrate.evaluation.assay_format", "substrate.conformance", "substrate.models", "substrate.tools", "substrate.topologies", "substrate.cli"]
```

### Content assertions

- `grep -qxF '  "substrate.exceptions : substrate.encoding : substrate.utils",' pyproject.toml` returns 0
- `sh -c 'test "$(grep -c "\"substrate.exceptions\"" pyproject.toml)" = 3'` returns 0
- `sh -c 'test "$(grep -cE "^  \"substrate\.(producer|record)\.exceptions\",$" pyproject.toml)" = 2'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The contracts name every module the form's layers name, and `lint-imports` keeps them all.

## notes

The cards before this one need no change to `pyproject.toml`: a contract that does not yet name a module does not fail, and `bus`, `event`, `route` and `runtime` are named as packages, which covers their new modules. This one card names the rest, so each of those cards stays at two files. The closing cards take `substrate._support` out.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
