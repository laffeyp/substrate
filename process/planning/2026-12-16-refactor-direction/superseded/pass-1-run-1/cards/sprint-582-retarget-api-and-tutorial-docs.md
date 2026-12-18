# Sprint 582 — the API page and the tutorial name substrate.language_models

```yaml
---
id: 582
status: pending
phase: 1
pass_kind: docs
---
```

Kind: retarget (docs). Models deck row +46. Written against substrate `fbddbee4` as cards 369–391 leave the package; no card at or after 229 changes either document (chunk 1's cards to `docs/api.md`, 034, 130, 131, 139, 152 and 153, are merged at `fbddbee4`).

## scope

Change the one mention of `substrate.models` in `docs/api.md` (line 10) and in `docs/tutorial.md` (line 247) to `substrate.language_models`, the package that holds the model adapters since cards 369–389. The property to check: neither document names `substrate.models`, and the guide-import and public-API tests pass.

## prerequisites

- 391 (and through it 375: `substrate.language_models.model_call.Responder`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `docs/api.md` (780 lines)
- `docs/tutorial.md` (247 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- `docs/api.md` keeps one `###` heading per name of `substrate.__all__`; no heading changes.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `docs/api.md`
- `docs/tutorial.md`

### Steps

1. In `docs/api.md`, replace line 10.

   Old:

```markdown
named packages under `substrate.models`, `substrate.tools` and `substrate.topologies`; the
```

   New:

```markdown
named packages under `substrate.language_models`, `substrate.tools` and `substrate.topologies`; the
```

2. In `docs/tutorial.md`, replace line 247.

   Old:

```markdown
- A custom LLM backend: implement `Responder` (`from substrate.models.model_call import Responder`).
```

   New:

```markdown
- A custom LLM backend: implement `Responder` (`from substrate.language_models.model_call import Responder`).
```

### Content assertions

- `sh -c "! grep -q 'substrate\.models' docs/api.md docs/tutorial.md"` returns 0.
- `grep -c 'substrate\.language_models' docs/api.md` prints `1`.
- `grep -c 'from substrate\.language_models\.model_call import Responder' docs/tutorial.md` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "from substrate.language_models.model_call import Responder"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/library/test_guides_import.py tests/test_public_api.py -q`

No `ruff` or `mypy` command: the card changes no Python file.

## observation contract

- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

Both documents name `substrate.language_models`, and the command above returns 0.

## notes

- Inventory I-7 (non-Python files naming the path).
- `tests/library/test_guides_import.py` reads `tutorial.md`'s Python blocks only; line 247 is prose, so the import assertion above checks it directly.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
