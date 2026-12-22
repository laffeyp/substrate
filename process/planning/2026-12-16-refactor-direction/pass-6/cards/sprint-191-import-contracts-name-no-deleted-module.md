---
id: 191
status: pending
phase: 6
pass_kind: docs
---

# Sprint 191 — import contracts name no deleted module

## scope

After card 023 edits `pyproject.toml`, this card changes no file. It asserts that the import-linter contracts name no deleted module: no `substrate.runtime`, no `*.definition`, no `topology.builder`, no `producer.embedded` or `producer.failure`.

## prerequisites

- 023 (`DECK-src.md`; `pyproject.toml` already dropped those tokens when `runtime/` left)

## context_files

- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/standards/python-form.md`
- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-6/cards/sprint-023-remove-runtime-package-and-contracts.md`
- `pyproject.toml` as card 023 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No line of `pyproject.toml` changes on this card.
- Card 023 is the only card that edits the import-linter strings.

## artifact contract

### Files created

- none

### Files modified

- none

### Content assertions

From the repository root, this command exits 1 (no matches):

```
git grep -nP 'substrate\.(runtime|producer\.(definition|embedded|failure)|view\.definition|predicate\.definition|trigger\.definition|topology\.(builder|definition))' -- pyproject.toml
```

C11a on today's tree (before 023): the same command exits 0 (lines 228–229, 246, 248, 264, 268, 269, 274, 277, 281, 334, 341). After 023 it exits 1; this card runs then.

### Command exit codes

From the repository root:

- The grep under **Content assertions** exits 1
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0

Do not edit `pyproject.toml`. Do not quote pre-023 layer strings as a replacement block.

## observation contract

None.

## rules

- R3: one instance, one card. Card 023 owns the edit; this card is the G0 check that the docs-api-forms inventory still has a card.

## done criteria

`pyproject.toml` as 023 left it names no deleted module, and `lint-imports` passes.

## notes

Coverage R3: the original card quoted the pre-023 layers and named prereq 040, which does not exist (src ends at 024). The edit is 023's.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Signal contract: none — behavior-preserving.
- [x] Artifact contract is gradable.
- [x] No file edits; grep-only after 023.
