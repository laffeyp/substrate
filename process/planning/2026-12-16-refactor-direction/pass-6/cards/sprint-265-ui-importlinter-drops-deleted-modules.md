---
id: 265
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 265 — UI importlinter drops deleted modules

*Committed in substrate-ui.*

Repository: substrate-ui. Every path and command is from its root.

## scope

`.importlinter` no longer names `substrate.runtime` or `substrate.topology.definition`. Those modules leave in pass 6 src cards 017 and 023. `substrate.topology.runtime` and `substrate.topology.topology` stay on the forbidden lists.

## prerequisites

- Substrate pass 6 card 266 has dropped the `*.definition` and `substrate.runtime` tokens from substrate `pyproject.toml`; card 023 has removed `src/substrate/runtime/` (`DECK-src.md`).
- `bash scripts/release/install-local-substrate.sh` returns 0 before this card's `lint-imports` run.

## context_files

- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/standards/python-form.md`
- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-6/T0.md`
- `.importlinter`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Contracts `public-names-only` and `session-below-daemon` still forbid `substrate.topology.runtime` and `substrate.topology.topology`.
- No Python file in the eight CHUNKS substrate-ui paths is edited.

## artifact contract

### Files created

- none

### Files modified

- `.importlinter`

### Edits

**Contract `public-names-only`, `forbidden_modules`.** Delete the two lines:

```
	substrate.runtime
	substrate.topology.definition
```

Leave the surrounding names (`substrate.record.projections` above, `substrate.topology.runtime` below).

**Contract `session-below-daemon`, `forbidden_modules`.** Delete the two lines:

```
	substrate.runtime
```

and, two lines later:

```
	substrate.topology.definition
```

Leave `substrate_testing` between the remaining neighbours, and leave `substrate.topology.runtime` / `substrate.topology.topology`.

After the edit those two contracts' `forbidden_modules` contain no `substrate.runtime` and no `substrate.topology.definition`.

### Content assertions

Run from substrate-ui root.

- `sh -c '! git grep -nE "substrate\\.(runtime|topology\\.definition)" -- .importlinter'`
- `grep -n 'substrate.topology.runtime' .importlinter` prints two lines (contracts `public-names-only` and `session-below-daemon`).
- `grep -n 'substrate.topology.topology' .importlinter` prints two lines (same contracts).

C11a on today's tree (substrate-ui `f188eacc`): `git grep -nE 'substrate\.(runtime|topology\.definition)' -- .importlinter` exits 0 (lines 56–57 and 75, 77). The first assertion therefore fails today and passes after the edit.

### Command exit codes

From substrate-ui root, after the install script:

- `uv run --project . lint-imports` returns 0

No pytest: this file is not imported by a test.

## observation contract

None.

## rules

- 12: import contracts name modules that exist (`FORM-substrate.md` after card 023).
- T0: held `Runtime.run` stays in the eight CHUNKS files; this card does not open those files.

## done criteria

`.importlinter` names no deleted substrate module; `lint-imports` passes on the installed pass-6 kernel.

## notes

S4 overflow. The file is not on `CHUNKS.md`. Coverage R2 finding 8: cards 221–228 do not stop, but the deleted names would remain in the app contracts.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Signal contract: none — behavior-preserving.
- [x] Artifact contract is gradable.
- [x] One file, one concept.
