# Sprint 361 — remove `record/inputs.py`

```yaml
---
id: 361
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove. Written against substrate `fbddbee4` as cards 359–360 leave it.

## scope

Delete `src/substrate/record/inputs.py`, which nothing imports after card 360, and remove `substrate.record.inputs` from the two import-linter contracts in `pyproject.toml` that name it. The property to check: the file is gone, `pyproject.toml` no longer names it, and `lint-imports` exits 0.

## prerequisites

- 359, 360

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/record/inputs.py` (as card 359 leaves it, 5 lines)
- `pyproject.toml` (291 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files below

### Invariants

- `process/signals/current.json` is not modified.
- Every other module named in the contracts stays, in the same order.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`
- `src/substrate/record/inputs.py` (deleted)

### Steps

1. `git rm src/substrate/record/inputs.py`.
2. In `pyproject.toml`, line 197 (the bottom layer of the contract "building blocks: preserve the mapped dependency layers"), delete the text ` : substrate.record.inputs` so that `substrate.record.framing : substrate.record.live` stand next to each other. Nothing else on the line changes.
3. In `pyproject.toml`, delete line 216, `  "substrate.record.inputs",`, from `source_modules` of the contract "core implementations remain closed to helpers and higher layers", so that `  "substrate.record.framing",` is followed by `  "substrate.record.live",`.

### Content assertions

- `test ! -e src/substrate/record/inputs.py` returns 0.
- `sh -c "! grep -qF 'substrate.record.inputs' pyproject.toml"` returns 0.
- `grep -qF 'substrate.record.framing : substrate.record.live' pyproject.toml` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_input_check.py tests/kernel/test_input_isolation.py --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_input_check.py tests/kernel/test_input_isolation.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

`record/inputs.py` is gone, the import contracts no longer name it, and every command above returns 0.

## notes

- Closes instance P1 (deck chunk 1, Settled 13). No `ruff` or `mypy` command: the card changes no Python file except the one it deletes.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
