# Sprint 230 — the two empty `per-turn.md` files go

```yaml
---
id: 230
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove. Written against substrate `fbddbee4`. No card before this one changes either file.

## scope

Remove `src/substrate/examples/manifests/best_of_n_verified.bundle/per-turn.md` and `src/substrate/examples/manifests/research_sweep.bundle/per-turn.md`, two zero-byte files. The two bundles have no per-turn line; an absent slot file states that, and loads as the same empty slot. The property to check: neither file exists, no zero-byte file is left under `src/substrate/examples/manifests/`, and the installed-examples test passes.

## prerequisites

- 229 (the test no longer requires the two files)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/manifests/best_of_n_verified.bundle/per-turn.md` (0 bytes)
- `src/substrate/examples/manifests/research_sweep.bundle/per-turn.md` (0 bytes)
- `tests/test_installed_public_examples.py` as 229 leaves it (read only)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- `code_review.bundle/per-turn.md` and every other file of the three bundles stay.
- No file other than the two removed changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/manifests/best_of_n_verified.bundle/per-turn.md` (removed)
- `src/substrate/examples/manifests/research_sweep.bundle/per-turn.md` (removed)

### Steps

1. `git rm src/substrate/examples/manifests/best_of_n_verified.bundle/per-turn.md src/substrate/examples/manifests/research_sweep.bundle/per-turn.md`

### Content assertions

- `test ! -e src/substrate/examples/manifests/best_of_n_verified.bundle/per-turn.md && test ! -e src/substrate/examples/manifests/research_sweep.bundle/per-turn.md` returns 0.
- `test -s src/substrate/examples/manifests/code_review.bundle/per-turn.md` returns 0.
- `test -z "$(find src/substrate/examples/manifests -type f -empty)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_installed_public_examples.py -q`

The card removes two Markdown files and changes no Python line, so it runs no `ruff` or `mypy` command (direction 25).

## observation contract

- The pytest command reports `1 passed`: the wheel builds without the two files, and the probe reads the three manifests, bundles and templates.
- No record changes by design: no CI configuration reads a bundle. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The two zero-byte files are gone, `code_review`'s per-turn line stays, and every command above returns 0.

## notes

- Plan, pass 1, "Other zero-byte files" and "Zero-byte files: each gets the content it stands for or goes"; direction 6, "There can't be any empty files". Deck Settled 1 (this deck) records why they go and are not filled.
- Readers of the two folders: substrate-ui's `_read_prose_slot` (`topologies/session/prompt_assembly/guidance_bundles/bundles.py:104-129`, substrate-ui `ca6087b5`) returns `""` for an absent slot, the value an empty file gave. substrate-ui's `command_line/bundle.py` writes and lists slot files in the user's bundles folder, not in the installed examples. Nothing in substrate reads the folders except the test 229 changed (`git grep -nE "(best_of_n_verified|research_sweep)\.bundle" -- ':!process'` prints nothing).
- `src/substrate/examples/templates/research_sweep.tmpl.md` still renders an empty `== per-turn.md ==` section into a bundle a user creates; that is the wizard's output in the user's folder, not a tracked file, and pass 1 leaves it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
