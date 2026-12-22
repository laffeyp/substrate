---
id: 194
status: pending
phase: 6
pass_kind: docs
---

# Sprint 194 — the api page describes Topology without old fields

## scope

`docs/api.md` documents `Topology` as card 040 leaves `src/substrate/topology/topology.py`: no `baseline` or `external` parameters, no deprecated `as_fragment` note, and no `TopologyBuilder` section.

## prerequisites

- 040

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/api.md`
- `src/substrate/topology/topology.py`, as card 040 leaves it
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Names that leave modules that stay"

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `Topology.run` and `Topology.resume` text stays; only constructor shape and removed builder change.

## artifact contract

### Files created

- none

### Files modified

- `docs/api.md`

### Edits

**`### \`Topology\``**, constructor block. Old:

```markdown
```python
Topology(producers=(), views=(), triggers=(), routes=(), initial=(), termination=None,
         baseline={}, external=(), includes=())
```
```

New:

```markdown
```python
Topology(producers=(), views=(), triggers=(), routes=(), initial=(), termination=None,
         includes=())
```
```

**Same section**, `includes` paragraph. Old:

```markdown
`includes` takes other Topologies and adds their Producers, Views, Triggers, Routes and external types to this one; their initial Producers, policy and baseline are left out. `namespaced(member)` returns a copy to include, with the enum member's value before the name of every Producer, View, Trigger, Route and Slot and with the same three left out, so that two copies can be included in one.
```

New:

```markdown
`includes` takes other Topologies and adds their Producers, Views, Triggers and Routes to this one; their initial Producers and policy are left out. `namespaced(member)` returns a copy to include, with the enum member's value before the name of every Producer, View, Trigger, Route and Slot and with the same two left out, so that two copies can be included in one.
```

Delete the paragraph that begins `Deprecated: \`external\`` and the entire subsection **`### \`TopologyBuilder\``** through its deprecated text (lines 41–43 in the file as card 040 leaves it).

### Content assertions

```
git grep -n 'TopologyBuilder\|baseline={}\|external=()\|as_fragment' docs/api.md
```

returns exit 1.

### Command exit codes

- none (Markdown only)

## done criteria

The Topology section matches the class after pass 6.

## notes

Fragment removal is card 198.

## self-review checklist

- [x] Scope is concrete and bounded (one paragraph; one verifiable property of the artifact).
- [x] `context_files` covers everything the Agent needs to read; design canon included if UI-touching; SDK bridge mappings referenced if LLM-integration.
- [x] Signal contract's `Emits` list references only tags in `signals/0.1.json`.
- [x] Artifact contract is gradable: content assertions are concrete, command exit codes are runnable.
- [x] If `pass_kind: functional` or `observation`: observation contract is present.
- [x] Sprint sweet spot honored: ≤2 files modified, one concept. (If not, split into a chain.)