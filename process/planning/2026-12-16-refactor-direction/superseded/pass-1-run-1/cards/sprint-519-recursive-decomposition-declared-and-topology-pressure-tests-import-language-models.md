# Sprint 519 — the declared recursive-decomposition and topology-pressure tests import language_models

```yaml
---
id: 519
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Models deck row +12. Written against substrate `fbddbee4` as cards 369–391 leave it. Cards 071 and 207, merged at `fbddbee4`, changed `test_recursive_decomposition_declared.py` earlier; no card changes `test_topology_pressure.py`.

## scope

Change the `substrate.models` import of `tests/examples/test_recursive_decomposition_declared.py` and of `tests/examples/test_topology_pressure.py` to `substrate.language_models`. The property to check: neither file names `substrate.models`, and both pass.

## prerequisites

- 391 (and through it 377)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/examples/test_recursive_decomposition_declared.py` (23 lines)
- `tests/examples/test_topology_pressure.py` (229 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only one import line changes in each file; no test is added, removed or skipped.
- The committed records the pressure test replays are not touched.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/test_recursive_decomposition_declared.py`
- `tests/examples/test_topology_pressure.py`

### Steps

1. In `tests/examples/test_recursive_decomposition_declared.py`, replace line 7, and in `tests/examples/test_topology_pressure.py`, replace line 23. Both lines read the same.

   Old:

```python
from substrate.models.deterministic_responder import DeterministicResponder
```

   New:

```python
from substrate.language_models.deterministic_responder import DeterministicResponder
```

2. `uv run --locked --extra dev --python 3.12 ruff format tests/examples/test_recursive_decomposition_declared.py tests/examples/test_topology_pressure.py`.

### Content assertions

- `sh -c "! grep -q 'substrate\.models' tests/examples/test_recursive_decomposition_declared.py tests/examples/test_topology_pressure.py"` returns 0.
- `sed -n 7p tests/examples/test_recursive_decomposition_declared.py` prints `from substrate.language_models.deterministic_responder import DeterministicResponder`.
- `sed -n 23p tests/examples/test_topology_pressure.py` prints `from substrate.language_models.deterministic_responder import DeterministicResponder`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/test_recursive_decomposition_declared.py tests/examples/test_topology_pressure.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/test_recursive_decomposition_declared.py tests/examples/test_topology_pressure.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/test_recursive_decomposition_declared.py tests/examples/test_topology_pressure.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `19 passed`, as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both tests import from `substrate.language_models`, and every command above returns 0.

## notes

- Inventory instance M1 (importers, I-7). `DeterministicResponder` reports `usage.model` as its class name, not its module (card 377, note), so the runs the pressure test compares with `first_divergence` are unchanged.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
