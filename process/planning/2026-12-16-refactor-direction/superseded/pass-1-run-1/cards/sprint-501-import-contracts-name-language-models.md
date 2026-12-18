# Sprint 501 — the import-linter contracts name `substrate.language_models`

```yaml
---
id: 501
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget (config). Models deck card 392. Written against substrate `4c110175`, where cards 361 and 369–391 are built. No unbuilt card before this one changes `pyproject.toml`; card 487 is withdrawn, so `substrate.evaluation.assay_format` stays in the contracts.

## scope

In `pyproject.toml`, add `substrate.language_models` beside `substrate.models` in each of the four import-linter contracts that name `substrate.models`, so the new package is held to the rules the old one is held to. The property to check: `pyproject.toml` names `substrate.language_models` four times, each next to `substrate.models`, and `lint-imports` keeps all 8 contracts.

## prerequisites

- none (cards 361 and 369–391 are built at `4c110175`: `substrate.language_models` exists, and `pyproject.toml` is 290 lines)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `pyproject.toml` (290 lines at `4c110175`; the contracts at lines 184–290)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- No contract is removed, renamed or loosened; no name is taken out of any list; `substrate.models` keeps every place it has.
- No Python file changes.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`

### Steps

Make the edits from the bottom of the file up, so each line number below is the number before this card.

1. Line 267, `source_modules` of the contract "adapters import no product topology, examples or CLI".

   Old:

```toml
source_modules = ["substrate.models", "substrate.tools"]
```

   New:

```toml
source_modules = ["substrate.models", "substrate.language_models", "substrate.tools"]
```

2. Line 260, `source_modules` of the contract "production code imports no test support". In that one line, replace the substring

```toml
"substrate.models", "substrate.tools",
```

   with

```toml
"substrate.models", "substrate.language_models", "substrate.tools",
```

   Nothing else on the line changes.

3. Line 254, `forbidden_modules` of the contract "general computation imports no adapters, concrete topologies, examples or research".

   Old:

```toml
forbidden_modules = ["substrate.models", "substrate.tools", "substrate.topologies", "substrate.examples", "research"]
```

   New:

```toml
forbidden_modules = ["substrate.models", "substrate.language_models", "substrate.tools", "substrate.topologies", "substrate.examples", "research"]
```

4. After line 242, `  "substrate.models",`, in `forbidden_modules` of the contract "core implementations remain closed to helpers and higher layers", insert one line:

```toml
  "substrate.language_models",
```

   The file is then 291 lines; the lines of steps 1–3 are then 268, 261 and 255.

### Content assertions

- `test "$(grep -o 'substrate\.language_models' pyproject.toml | wc -l | tr -d ' ')" = 4` returns 0.
- `test "$(grep -o '"substrate\.models"' pyproject.toml | wc -l | tr -d ' ')" = 4` returns 0.
- `test "$(grep -c '"substrate\.models", "substrate\.language_models", "substrate\.tools"' pyproject.toml)" = 3` returns 0.
- `test "$(sed -n 243p pyproject.toml)" = '  "substrate.language_models",'` returns 0.
- `test "$(git diff --numstat pyproject.toml)" = "$(printf '4\t3\tpyproject.toml')"` returns 0, run before the card's commit.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 lint-imports`

No `ruff` or `mypy` command: the card changes no Python file.

## observation contract

- `lint-imports` reports `Contracts: 8 kept, 0 broken.`
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The four contracts that guard `substrate.models` guard `substrate.language_models` as well, and `lint-imports` exits 0.

## notes

- Inventory instance M1 (importers), `pyproject.toml` lines 243, 255, 261, 268 at `fbddbee4`, 242, 254, 260, 267 at `4c110175` (search I-7); deck chunk 1, edit under direction 25: `lint-imports` runs on a card that changes the import-linter contracts.
- `substrate.models` stays in every contract while it exists as a re-export package (deck Settled M6); it goes from the contracts when the package goes, in pass 6.
- No module of `substrate.language_models` imports `substrate.topologies`, `substrate.examples`, `substrate.cli` or `research` (inventory search D, and the import lines of cards 369–389), so the adapters contract holds for the new package.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
