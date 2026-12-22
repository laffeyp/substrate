---
id: 191
status: pending
phase: 6
pass_kind: docs
---

# Sprint 191 — import contracts name no deleted module

## scope

After card 266 edits `pyproject.toml`, this card changes no file. It asserts that the import-linter contracts name no deleted module: no `substrate.runtime`, no `*.definition`, no `topology.builder`, no `producer.embedded` or `producer.failure`.

## prerequisites

- 266 (`pyproject.toml` already dropped those tokens before any named module was deleted)

## context_files

- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/standards/python-form.md`
- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-6/cards/sprint-266-import-contracts-drop-deleted-modules.md`
- `pyproject.toml` as card 266 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No line of `pyproject.toml` changes on this card.
- Card 266 is the only card that edits the import-linter strings.

## artifact contract

### Files created

- none

### Files modified

- none

### Content assertions

From the repository root, this command exits 0 (no matches). `git grep` exits 1 when it finds nothing; `!` flips that to 0:

```
sh -c '! git grep -nP "substrate\\.(runtime|producer\\.(definition|embedded|failure)|view\\.definition|predicate\\.definition|trigger\\.definition|topology\\.(builder|definition))" -- pyproject.toml'
```

C11a on today's tree (before 266): the same command without `!` exits 0 (lines 228–229, 246, 248, 264, 268, 269, 274, 277, 281, 334, 341). After 266, `git grep` exits 1 and `!` flips that to 0; this card runs then.

### Command exit codes

From the repository root:

- The grep under **Content assertions** exits 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0

Do not edit `pyproject.toml`. Do not quote pre-266 layer strings as a replacement block.

## observation contract

None.

## rules

- R3: one instance, one card. Card 266 owns the edit; this card is the G0 check that the docs-api-forms inventory still has a card.

## done criteria

`pyproject.toml` as 266 left it names no deleted module, and `lint-imports` passes.

## notes

Coverage R3: the original card quoted the pre-pass-6 layers and named prereq 040, which does not exist (src ends at 024). The edit is 266's, before the first module deletion.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Signal contract: none — behavior-preserving.
- [x] Artifact contract is gradable.
- [x] No file edits; grep-only after 023.
