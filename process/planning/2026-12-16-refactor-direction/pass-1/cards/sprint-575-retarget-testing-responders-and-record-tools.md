# Sprint 575 — retarget the testing responders and the record tools to language_models

```yaml
---
id: 575
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +39 (cross-package: testing_support, tools). Written against substrate `fbddbee4` as cards 310 and 369–391 leave it. Card 310 replaces `testing_support/responders.py` lines 3–24 with one line, so every later line of that file sits 21 lines higher; the line number below is the one after 310. No earlier card changes `tools/record_tools.py` (the tools cards 459–467 do not name it).

## scope

Change the `substrate.models.` import of `src/substrate/testing_support/responders.py` and `src/substrate/tools/record_tools.py` to `substrate.language_models.`. The property to check: neither file names `substrate.models`, and the inspect-record tests pass.

## prerequisites

- 310 (the docstring of `responders.py`; this card's line number follows it)
- 391 (and through it 375 and 381)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/testing_support/responders.py` (51 lines, as card 310 leaves it)
- `src/substrate/tools/record_tools.py` (356 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only one import line in each file changes; `count_tokens` is one function at both paths (card 381), so the inspect-record token cap is unchanged.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/testing_support/responders.py`
- `src/substrate/tools/record_tools.py`

### Steps

1. In `src/substrate/testing_support/responders.py`, replace line 9 (line 30 at `fbddbee4`).

   Old:

```python
from substrate.models.model_call import ModelRequest, ModelResponse, ModelUsage, joined_prompt
```

   New:

```python
from substrate.language_models.model_call import (
    ModelRequest,
    ModelResponse,
    ModelUsage,
    joined_prompt,
)
```

   The one-line form would be 103 characters, past the 100-column limit (`pyproject.toml`, `line-length = 100`); the new form is what `ruff format` writes.

2. In `src/substrate/tools/record_tools.py`, replace line 21.

   Old:

```python
from substrate.models.token_count import count_tokens
```

   New:

```python
from substrate.language_models.token_count import count_tokens
```

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/testing_support/responders.py src/substrate/tools/record_tools.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' src/substrate/testing_support/responders.py src/substrate/tools/record_tools.py"` returns 0.
- `grep -c '^from substrate\.language_models\.model_call import ($' src/substrate/testing_support/responders.py` prints `1`.
- `grep -c '^from substrate\.language_models\.token_count import count_tokens$' src/substrate/tools/record_tools.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.testing_support.responders as r, substrate.language_models.model_call as m; assert r.joined_prompt is m.joined_prompt and r.ModelUsage is m.ModelUsage"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/testing_support/responders.py src/substrate/tools/record_tools.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/testing_support/responders.py src/substrate/tools/record_tools.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/testing_support/responders.py src/substrate/tools/record_tools.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tools/test_inspect_record.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates run at chunk close (checklist G), not in this card (direction 25).

## done criteria

Both modules import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers), I-7; deck section "Cross-package", testing_support and tools.
- `testing_support/responders.py` is imported only by `tests/examples/test_real_model_demos.py`, which calls a live Ollama model when one is present and is left to chunk close; the import assertion above checks the module directly.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
