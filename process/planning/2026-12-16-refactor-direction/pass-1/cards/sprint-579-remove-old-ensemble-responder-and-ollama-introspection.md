# Sprint 579 — remove the old ensemble_responder and ollama/introspection re-exports

```yaml
---
id: 579
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove. Models deck row +43. Written against substrate `fbddbee4` as cards 378, 384, 385, 391 and the retargets of `tests/agents/models/test_ensemble.py` (507) and `tests/agents/models/test_respond_seam.py` (502) leave it.

## scope

Delete `src/substrate/models/ensemble_responder.py` and `src/substrate/models/ollama/introspection.py`, the two re-exports cards 378 and 384 left at the old paths, once nothing in substrate or substrate-ui imports them (deck Settled M6). The property to check: neither file exists, no file under `src`, `tests`, `research`, `scripts` or `docs`, and none in substrate-ui, names either old module path, and the models tests pass.

## prerequisites

- 378 (the old `ensemble_responder.py` is a re-export)
- 384 (the old `ollama/introspection.py` is a re-export)
- 385 (the old `ollama/responder.py`, whose `from . import introspection` was the last in-package user, is a re-export that does not import it)
- 391 (the old `ollama/__init__.py` re-exports from `language_models.ollama`, not from `.introspection`)
- 502 (retargets `tests/agents/models/test_respond_seam.py`, line 10, `from substrate.models.ensemble_responder import EnsembleResponder`)
- 507 (retargets `tests/agents/models/test_ensemble.py`, line 9, the same import)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/models/ensemble_responder.py` (as card 378 leaves it: the re-export of `EnsembleResponder`)
- `src/substrate/models/ollama/introspection.py` (as card 384 leaves it: the re-export of `context_tokens` and `vision_capable`)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- `src/substrate/language_models/ensemble_responder.py` and `src/substrate/language_models/ollama/introspection.py` are not touched.
- `substrate.models.EnsembleResponder` (card 390) and `substrate.models.ollama.context_tokens` and `.vision_capable` (card 391) still resolve: both packages re-export from `substrate.language_models`.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/models/ensemble_responder.py` (removed)
- `src/substrate/models/ollama/introspection.py` (removed)

### Steps

1. Check that nothing imports either old path. Each returns 0; if either prints a line, stop and report it.
   - `sh -c "! git grep -nE '[.]models[.](ensemble_responder|ollama[.]introspection)|from [.] import introspection' -- src tests research scripts docs ':!src/substrate/language_models'"`
   - `sh -c "! git -C ../substrate-ui grep -nE 'substrate[.]models[.](ensemble_responder|ollama[.]introspection)' -- ':!process'"` (substrate-ui's `process/` holds planning tables that name the old paths as text, not code)

   The pattern needs a `.` right before `models`, so `language_models.ensemble_responder` does not match it. `src/substrate/language_models` is left out because its `ollama/responder.py` (card 385) imports its own sibling with `from . import introspection`.
2. `git rm src/substrate/models/ensemble_responder.py src/substrate/models/ollama/introspection.py`.

### Content assertions

- `test ! -e src/substrate/models/ensemble_responder.py` returns 0.
- `test ! -e src/substrate/models/ollama/introspection.py` returns 0.
- `test -s src/substrate/language_models/ensemble_responder.py && test -s src/substrate/language_models/ollama/introspection.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models as m, substrate.models.ollama as o, substrate.language_models as n, substrate.language_models.ollama.introspection as i; assert m.EnsembleResponder is n.EnsembleResponder and o.context_tokens is i.context_tokens and o.vision_capable is i.vision_capable"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/models`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

The two old modules are gone, their names still resolve through the old package statements and the new modules, and every command above returns 0.

## notes

- Deck Settled M6: substrate-ui imports neither `ensemble_responder` nor `ollama.introspection` (inventory I-6), so the old paths are not kept.
- No test is removed: the tests that imported the old paths were retargeted by 502 and 507.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
