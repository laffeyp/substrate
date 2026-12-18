# Sprint 624 — the import contracts name `substrate.record.exceptions`

```yaml
---
id: 624
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget (config). Written against substrate `4c110175` (cards 339, 358 and 361 built) as card 501 leaves `pyproject.toml`. Card 487 is withdrawn and does not run. Row R-b of `DECK-chunk-2-record.md`.

## scope

Add `substrate.record.exceptions` to the two import-linter contracts in `pyproject.toml` that list the record's core modules one by one: the bottom layer of "building blocks: preserve the mapped dependency layers" and `source_modules` of "core implementations remain closed to helpers and higher layers". It goes between `substrate.record.blobstore` and `substrate.record.framing`, as card 014 put `substrate.topology.exceptions` among the topology modules. The property to check: both contracts name the module, and `lint-imports` reports 8 contracts kept, 0 broken.

## prerequisites

- 501 (inserts one line after line 242 of the same file; lines 197 and 214–215, the ones this card changes, sit above it and keep their numbers)

Cards 339 (creates `src/substrate/record/exceptions.py`), 358 (the module then imports only `substrate.exceptions`) and 361 (removes `substrate.record.inputs` from the same two places) are built at `4c110175`.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `pyproject.toml` (290 lines at `4c110175`; 291 after card 501)
- `src/substrate/record/exceptions.py` (as at `4c110175`)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Every other module named in the contracts stays, in the same order. No contract is added or removed.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`

### Steps

1. Line 197 is the last entry of `layers` in the contract "building blocks: preserve the mapped dependency layers", a single string of modules joined by ` : ` (non-independent siblings, which may import one another). Make one replacement in that string.

   Old:

```
substrate.record.blobstore : substrate.record.framing : substrate.record.live
```

   New:

```
substrate.record.blobstore : substrate.record.exceptions : substrate.record.framing : substrate.record.live
```

2. In `source_modules` of the contract "core implementations remain closed to helpers and higher layers", add one line between lines 214 and 215.

   Old (lines 214–215):

```toml
  "substrate.record.blobstore",
  "substrate.record.framing",
```

   New (lines 214–216):

```toml
  "substrate.record.blobstore",
  "substrate.record.exceptions",
  "substrate.record.framing",
```

   The single-line `source_modules` of the contracts "general computation imports no adapters, concrete topologies, examples or research" and "production code imports no test support" already list `substrate.record`, which covers the new module; they do not change.

### Content assertions

- `test "$(grep -c 'substrate\.record\.exceptions' pyproject.toml)" = 2` returns 0.
- `grep -qF 'substrate.record.blobstore : substrate.record.exceptions : substrate.record.framing' pyproject.toml` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import tomllib; c = tomllib.load(open('pyproject.toml', 'rb'))['tool']['importlinter']['contracts']; assert len(c) == 8; assert 'substrate.record.exceptions' in c[0]['layers'][-1].split(' : '); s = c[1]['source_modules']; assert s.index('substrate.record.exceptions') == s.index('substrate.record.blobstore') + 1"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 lint-imports`

No `ruff`, `mypy` or `pytest` command: the card changes no Python file (direction 25). `lint-imports` stays: the card changes the import-linter contracts.

## observation contract

- `uv run --locked --extra dev --python 3.12 lint-imports` ends with the line `Contracts: 8 kept, 0 broken.`
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both contracts that list the record's core modules name `substrate.record.exceptions`, and `lint-imports` returns 0.

## notes

- Row R-b of `DECK-chunk-2-record.md`. Without this card `lint-imports` also passes: a module no contract names is unconstrained. The card holds the new module to the rules its classes were held to while they sat in `substrate.exceptions`, which both contracts name.
- After card 358, `record/exceptions.py` imports `SubstrateError` from `substrate.exceptions`, a sibling in the same ` : ` layer, which the layers contract allows (`importlinter/contracts/layers.py`, `_NON_INDEPENDENT_LAYER_DELIMITER = ":"`), and imports nothing in `forbidden_modules`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
