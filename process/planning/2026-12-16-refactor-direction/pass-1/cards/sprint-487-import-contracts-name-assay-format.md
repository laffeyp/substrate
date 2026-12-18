WITHDRAWN 2026-12-17 — do not build (plan, pass 1).

# Sprint 487 — the import-linter contracts name `substrate.assay_format`

```yaml
---
id: 487
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `fbddbee4` as card 361 leaves `pyproject.toml`. Card 361 deletes line 216 (`  "substrate.record.inputs",`) and removes ` : substrate.record.inputs` from line 197, so every line after 216 moves up by one: the `fbddbee4` lines 237, 254 and 261 are lines 236, 253 and 260 when this card runs; line 195 is unchanged.

## scope

In `pyproject.toml`, replace each of the four occurrences of `substrate.evaluation.assay_format` in the import-linter contracts with `substrate.assay_format`, so the contracts guard the module where card 485 put it. The property to check: the old name occurs 0 times in `pyproject.toml`, the new one 4 times, and `lint-imports` keeps all 8 contracts.

## prerequisites

- 485
- 361 (deletes `pyproject.toml` line 216)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `pyproject.toml` (290 lines, as card 361 leaves it)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Nothing in `pyproject.toml` changes except the four substrings named below. `substrate.installation.home` and `substrate.conformance` keep their places in the contracts.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`

### Steps

1. In `pyproject.toml`, on each of these four lines, replace the substring `substrate.evaluation.assay_format` with `substrate.assay_format`, and change nothing else on the line:
   - line 195, the fourth entry of `layers` in the contract "building blocks: preserve the mapped dependency layers", which reads (at `fbddbee4` and after 361):

```toml
  "substrate.topology.join | substrate.termination.recipes | substrate.installation.home | substrate.evaluation.assay_format",
```

   - line 236 (237 at `fbddbee4`), in `forbidden_modules` of the contract "core implementations remain closed to helpers and higher layers":

```toml
  "substrate.evaluation.assay_format",
```

   - line 253 (254 at `fbddbee4`), `source_modules` of the contract "general computation imports no adapters, concrete topologies, examples or research";
   - line 260 (261 at `fbddbee4`), `source_modules` of the contract "production code imports no test support".

   Lines 253 and 260 are single-line lists; in each, the entry `"substrate.evaluation.assay_format"` sits between `"substrate.installation.home"` and `"substrate.conformance"`. If a card of another chunk has changed other entries of these lines first, the substring replacement is the same.

### Content assertions

- `sh -c "! grep -q 'substrate.evaluation.assay_format' pyproject.toml"` returns 0.
- `test "$(grep -o 'substrate\.assay_format' pyproject.toml | wc -l | tr -d ' ')" = 4` returns 0.
- `git diff --numstat pyproject.toml` prints `4	4	pyproject.toml` (four lines changed, none added or removed), run before the card's commit.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 lint-imports`

No `ruff` or `mypy` command: the card changes no Python file.

## observation contract

- `lint-imports` reports `Contracts: 8 kept, 0 broken.`, as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The contracts name `substrate.assay_format`, and `lint-imports` exits 0.

## notes

- Inventory instance R1 (`pyproject.toml`, an importer by name of the moved module). Settled list of `DECK-chunk-1.md` (edit under direction 25): `lint-imports` runs on a card that changes the import-linter contracts.
- `substrate.evaluation.assay_format`, now a re-export, is then in no contract; it imports only `substrate.assay_format`, which the contracts cover. It goes in pass 6.
- `pyproject.toml` is shared with the other second-half chunks; see the deck's "Cross-package" section.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
