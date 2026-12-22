---
id: 191
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 191 — import contracts name no deleted module

## scope

`pyproject.toml` import-linter contracts name only modules that still exist after pass 6: no `substrate.runtime` package, no `*.definition` modules, no `topology.builder`, no `producer.embedded` or `producer.failure`.

## prerequisites

- 040 (`DECK-src.md`; the fourteen deprecated modules are gone)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Layers"
- `pyproject.toml`, as card 040 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `lint-imports` passes on the finished tree; no deleted module path appears in any contract.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`

### Edits

**`pyproject.toml`**, contract `building blocks: preserve the mapped dependency layers`, the `layers` list.

1. Second layer. Old:

```toml
  "substrate.producer.embedded | substrate.producer.topology_producer | substrate.topology.join | substrate.termination.recipes | substrate.view.standard | substrate.producer.error_to_event",
```

New:

```toml
  "substrate.producer.topology_producer | substrate.topology.join | substrate.termination.recipes | substrate.view.standard | substrate.producer.error_to_event",
```

2. Third layer. Old (one line):

```toml
  "substrate.bus : substrate.event : substrate.route : substrate.trigger.context : substrate.trigger.definition : substrate.trigger.trigger : substrate.predicate.definition : substrate.predicate.predicate : substrate.producer.definition : substrate.producer.producer : substrate.producer.exceptions : substrate.producer.input_producer : substrate.producer.start : substrate.producer.supervisor : substrate.trigger.firing : substrate.view.definition : substrate.view.view : substrate.termination.policy : substrate.termination.terminator : substrate.topology.at_rest : substrate.topology.builder :substrate.topology.definition : substrate.topology.run_result : substrate.topology.run_start : substrate.topology.runtime : substrate.topology.topology : substrate.record.exceptions : substrate.record.blobstore : substrate.record.framing : substrate.record.inputs : substrate.record.live : substrate.record.locking : substrate.record.read_model : substrate.record.record_reader : substrate.record.record_writer : substrate.record.sidecar : substrate.record.utils : substrate.runtime",
```

New:

```toml
  "substrate.bus : substrate.event : substrate.route : substrate.trigger.context : substrate.trigger.trigger : substrate.predicate.predicate : substrate.producer.producer : substrate.producer.exceptions : substrate.producer.input_producer : substrate.producer.start : substrate.producer.supervisor : substrate.trigger.firing : substrate.view.view : substrate.termination.policy : substrate.termination.terminator : substrate.topology.at_rest : substrate.topology.run_result : substrate.topology.run_start : substrate.topology.runtime : substrate.topology.topology : substrate.record.exceptions : substrate.record.blobstore : substrate.record.framing : substrate.record.inputs : substrate.record.live : substrate.record.locking : substrate.record.read_model : substrate.record.record_reader : substrate.record.record_writer : substrate.record.sidecar : substrate.record.utils",
```

**`pyproject.toml`**, contract `core implementations remain closed to helpers and higher layers`, `source_modules`. Remove these entries wherever they appear as their own quoted string:

- `substrate.runtime`
- `substrate.topology.builder`
- `substrate.topology.definition`
- `substrate.view.definition`
- `substrate.predicate.definition`
- `substrate.producer.definition`
- `substrate.trigger.definition`

**`pyproject.toml`**, `forbidden_modules` of that same contract. Remove:

- `substrate.producer.embedded`

**`pyproject.toml`**, contracts `general computation imports no adapters…` and `production code imports no test support`, each `source_modules` list. Remove:

- `substrate.runtime`
- `substrate.trigger.definition`
- `substrate.producer.embedded`

### Content assertions

```
git grep -nP 'substrate\.(runtime|producer\.(definition|embedded|failure)|view\.definition|predicate\.definition|trigger\.definition|topology\.(builder|definition))' -- pyproject.toml
```

returns exit 1 (no matches).

### Command exit codes

From the repository root:

- `uv run --locked --extra dev --python 3.12 ruff check pyproject.toml` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check pyproject.toml` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0

## done criteria

Import contracts describe the pass-6 module graph only.

## notes

Card 192 updates the matching paragraph in `FORM-substrate.md`.

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property of the artifact).
- [x] `context_files` covers everything the Agent needs to read; design canon included if UI-touching; SDK bridge mappings referenced if LLM-integration.
- [x] Signal contract's `Emits` list references only tags in `signals/0.1.json`.
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] If `pass_kind: functional` or `observation`: observation contract is present.
- [x] Sprint sweet spot honored: ≤2 files modified, one concept. (If not, split into a chain.)