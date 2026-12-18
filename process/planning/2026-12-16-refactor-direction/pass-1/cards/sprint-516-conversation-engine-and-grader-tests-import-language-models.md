# Sprint 516 — the conversation-engine and grader tests import language_models

```yaml
---
id: 516
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +9. Written against substrate `fbddbee4` as cards 369–391 leave it. Cards 069, 145 and 202, merged at `fbddbee4`, changed `test_conversation_engine.py` earlier; no card changes `test_instruments_grader.py`.

## scope

Change the `substrate.models` import of `tests/examples/conversation/test_conversation_engine.py` and of `tests/examples/conversation/test_instruments_grader.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, and both pass.

## prerequisites

- 391 (and through it 377)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/examples/conversation/test_conversation_engine.py` (63 lines)
- `tests/examples/conversation/test_instruments_grader.py` (62 lines)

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

- `tests/examples/conversation/test_conversation_engine.py`
- `tests/examples/conversation/test_instruments_grader.py`

### Steps

1. In `tests/examples/conversation/test_conversation_engine.py`, replace line 11, and in `tests/examples/conversation/test_instruments_grader.py`, replace line 12. Both lines read the same.

   Old:

```python
from substrate.models.deterministic_responder import DeterministicResponder
```

   New:

```python
from substrate.language_models.deterministic_responder import DeterministicResponder
```

2. `uv run --locked --extra dev --python 3.12 ruff format tests/examples/conversation/test_conversation_engine.py tests/examples/conversation/test_instruments_grader.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' tests/examples/conversation/test_conversation_engine.py tests/examples/conversation/test_instruments_grader.py"` returns 0.
- `sed -n 11p tests/examples/conversation/test_conversation_engine.py` prints `from substrate.language_models.deterministic_responder import DeterministicResponder`.
- `sed -n 12p tests/examples/conversation/test_instruments_grader.py` prints `from substrate.language_models.deterministic_responder import DeterministicResponder`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/conversation/test_conversation_engine.py tests/examples/conversation/test_instruments_grader.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/conversation/test_conversation_engine.py tests/examples/conversation/test_instruments_grader.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/conversation/test_conversation_engine.py tests/examples/conversation/test_instruments_grader.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `6 passed`, as at `fbddbee4`.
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
