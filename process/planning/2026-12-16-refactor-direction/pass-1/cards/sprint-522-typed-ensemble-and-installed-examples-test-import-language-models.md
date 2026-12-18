# Sprint 522 — the typed-ensemble helper and the installed-examples probe import language_models

```yaml
---
id: 522
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +15. Written against substrate `fbddbee4` as cards 229 and 369–391 leave it. Card 074, merged at `fbddbee4`, changed `tests/support/typed_ensemble.py` earlier. Card 229 (pending) changes `tests/test_installed_public_examples.py` at line 78, below the line this card changes; line 42 is the same before and after it.

## scope

Change the `substrate.models` import of `tests/support/typed_ensemble.py` and the `substrate.models.token_count` import inside the `_PROBE` string of `tests/test_installed_public_examples.py` to `substrate.language_models`. The probe then checks that the wheel ships `language_models/tokenizers/` and counts with it. The property to check: neither file names `substrate.models`, and the typed-topology and installed-examples tests pass.

## prerequisites

- 391 (and through it 375, 380, 381)
- 229 (the other change to `tests/test_installed_public_examples.py`; deck order)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/support/typed_ensemble.py` (84 lines)
- `tests/test_installed_public_examples.py` (206 lines, as card 229 leaves it)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only one import line changes in each file; no test is added, removed or skipped.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/support/typed_ensemble.py`
- `tests/test_installed_public_examples.py`

### Steps

1. In `tests/support/typed_ensemble.py`, replace line 10.

   Old:

```python
from substrate.models.model_call import ModelRequest, Responder
```

   New:

```python
from substrate.language_models.model_call import ModelRequest, Responder
```

2. In `tests/test_installed_public_examples.py`, replace line 42, inside the `_PROBE` string, at column 0.

   Old:

```python
from substrate.models.token_count import count_tokens
```

   New:

```python
from substrate.language_models.token_count import count_tokens
```

3. `uv run --locked --extra dev --python 3.12 ruff format tests/support/typed_ensemble.py tests/test_installed_public_examples.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' tests/support/typed_ensemble.py tests/test_installed_public_examples.py"` returns 0.
- `sed -n 10p tests/support/typed_ensemble.py` prints `from substrate.language_models.model_call import ModelRequest, Responder`.
- `sed -n 42p tests/test_installed_public_examples.py` prints `from substrate.language_models.token_count import count_tokens`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/support/typed_ensemble.py tests/test_installed_public_examples.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/support/typed_ensemble.py tests/test_installed_public_examples.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py tests/test_installed_public_examples.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `12 passed`: eleven in `test_typed_topology.py` (the module that imports `typed_ensemble.py`) and `test_installed_public_examples`, which builds the wheel offline, installs it in a fresh venv and runs the probe (up to three minutes; 180 s timeout).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The helper and the probe import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7).
- The probe's line is inside a string that runs with `python -I -c` against the installed wheel; ruff does not parse it, so the probe run is the check. The wheel packs `src/substrate` whole (`pyproject.toml`, `[tool.hatch.build.targets.wheel]`), so `language_models/tokenizers/claude-tokenizer.json` ships (card 380).
- `tests/kernel/typed_topology_negatives.py` imports `typed_ensemble` and is run through `mypy --strict` by `test_four_wiring_mistakes_rejected_by_mypy`; `Responder` and `ModelRequest` are the same objects at the new path, so the four expected errors are unchanged.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
