# Sprint 517 — the reference-topology and pair-coding tests import language_models

```yaml
---
id: 517
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +10. Written against substrate `fbddbee4` as cards 369–391 leave it. Cards 071–073, 146, 147, 203 and 070, 206, merged at `fbddbee4`, changed these files earlier; no pending card changes either file.

## scope

Change the `substrate.models` import of `tests/examples/spec_references/test_reference_topologies.py` and of `tests/examples/test_pair_coding.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, and both pass.

## prerequisites

- 391 (and through it 377)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/examples/spec_references/test_reference_topologies.py` (165 lines)
- `tests/examples/test_pair_coding.py` (78 lines)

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

- `tests/examples/spec_references/test_reference_topologies.py`
- `tests/examples/test_pair_coding.py`

### Steps

1. In `tests/examples/spec_references/test_reference_topologies.py`, replace line 10, and in `tests/examples/test_pair_coding.py`, replace line 9. Both lines read the same.

   Old:

```python
from substrate.models.deterministic_responder import DeterministicResponder
```

   New:

```python
from substrate.language_models.deterministic_responder import DeterministicResponder
```

2. `uv run --locked --extra dev --python 3.12 ruff format tests/examples/spec_references/test_reference_topologies.py tests/examples/test_pair_coding.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' tests/examples/spec_references/test_reference_topologies.py tests/examples/test_pair_coding.py"` returns 0.
- `sed -n 10p tests/examples/spec_references/test_reference_topologies.py` prints `from substrate.language_models.deterministic_responder import DeterministicResponder`.
- `sed -n 9p tests/examples/test_pair_coding.py` prints `from substrate.language_models.deterministic_responder import DeterministicResponder`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/spec_references/test_reference_topologies.py tests/examples/test_pair_coding.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/spec_references/test_reference_topologies.py tests/examples/test_pair_coding.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/spec_references/test_reference_topologies.py tests/examples/test_pair_coding.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `7 passed`, as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both tests import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
