---
id: 192
status: pending
phase: 6
pass_kind: docs
---

# Sprint 192 — the substrate form documents pass 6 close

## scope

`FORM-substrate.md` states that pass 6 has removed the old forms from the tree (src cards own the tree lines) and its package and layers prose matches card 191's contracts.

## prerequisites

- 191
- 024 (`FORM-substrate.md` target tree matches disk; this card amends package and layers prose, not the tree)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`
- `pyproject.toml`, as card 191 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The target tree block itself is changed only by src cards (checklist F4). This card does not edit the fenced tree under "The target tree".

## artifact contract

### Files created

- none

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`

### Edits

**Opening line** (line 3). Old:

```markdown
*Where every module of substrate goes, under the rules of `standards/python-form.md`, as the code stands at the start of pass 6 (substrate `36196eba`). `tests/test_structure.py` reads the tree below. The supervisor of each pass brings this file up to that pass's target before its cards are written (checklist F4). How pass 1 reached this layout, name by name, is its record: `pass-1/FORM-pass-1.md`.*
```

New: same sentence with `at the close of pass 6` and the substrate commit this card builds on in place of `36196eba`.

**"The package"**, bullets on `runtime/` and `definition.py`. Replace with:

```markdown
- Each part's central module is named for what it holds: `bus/bus.py`, `producer/producer.py`, `view/view.py`, `predicate/predicate.py`, `trigger/trigger.py`. Pass 6 removed the old `definition.py` paths and the `runtime/` package.
```

Delete the bullet that says `` `runtime/` holds only deprecated forms ``.

**"Layers"** (paragraph that begins `The two \`layers\` contracts`). Old closing clause names `producer.embedded` and `substrate.runtime`. New paragraph:

```markdown
The two `layers` contracts in `pyproject.toml` are the statement of them, and `lint-imports` checks them. Building blocks, from the top: `record.projections` | `record.replay`; then `producer.topology_producer` | `topology.join` | `termination.recipes` | `view.standard` | `producer.error_to_event`; then the parts, the record and `topology.runtime`; then `exceptions` : `encoding` : `utils`. The packages beside the core, from the top: `example_topologies` | `substrate_command_line`; then `substrate_testing`; then `substrate_tools`; then `substrate_assays` | `substrate_language_models`; then `substrate`, with `substrate.__main__` → `substrate_command_line` ignored. The `forbidden` contracts beside them keep adapters, topologies, examples and tests out of the library, and files, networks and clocks out of the parts that only declare.
```

**"What pass 6 changes"**, opening paragraph under that heading (line 116). Append after the first sentence:

```markdown
The commits of pass 6 made these removals; the fenced tree under "The target tree" holds only modules that remain, each line changed by the src card that removed or finished the module (checklist F4).
```

### Content assertions

```
git grep -n 'substrate\.runtime\|producer\.embedded' process/planning/2026-12-16-refactor-direction/FORM-substrate.md
```

returns exit 1.

```
git grep -n 'at the close of pass 6' process/planning/2026-12-16-refactor-direction/FORM-substrate.md
```

returns exit 0.

### Command exit codes

- none (Markdown only)

## done criteria

The form's prose matches pass-6 contracts without contradicting the tree src maintains.

## notes

Cross-package: tree line removals are src cards 001–040.

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property of the artifact).
- [x] `context_files` covers everything the Agent needs to read; design canon included if UI-touching; SDK bridge mappings referenced if LLM-integration.
- [x] Signal contract's `Emits` list references only tags in `signals/0.1.json`.
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] If `pass_kind: functional` or `observation`: observation contract is present.
- [x] Sprint sweet spot honored: ≤2 files modified, one concept. (If not, split into a chain.)