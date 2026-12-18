# Sprint 580 — remove the old models/rate_limit.py copy

```yaml
---
id: 580
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove. Models deck row +44. Written against substrate `fbddbee4` as card 371 leaves `src/substrate/models/rate_limit.py`, and after every retarget of its importers.

## scope

Delete `src/substrate/models/rate_limit.py`, the whole copy that card 379 left in place beside `src/substrate/language_models/rate_limit.py` because tests patched the old module's `asyncio` (deck Settled M3), once nothing in substrate or substrate-ui imports it (Settled M6). The property to check: the file does not exist, no file under `src`, `tests`, `research`, `scripts` or `docs`, and none in substrate-ui, names `substrate.models.rate_limit`, and the rate-limit, respond-seam, Ollama-connection and SWE-bench matrix tests pass.

## prerequisites

- 371, 379 (the new `language_models/rate_limit.py` exists and takes its exceptions from `language_models/exceptions.py`)
- 390 (`substrate.models` re-exports `OllamaQuota`, `ProviderQuota`, `RateLimitedResponder`, `SemaphorePool` and `ProviderRateLimited` from `substrate.language_models`, not from `.rate_limit`)
- 502 (retargets `tests/agents/models/test_rate_limit.py`, lines 13, 116, 173, 278, 303, and `tests/agents/models/test_respond_seam.py`, lines 11 and 13)
- 503 (retargets `tests/agents/models/test_ollama_connection.py`, line 18)
- 530 (`research/swebench/arms.py`, line 17) and 531 (`research/swebench/confirmatory.py`, line 31)
- 561 (row +25: `research/swebench/matrix.py`, lines 37–42)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/models/rate_limit.py` (115 lines, as card 371 leaves it)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- `src/substrate/language_models/rate_limit.py` is not touched.
- No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/models/rate_limit.py` (removed)

### Steps

1. Check that nothing imports or patches the old path. Each returns 0; if either prints a line, stop and report it.
   - `sh -c "! git grep -nE '[.]models[.]rate_limit|from [.] import rate_limit|from [.]rate_limit import' -- src tests research scripts docs ':!src/substrate/language_models'"`
   - `sh -c "! git -C ../substrate-ui grep -nE 'substrate[.]models[.]rate_limit' -- ':!process'"` (substrate-ui's `process/` holds planning tables that name the old path as text, not code)

   The first pattern needs a `.` right before `models`, so `language_models.rate_limit` does not match it. `src/substrate/language_models` is left out because its `__init__.py` (card 388) imports its own sibling with `from .rate_limit import`.
2. `git rm src/substrate/models/rate_limit.py`.

### Content assertions

- `test ! -e src/substrate/models/rate_limit.py` returns 0.
- `test -s src/substrate/language_models/rate_limit.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.models as m, substrate.language_models.rate_limit as r; assert m.RateLimitedResponder is r.RateLimitedResponder and m.SemaphorePool is r.SemaphorePool"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/models`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/models`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models research/tests/swebench/test_assay_swebench_matrix.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

The old copy is gone, every importer uses `substrate.language_models.rate_limit`, and every command above returns 0.

## notes

- Inventory instance D1 (the old copy's docstring cites `DESIGN-2026-08-11` and a dated run; the new copy's one-sentence description is card 379's) and M1.
- No test is removed: the tests that imported or patched the old path were retargeted by 502 and 503.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
